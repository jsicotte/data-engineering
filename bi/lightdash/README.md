# Lightdash + dbt star schema

A self-contained BI stack: a ClickHouse OLTP source database, a dbt star schema
built on top of it, and Lightdash exploring the result.

## Ports

Chosen to avoid collisions with the rest of the `data-engineering` project and
with services already running on the host (8123 belongs to the langfuse
stack's ClickHouse; 9000/9001 were occupied).

| Service | Host port | Notes |
| --- | --- | --- |
| OLTP ClickHouse | `8124` | The source system, HTTP only |
| Lightdash | `8085` | Container listens on 8080 |
| RustFS API | `9010` | 9000 was occupied |
| RustFS console | `9011` | 9001 was occupied |
| Lightdash metadata Postgres | _(none)_ | Internal only |

RustFS is not optional: current Lightdash versions refuse to start unless
`S3_ENDPOINT`, `S3_BUCKET` and `S3_REGION` are set.

## Quick start

```bash
./cli.py all      # up + seed + build + test
open http://localhost:8085
```

Or step by step:

```bash
./cli.py up       # ClickHouse + RustFS + Lightdash
./cli.py seed     # generate seed CSVs, populate the OLTP database
./cli.py build    # dbt seed && dbt run
./cli.py test     # dbt test
./cli.py compile  # lightdash compile (marts only)
```

### Compiling

Use `./cli.py compile` rather than a bare `lightdash compile`. Only the marts
are meant to be explores, and they are tagged `lightdash_exposed`, so the task
runs:

```bash
lightdash compile --select tag:lightdash_exposed
```

A bare `lightdash compile` also picks up `models/staging/` and
`models/intermediate/`, which have no column definitions, and fails those six
models with "No dimensions available". The tag is not set as a default dbt
selector on purpose: `dbt run` must still build the staging and intermediate
views that the marts select from.

The task also prepends `.venv/bin` to `PATH`. Lightdash shells out to `dbt ls`,
picking up whichever `dbt` comes first on `PATH`; if that is a Homebrew
**dbt Fusion** (2.x), the compile dies with:

```
Configuration Error: The 'postgres' adapter is not yet supported by dbt.
```

Fusion has no Postgres adapter, so this project needs the venv's dbt-core
1.12.8. Everything else goes through `uv run`, which already resolves to the
venv, so `compile` is the only task that has to fix up `PATH` itself.

Finally it sets `NODE_NO_WARNINGS=1`. The Lightdash CLI is a bundled Node
binary whose dependencies still pull in the deprecated `punycode` module
(DEP0040) and `url.parse` (DEP0169); the warnings are upstream and harmless,
and the binary ignores `NODE_OPTIONS`, so this is the only lever available.

Compiling reads column types from the warehouse, so `./cli.py up` and
`./cli.py build` have to have run first.

In the Lightdash UI, create an account, then add a project using
**"I have a dbt project"** with the local project directory `/usr/app/dbt`
and the warehouse connection host `clickhouse`, port `8123`,
user/password `dbt`/`dbt` (no TLS). Set the project's dbt version to
**1.12** (anything ≥ 1.10 works): the image bundles dbt venvs 1.4–1.12 with
the ClickHouse adapter preinstalled, and the marts' test config uses the
`arguments:` syntax introduced in dbt 1.10. The `DBT_CH_*` variables
`profiles.yml` needs are forwarded to Lightdash's dbt subprocess by
`ALLOW_DBT_COMMANDS_ACCESS_TO_ENV_VARS` in docker-compose.yml.

## Dev container (dbt tooling in VS Code)

`.devcontainer/` sets up a containerized VS Code environment so the dbt
toolchain — including the official **dbt** extension from dbt Labs
(`dbtLabsInc.dbt`) — lives in the container instead of the host's VS Code.
Open this folder in VS Code and run
**Dev Containers: Reopen in Container**. What it wires up:

- **Network**: `docker-compose.yml` names the stack's network `lightdash-net`;
  the dev container joins it via `runArgs` (an `initializeCommand` creates the
  network first if the stack was never started). Inside the container,
  `profiles.yml`'s `DBT_CH_*` lookups resolve to `clickhouse:8123`: the
  terminal gets them from `containerEnv` (shell env beats the project's
  `.env`, which carries the host-side values), and the dbt extension from its
  `dbt.environmentVariables` setting (which beats `.env` too).
- **Python/dbt**: `uv sync` runs on creation and builds `/venv` (outside the
  bind mount, so the host's macOS `.venv` is never clobbered) with dbt-core +
  dbt-clickhouse; `/venv/bin` is prepended to `PATH` so terminal `dbt` commands
  use it. The dbt extension manages its own dbt v2 engine separately; v2 speaks
  ClickHouse through a bundled (beta) adapter, though its SQL-comprehension
  features (static analysis, column awareness) stay off until the ClickHouse
  dialect ships.
- **dbt debug / dbt run / dbt test** all work as-is in the integrated
  terminal. On the host nothing changes: the warehouse is still
  `localhost:8124`.
- **sqlfmt** (PyPI: `shandy-sqlfmt`) is installed as an isolated uv tool for
  formatting the SQL models: `sqlfmt models/`.

## Layout

```
src/oltp/seed.py          ClickHouse DDL + deterministic OLTP data (seed=42)
src/oltp/gen_dbt_seeds.py Writes the lookup CSVs into seeds/
seeds/                    Static lookups: country -> region, category -> group
models/staging/           stg_users, stg_products, stg_purchases (views)
models/intermediate/      int_users, int_products, int_purchases (views)
models/marts/             dim_users, dim_products, dim_date, fct_transactions
```

### Star schema

`fct_transactions` is the fact table, one row per purchase line, holding
`user_key`, `product_key` and `date_key` plus the additive measures
(`quantity`, `gross_amount`, `discount_amount`, `net_amount`). It joins to
`dim_users`, `dim_products` and `dim_date`.

The two dbt seeds are genuine lookups rather than copies of source tables: the
OLTP stores `country` and `category` as plain strings, and the seeds supply the
`region` and `category_group` rollups.

### Lightdash explore

`models/marts/fct_transactions.yml` defines the **Transactions** explore, with
joins to all three dimensions and these metrics: `total_revenue`,
`gross_revenue`, `total_orders`, `unique_customers`, `average_order_value`,
`total_units`, `total_discount`.

Metrics use the `config.meta` nesting required from dbt 1.10 onward; the older
top-level `meta:` form is deprecated and would not work with dbt 1.12.

## Notes

- Python is managed with `uv`. `clickhouse-connect` (the seeder's driver) and
  dbt-clickhouse install as wheels, but the `clickhouse-driver` dependency they
  pull in has no Python 3.15 wheels yet and builds from source, so a C++
  compiler must be available (macOS Command Line Tools; the devcontainer's
  base image ships one).
- `profiles.yml` reads `DBT_CH_*` environment variables so the same file works
  from the host (`localhost:8124`) and from inside the containers
  (`clickhouse:8123`). The Lightdash container additionally sets
  `ALLOW_DBT_COMMANDS_ACCESS_TO_ENV_VARS` so its dbt subprocess sees them.
- `./cli.py reset` deletes the ClickHouse and RustFS volumes.

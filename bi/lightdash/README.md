# Lightdash + dbt star schema

A self-contained BI stack: a SQLAlchemy OLTP source database, a dbt star schema
built on top of it, and Lightdash exploring the result.

## Ports

Chosen to avoid collisions with the rest of the `data-engineering` project and
with services already running on the host (5432 and 5433 were both occupied).

| Service | Host port | Notes |
| --- | --- | --- |
| OLTP Postgres | `5434` | The source system |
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
./cli.py up       # Postgres + RustFS + Lightdash
./cli.py seed     # generate seed CSVs, populate OLTP via SQLAlchemy
./cli.py build    # dbt seed && dbt run
./cli.py test     # dbt test
```

In the Lightdash UI, create an account, then add a project using
**"I have a dbt project"** with the local project directory `/usr/app/dbt`
and the warehouse connection host `postgres-oltp`, port `5432`,
database `oltp_db`, schema `analytics_marts`, user/password `user`/`password`.

## Layout

```
src/oltp/models.py        SQLAlchemy schema: users, products, purchases
src/oltp/seed.py          Populates the OLTP database (deterministic, seed=42)
src/oltp/gen_dbt_seeds.py Writes the lookup CSVs into seeds/
seeds/                    Static lookups: country -> region, category -> group
models/staging/           stg_users, stg_products, stg_purchases (views)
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

- Python is managed with `uv`. Both Postgres drivers (`psycopg[binary]` for
  SQLAlchemy, `psycopg2-binary` for dbt) install as prebuilt wheels on
  macOS arm64 / Python 3.15, so nothing is compiled locally.
- `profiles.yml` reads `DBT_PG_*` environment variables so the same file works
  from the host (`localhost:5434`) and from inside the Lightdash container
  (`postgres-oltp:5432`).
- `./cli.py reset` deletes the Postgres and RustFS volumes.

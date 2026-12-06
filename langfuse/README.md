# Langfuse

Self-hosted [Langfuse](https://langfuse.com) for tracing and monitoring agent projects. Object storage is RustFS (no MinIO).

```bash
cp .env.example .env   # optional, then edit secrets
docker compose up -d
```

| Service | URL |
|---|---|
| Langfuse UI | http://localhost:3001 |
| RustFS S3 API | http://localhost:9090 |
| RustFS console | http://localhost:9092 |

Login (seeded on first boot): `admin@example.com` / `changeme123`.

## Using it from an agent

```bash
export LANGFUSE_HOST=http://localhost:3001
export LANGFUSE_PUBLIC_KEY=pk-lf-local-agents
export LANGFUSE_SECRET_KEY=sk-lf-local-agents
```

The `LANGFUSE_INIT_*` values only apply when the database is first created. To re-seed, run `docker compose down -v`.

The ClickHouse native port (9000) is bound to localhost and will conflict with other stacks in this repo that use 9000 (e.g. `rustfs/`, `iceburg/`, `mlflow/`).

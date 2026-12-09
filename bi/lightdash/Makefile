.PHONY: help up down logs seed build test all reset ps

export DBT_PROFILES_DIR := .
DBT := uv run dbt

help:
	@echo "up      - start Postgres, MinIO and Lightdash"
	@echo "seed    - generate dbt seed CSVs and populate the OLTP database"
	@echo "build   - dbt seed + dbt run"
	@echo "test    - dbt test"
	@echo "all     - up + seed + build + test"
	@echo "ps      - container status"
	@echo "logs    - follow Lightdash logs"
	@echo "down    - stop containers"
	@echo "reset   - stop containers and delete all volumes"

up:
	docker compose up -d

down:
	docker compose down

reset:
	docker compose down -v

ps:
	docker compose ps -a

logs:
	docker compose logs -f lightdash

seed:
	uv run python src/oltp/gen_dbt_seeds.py
	uv run python src/oltp/seed.py

build:
	$(DBT) seed
	$(DBT) run

test:
	$(DBT) test

all: up seed build test
	@echo "Lightdash: http://localhost:8085"

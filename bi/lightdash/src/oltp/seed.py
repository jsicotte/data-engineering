"""Populates the ClickHouse OLTP source database.

Replaces the former SQLAlchemy/postgres seeder: dbt v2 — the engine the
official VS Code extension runs — has no postgres adapter, while dbt (and
Lightdash) support ClickHouse natively. ClickHouse has no auto-increment
and the project no longer ships an ORM, so the schema is created here
explicitly and ids are assigned sequentially — the same ids SQLAlchemy
used to generate, so nothing downstream changes. Data generation is
otherwise untouched (same seed=42, 40 users, 600 purchases).
"""

import os
import random
from datetime import datetime, timedelta, timezone

from clickhouse_connect import get_client

# Same env vars profiles.yml reads: inside the dev container they are set to
# clickhouse:8123 by containerEnv; on the host the defaults hit the published
# HTTP port (8124 — 8123 belongs to the langfuse stack's ClickHouse).
HOST = os.getenv("DBT_CH_HOST", "localhost")
PORT = int(os.getenv("DBT_CH_PORT", "8124"))
USER = os.getenv("DBT_CH_USER", "dbt")
PASSWORD = os.getenv("DBT_CH_PASSWORD", "dbt")
DATABASE = "oltp"

# Mirrors the old SQLAlchemy schema (src/oltp/models.py, removed with the
# postgres migration): Integer ids -> UInt64 (assigned here, no
# auto-increment), Numeric(10, 2) -> Decimal(10, 2), DateTime -> DateTime.
DDL = [
    f"CREATE DATABASE IF NOT EXISTS {DATABASE}",
    f"DROP TABLE IF EXISTS {DATABASE}.users",
    f"""
    CREATE TABLE {DATABASE}.users (
        id          UInt64,
        name        String,
        email       String,
        country     String,
        signup_date DateTime
    ) ENGINE = MergeTree ORDER BY (id)
    """,
    f"DROP TABLE IF EXISTS {DATABASE}.products",
    f"""
    CREATE TABLE {DATABASE}.products (
        id          UInt64,
        sku         String,
        name        String,
        category    String,
        list_price  Decimal(10, 2)
    ) ENGINE = MergeTree ORDER BY (id)
    """,
    f"DROP TABLE IF EXISTS {DATABASE}.purchases",
    f"""
    CREATE TABLE {DATABASE}.purchases (
        id              UInt64,
        user_id         UInt64,
        product_id      UInt64,
        quantity        UInt32,
        unit_price      Decimal(10, 2),
        discount_amount Decimal(10, 2),
        purchase_date   DateTime
    ) ENGINE = MergeTree ORDER BY (id)
    """,
]

COUNTRIES = ["USA", "Canada", "UK", "Germany", "France", "Japan", "India"]

PRODUCTS = [
    ("SKU-001", "Laptop Pro 14", "Electronics", 1899.00),
    ("SKU-002", "Smartphone X", "Electronics", 999.00),
    ("SKU-003", "Noise Cancelling Headphones", "Electronics", 299.00),
    ("SKU-004", "Espresso Machine", "Home", 449.00),
    ("SKU-005", "Robot Vacuum", "Home", 379.00),
    ("SKU-006", "Graphic T-Shirt", "Clothing", 29.00),
    ("SKU-007", "Wool Overcoat", "Clothing", 240.00),
    ("SKU-008", "Designing Data-Intensive Applications", "Books", 55.00),
    ("SKU-009", "The Pragmatic Programmer", "Books", 42.00),
]

FIRST_NAMES = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank", "Grace", "Hugo",
               "Iris", "Jack", "Kara", "Liam"]
LAST_NAMES = ["Nguyen", "Smith", "Okafor", "Muller", "Dubois", "Tanaka", "Sharma",
              "Rossi", "Kowalski", "Andersen", "Silva", "Chen"]


def _insert(client, table: str, rows: list[dict]) -> None:
    column_names = list(rows[0].keys())
    data = [tuple(row[name] for name in column_names) for row in rows]
    client.insert(f"{DATABASE}.{table}", data=data, column_names=column_names)


def seed(n_users: int = 40, n_purchases: int = 600, seed_value: int = 42) -> None:
    random.seed(seed_value)
    client = get_client(
        host=HOST, port=PORT, username=USER, password=PASSWORD, database=DATABASE
    )

    for statement in DDL:
        client.command(statement)

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    users = []
    for i in range(n_users):
        first = FIRST_NAMES[i % len(FIRST_NAMES)]
        last = LAST_NAMES[(i * 7) % len(LAST_NAMES)]
        users.append(
            {
                "id": i + 1,
                "name": f"{first} {last}",
                "email": f"{first.lower()}.{last.lower()}{i}@example.com",
                "country": random.choice(COUNTRIES),
                "signup_date": now - timedelta(days=random.randint(400, 1200)),
            }
        )

    products = [
        {
            "id": i + 1,
            "sku": sku,
            "name": name,
            "category": category,
            "list_price": price,
        }
        for i, (sku, name, category, price) in enumerate(PRODUCTS)
    ]

    purchases = []
    for i in range(n_purchases):
        user = random.choice(users)
        product = random.choice(products)
        quantity = random.randint(1, 4)
        unit_price = float(product["list_price"])
        discount = round(unit_price * quantity * random.choice([0, 0, 0, 0.1, 0.2]), 2)
        days_ago = random.randint(0, 540)
        purchase_date = now - timedelta(days=days_ago, hours=random.randint(0, 23))

        if purchase_date < user["signup_date"]:
            purchase_date = user["signup_date"] + timedelta(days=1)

        purchases.append(
            {
                "id": i + 1,
                "user_id": user["id"],
                "product_id": product["id"],
                "quantity": quantity,
                "unit_price": unit_price,
                "discount_amount": discount,
                "purchase_date": purchase_date,
            }
        )

    _insert(client, "users", users)
    _insert(client, "products", products)
    _insert(client, "purchases", purchases)

    print(
        f"Seeded {len(users)} users, {len(products)} products, "
        f"{len(purchases)} purchases into ClickHouse {HOST}:{PORT}/{DATABASE}"
    )


if __name__ == "__main__":
    seed()
import os
import random
from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from models import Base, Product, Purchase, User

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql+psycopg://user:password@localhost:5434/oltp_db"
)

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


def seed(n_users: int = 40, n_purchases: int = 600, seed_value: int = 42) -> None:
    random.seed(seed_value)
    engine = create_engine(DATABASE_URL)

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    with Session(engine) as session:
        users = []
        for i in range(n_users):
            first = FIRST_NAMES[i % len(FIRST_NAMES)]
            last = LAST_NAMES[(i * 7) % len(LAST_NAMES)]
            users.append(
                User(
                    name=f"{first} {last}",
                    email=f"{first.lower()}.{last.lower()}{i}@example.com",
                    country=random.choice(COUNTRIES),
                    signup_date=now - timedelta(days=random.randint(400, 1200)),
                )
            )
        session.add_all(users)

        products = [
            Product(sku=sku, name=name, category=category, list_price=price)
            for sku, name, category, price in PRODUCTS
        ]
        session.add_all(products)
        session.flush()

        purchases = []
        for _ in range(n_purchases):
            user = random.choice(users)
            product = random.choice(products)
            quantity = random.randint(1, 4)
            unit_price = float(product.list_price)
            discount = round(unit_price * quantity * random.choice([0, 0, 0, 0.1, 0.2]), 2)
            days_ago = random.randint(0, 540)
            purchase_date = now - timedelta(days=days_ago, hours=random.randint(0, 23))

            if purchase_date < user.signup_date:
                purchase_date = user.signup_date + timedelta(days=1)

            purchases.append(
                Purchase(
                    user_id=user.id,
                    product_id=product.id,
                    quantity=quantity,
                    unit_price=unit_price,
                    discount_amount=discount,
                    purchase_date=purchase_date,
                )
            )
        session.add_all(purchases)
        session.commit()

        print(
            f"Seeded {len(users)} users, {len(products)} products, "
            f"{len(purchases)} purchases into {engine.url.database}"
        )


if __name__ == "__main__":
    seed()

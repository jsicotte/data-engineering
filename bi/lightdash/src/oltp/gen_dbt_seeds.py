import os

import pandas as pd

SEED_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "seeds")


def generate_seeds():
    os.makedirs(SEED_DIR, exist_ok=True)

    country_regions = {
        "country": ["USA", "Canada", "UK", "Germany", "France", "Japan", "India"],
        "region": [
            "North America",
            "North America",
            "Europe",
            "Europe",
            "Europe",
            "Asia",
            "Asia",
        ],
    }
    pd.DataFrame(country_regions).to_csv(
        os.path.join(SEED_DIR, "country_regions.csv"), index=False
    )

    product_categories = {
        "category_name": ["Electronics", "Home", "Books", "Clothing"],
        "category_group": ["Tech", "Household", "Media", "Apparel"],
    }
    pd.DataFrame(product_categories).to_csv(
        os.path.join(SEED_DIR, "product_categories.csv"), index=False
    )


if __name__ == "__main__":
    generate_seeds()
    print(f"dbt seeds written to {SEED_DIR}")

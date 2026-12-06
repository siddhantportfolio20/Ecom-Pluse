
from pathlib import Path
import pandas as pd


# Get the main EcomPulse project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Location of original CSV files
RAW_DATA_DIR = BASE_DIR / "data" / "raw"


def load_datasets():
    """
    Load all original Olist CSV datasets.
    Returns a dictionary containing Pandas DataFrames.
    """

    file_names = {
        "orders": "olist_orders_dataset.csv",
        "customers": "olist_customers_dataset.csv",
        "products": "olist_products_dataset.csv",
        "sellers": "olist_sellers_dataset.csv",
        "order_items": "olist_order_items_dataset.csv",
        "order_payments": "olist_order_payments_dataset.csv",
        "order_reviews": "olist_order_reviews_dataset.csv",
        "geolocation": "olist_geolocation_dataset.csv",
        "category_translation": "product_category_name_translation.csv"
    }

    dataframes = {}

    for dataset_name, file_name in file_names.items():

        file_path = RAW_DATA_DIR / file_name

        if not file_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {file_path}"
            )

        dataframes[dataset_name] = pd.read_csv(file_path)

        print(
            f"Loaded {dataset_name}: "
            f"{len(dataframes[dataset_name])} records"
        )

    return dataframes

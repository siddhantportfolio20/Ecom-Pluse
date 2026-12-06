"""
What does this code do?
Code	Purpose
sqlite3.connect(DB_PATH)	Creates or opens our SQLite database.
pd.read_csv()	Reads the processed CSV file into Python.
dataframe.to_sql()	Stores the DataFrame as a database table.
if_exists="replace"	Replaces the existing table when rerunning the pipeline.
index=False	Prevents pandas from adding an unnecessary index column.
connection.close()	Closes the database connection safely.

Important: replace is intentional here. If we rerun the pipeline, it won't duplicate records inside these tables.
"""

from pathlib import Path
import sqlite3
import pandas as pd


# Get the main EcomPulse project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Location of processed CSV files
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"

# Database file location
DB_PATH = BASE_DIR / "data" / "ecompulse.db"


def load_into_database():

    datasets = {
        "sales": "sales_dataset.csv",
        "payment_summary": "payment_summary.csv",
        "order_analytics": "order_analytics_dataset.csv"
    }

    # Create database connection
    connection = sqlite3.connect(DB_PATH)

    try:

        for table_name, file_name in datasets.items():

            file_path = PROCESSED_DATA_DIR / file_name

            if not file_path.exists():
                raise FileNotFoundError(
                    f"Processed dataset not found: {file_path}"
                )

            dataframe = pd.read_csv(file_path)

            # Load DataFrame into SQLite table
            dataframe.to_sql(
                table_name,
                connection,
                if_exists="replace",
                index=False
            )

            print(f"\nLoaded table: {table_name}")
            print(f"Records loaded: {len(dataframe)}")

        print("\nAll datasets loaded successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    load_into_database()

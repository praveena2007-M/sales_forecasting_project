
import pandas as pd
import os

DATA_PATH = "dataset/sales_data.csv"
OUTPUT_PATH = "outputs/cleaned_sales.csv"


def load_data():

    df = pd.read_csv(DATA_PATH)

    print("Dataset loaded successfully!")

    print("\nDataset Information:")
    print(df.info())

    print("\nFirst 5 Rows:")
    print(df.head())

    print("\nMissing Values:")
    print(df.isnull().sum())

    return df


def preprocess_data():

    df = load_data()

    # Clean column names
    df.columns = df.columns.str.strip()

    # Convert date column
    df["Sale_Date"] = pd.to_datetime(
        df["Sale_Date"], errors="coerce"
    )

    # Convert sales amount
    df["Sales_Amount"] = pd.to_numeric(
        df["Sales_Amount"], errors="coerce"
    )

    # Remove missing values
    df = df.dropna(
        subset=["Sale_Date", "Sales_Amount"]
    )

    # Sort by date
    df = df.sort_values("Sale_Date")

    # Rename columns for project consistency
    df = df.rename(columns={
        "Sale_Date": "Date",
        "Sales_Amount": "Sales"
    })

    os.makedirs("outputs", exist_ok=True)

    df.to_csv(OUTPUT_PATH, index=False)

    print("\nData preprocessing completed!")

    print("\nCleaned Dataset:")
    print(df.head())

    print("\nTotal Records:", len(df))


if __name__ == "__main__":
    preprocess_data()

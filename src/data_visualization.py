
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def visualize_sales():

    df = pd.read_csv("outputs/cleaned_sales.csv")

    df["Date"] = pd.to_datetime(df["Date"])

    os.makedirs("outputs", exist_ok=True)

    # 1. Daily Sales Trend
    plt.figure(figsize=(12, 5))

    plt.plot(df["Date"], df["Sales"], marker="o")

    plt.title("Sales Trend Analysis")
    plt.xlabel("Date")
    plt.ylabel("Sales")
    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.savefig("outputs/sales_trend.png")
    plt.show()

    # 2. Sales Distribution
    plt.figure(figsize=(8, 5))

    sns.histplot(df["Sales"], kde=True)

    plt.title("Sales Distribution")
    plt.xlabel("Sales")
    plt.ylabel("Frequency")

    plt.tight_layout()
    plt.savefig("outputs/sales_distribution.png")
    plt.show()

    # 3. Monthly Sales
    monthly_sales = (
        df.set_index("Date")["Sales"]
        .resample("ME").sum()
    )

    plt.figure(figsize=(12, 5))

    monthly_sales.plot(kind="bar")

    plt.title("Monthly Sales Analysis")
    plt.xlabel("Month")
    plt.ylabel("Total Sales")

    plt.tight_layout()
    plt.savefig("outputs/monthly_sales.png")
    plt.show()


if __name__ == "__main__":
    visualize_sales()

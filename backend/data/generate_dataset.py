import pandas as pd
import numpy as np

np.random.seed(42)

n = 5000

products = ["Laptop", "Phone", "Tablet", "Monitor", "Keyboard", "Mouse", "Headphones"]
categories = {
    "Laptop": "Electronics",
    "Phone": "Electronics",
    "Tablet": "Electronics",
    "Monitor": "Electronics",
    "Keyboard": "Accessories",
    "Mouse": "Accessories",
    "Headphones": "Accessories"
}
regions = ["North", "South", "East", "West"]
customers = [f"CUST{i:04d}" for i in range(1, 501)]

product_prices = {
    "Laptop": 60000,
    "Phone": 30000,
    "Tablet": 22000,
    "Monitor": 15000,
    "Keyboard": 3000,
    "Mouse": 1500,
    "Headphones": 4000
}

product_costs = {
    "Laptop": 45000,
    "Phone": 22000,
    "Tablet": 16000,
    "Monitor": 11000,
    "Keyboard": 1800,
    "Mouse": 900,
    "Headphones": 2500
}

dates = pd.date_range("2025-01-01", "2026-06-30")

df = pd.DataFrame({
    "order_id": range(10001, 10001 + n),
    "order_date": np.random.choice(dates, n),
    "customer_id": np.random.choice(customers, n),
    "product": np.random.choice(products, n),
    "region": np.random.choice(regions, n),
})

df["category"] = df["product"].map(categories)
df["quantity"] = np.random.randint(1, 6, n)
df["unit_price"] = df["product"].map(product_prices)
df["discount"] = np.random.choice(
    [0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30],
    n
)
df["cost"] = df["product"].map(product_costs)

df["revenue"] = (
    df["quantity"] *
    df["unit_price"] *
    (1 - df["discount"])
)

df["profit"] = (
    df["revenue"] -
    df["quantity"] * df["cost"]
)

# Add missing values
df.loc[np.random.choice(df.index, 50, replace=False), "region"] = np.nan
df.loc[np.random.choice(df.index, 30, replace=False), "discount"] = np.nan

# Add duplicate rows
duplicates = df.sample(20, random_state=42)
df = pd.concat([df, duplicates], ignore_index=True)

# Add a few unusual revenue values
outlier_indices = np.random.choice(df.index, 10, replace=False)
df.loc[outlier_indices, "revenue"] *= 5
df.loc[outlier_indices, "profit"] = (
    df.loc[outlier_indices, "revenue"] -
    df.loc[outlier_indices, "quantity"] *
    df.loc[outlier_indices, "cost"]
)

df = df.sort_values("order_date").reset_index(drop=True)

df.to_csv("data/sales.csv", index=False)

print("Dataset generated successfully!")
print(f"Rows: {len(df)}")
print(f"Columns: {len(df.columns)}")
print("File: data/sales.csv")
import pandas as pd


def calculate_business_metrics(df):
    total_revenue = df["revenue"].sum()
    total_profit = df["profit"].sum()
    total_quantity = df["quantity"].sum()

    profit_margin = (
        total_profit / total_revenue * 100
        if total_revenue != 0 else 0
    )

    product_revenue = (
        df.groupby("product")["revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    product_profit = (
        df.groupby("product")["profit"]
        .sum()
        .sort_values(ascending=False)
    )

    region_revenue = (
        df.groupby("region")["revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    region_profit = (
        df.groupby("region")["profit"]
        .sum()
        .sort_values(ascending=False)
    )

    return {
        "total_revenue": round(total_revenue, 2),
        "total_profit": round(total_profit, 2),
        "total_quantity": int(total_quantity),
        "profit_margin": round(profit_margin, 2),
        "product_revenue": product_revenue.to_dict(),
        "product_profit": product_profit.to_dict(),
        "region_revenue": region_revenue.to_dict(),
        "region_profit": region_profit.to_dict()
    }


if __name__ == "__main__":
    df = pd.read_csv("data/sales.csv")

    metrics = calculate_business_metrics(df)

    print("\nBUSINESS METRICS")
    print("=" * 50)

    print(f"Total Revenue: ₹{metrics['total_revenue']:,.2f}")
    print(f"Total Profit: ₹{metrics['total_profit']:,.2f}")
    print(f"Total Quantity Sold: {metrics['total_quantity']}")
    print(f"Profit Margin: {metrics['profit_margin']}%")

    print("\nRevenue by Product:")
    for product, revenue in metrics["product_revenue"].items():
        print(f"  {product}: ₹{revenue:,.2f}")

    print("\nProfit by Product:")
    for product, profit in metrics["product_profit"].items():
        print(f"  {product}: ₹{profit:,.2f}")

    print("\nRevenue by Region:")
    for region, revenue in metrics["region_revenue"].items():
        print(f"  {region}: ₹{revenue:,.2f}")

    print("\nProfit by Region:")
    for region, profit in metrics["region_profit"].items():
        print(f"  {region}: ₹{profit:,.2f}")
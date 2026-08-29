import pandas as pd


def calculate_business_metrics(df):

    df = df.copy()

    revenue = pd.to_numeric(df["revenue"], errors="coerce").fillna(0)
    profit = pd.to_numeric(df["profit"], errors="coerce").fillna(0)
    quantity = pd.to_numeric(df["quantity"], errors="coerce").fillna(0)

    total_revenue = revenue.sum()
    total_profit = profit.sum()
    total_quantity = quantity.sum()

    orders = len(df)

    profit_margin = (
        total_profit / total_revenue * 100
        if total_revenue != 0 else 0
    )

    average_revenue_per_order = (
        total_revenue / orders
        if orders else 0
    )

    average_profit_per_order = (
        total_profit / orders
        if orders else 0
    )

    average_selling_price = (
        total_revenue / total_quantity
        if total_quantity != 0 else 0
    )

    product_revenue = (
        df.assign(revenue=revenue)
        .groupby("product")["revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    product_profit = (
        df.assign(profit=profit)
        .groupby("product")["profit"]
        .sum()
        .sort_values(ascending=False)
    )

    region_revenue = (
        df.assign(revenue=revenue)
        .groupby("region")["revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    region_profit = (
        df.assign(profit=profit)
        .groupby("region")["profit"]
        .sum()
        .sort_values(ascending=False)
    )

    product_margin = (
        product_profit / product_revenue.replace(0, pd.NA) * 100
    ).fillna(0)

    region_margin = (
        region_profit / region_revenue.replace(0, pd.NA) * 100
    ).fillna(0)

    product_revenue_share = (
        product_revenue / total_revenue * 100
        if total_revenue != 0
        else product_revenue * 0
    )

    product_profit_share = (
        product_profit / total_profit * 100
        if total_profit != 0
        else product_profit * 0
    )

    best_product = (
        product_profit.idxmax()
        if not product_profit.empty
        else "N/A"
    )

    worst_product = (
        product_profit.idxmin()
        if not product_profit.empty
        else "N/A"
    )

    best_region = (
        region_profit.idxmax()
        if not region_profit.empty
        else "N/A"
    )

    worst_region = (
        region_profit.idxmin()
        if not region_profit.empty
        else "N/A"
    )

    metrics = {
        "total_revenue": round(total_revenue, 2),
        "total_profit": round(total_profit, 2),
        "total_quantity": int(total_quantity),
        "total_orders": int(orders),

        "profit_margin": round(profit_margin, 2),

        "average_revenue_per_order": round(
            average_revenue_per_order, 2
        ),

        "average_profit_per_order": round(
            average_profit_per_order, 2
        ),

        "average_selling_price": round(
            average_selling_price, 2
        ),

        "product_revenue": product_revenue.round(2).to_dict(),
        "product_profit": product_profit.round(2).to_dict(),

        "product_margin": product_margin.round(2).to_dict(),

        "product_revenue_share": (
            product_revenue_share.round(2).to_dict()
        ),

        "product_profit_share": (
            product_profit_share.round(2).to_dict()
        ),

        "region_revenue": region_revenue.round(2).to_dict(),
        "region_profit": region_profit.round(2).to_dict(),

        "region_margin": region_margin.round(2).to_dict(),

        "best_product": best_product,
        "worst_product": worst_product,

        "best_region": best_region,
        "worst_region": worst_region
    }

    if "discount" in df.columns:

        discount = pd.to_numeric(
            df["discount"],
            errors="coerce"
        ).fillna(0)

        metrics["average_discount"] = round(
            discount.mean(), 2
        )

        metrics["total_discount"] = round(
            discount.sum(), 2
        )

    if "cost" in df.columns:

        cost = pd.to_numeric(
            df["cost"],
            errors="coerce"
        ).fillna(0)

        total_cost = cost.sum()

        metrics["total_cost"] = round(
            total_cost, 2
        )

        metrics["cost_margin"] = round(
            total_cost / total_revenue * 100
            if total_revenue != 0
            else 0,
            2
        )

    return metrics


if __name__ == "__main__":

    df = pd.read_csv("data/sales.csv")

    metrics = calculate_business_metrics(df)

    print("\nBUSINESS METRICS")
    print("=" * 50)

    print(f"Total Revenue: ₹{metrics['total_revenue']:,.2f}")
    print(f"Total Profit: ₹{metrics['total_profit']:,.2f}")
    print(f"Total Quantity Sold: {metrics['total_quantity']:,}")
    print(f"Total Orders: {metrics['total_orders']:,}")
    print(f"Profit Margin: {metrics['profit_margin']:.2f}%")

    print(
        f"Average Revenue / Order: "
        f"₹{metrics['average_revenue_per_order']:,.2f}"
    )

    print(
        f"Average Profit / Order: "
        f"₹{metrics['average_profit_per_order']:,.2f}"
    )

    print(
        f"Average Selling Price: "
        f"₹{metrics['average_selling_price']:,.2f}"
    )

    print(f"\nBest Product: {metrics['best_product']}")
    print(f"Worst Product: {metrics['worst_product']}")

    print(f"Best Region: {metrics['best_region']}")
    print(f"Worst Region: {metrics['worst_region']}")

    print("\nRevenue by Product:")
    for product, value in metrics["product_revenue"].items():
        print(f"  {product}: ₹{value:,.2f}")

    print("\nProfit by Product:")
    for product, value in metrics["product_profit"].items():
        print(f"  {product}: ₹{value:,.2f}")

    print("\nProduct Margins:")
    for product, value in metrics["product_margin"].items():
        print(f"  {product}: {value:.2f}%")

    print("\nRevenue by Region:")
    for region, value in metrics["region_revenue"].items():
        print(f"  {region}: ₹{value:,.2f}")

    print("\nProfit by Region:")
    for region, value in metrics["region_profit"].items():
        print(f"  {region}: ₹{value:,.2f}")

    print("\nRegional Margins:")
    for region, value in metrics["region_margin"].items():
        print(f"  {region}: {value:.2f}%")
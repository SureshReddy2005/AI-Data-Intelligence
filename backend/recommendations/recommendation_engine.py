import pandas as pd


def generate_recommendations(df):
    recommendations = []

    # Profit margin
    total_revenue = df["revenue"].sum()
    total_profit = df["profit"].sum()

    margin = total_profit / total_revenue * 100 if total_revenue else 0

    if margin < 10:
        recommendations.append(
            "Profit margin is low. Review pricing, costs, "
            "and discount levels."
        )
    elif margin < 20:
        recommendations.append(
            "Profit margin is moderate. Focus on improving "
            "pricing and reducing unnecessary costs."
        )
    else:
        recommendations.append(
            "Profit margin is healthy. Focus on maintaining "
            "margins while increasing sales volume."
        )

    # Product recommendation
    product_stats = (
        df.groupby("product")
        .agg({
            "revenue": "sum",
            "profit": "sum"
        })
    )

    product_stats["margin"] = (
        product_stats["profit"] /
        product_stats["revenue"] * 100
    )

    best_product = product_stats["profit"].idxmax()

    recommendations.append(
        f"Consider increasing focus on {best_product}, "
        "which generates the highest total profit."
    )

    # Region recommendation
    region_profit = df.groupby("region")["profit"].sum()
    best_region = region_profit.idxmax()

    recommendations.append(
        f"Consider strengthening operations in {best_region}, "
        "the most profitable region."
    )

    # Discount recommendation
    discount_profit_corr = df["discount"].corr(df["profit"])

    if discount_profit_corr < -0.1:
        recommendations.append(
            "Review discount strategies because discounts "
            "show a negative association with profit."
        )

    # High revenue / low margin products
    low_margin_products = product_stats[
        product_stats["margin"] < product_stats["margin"].median()
    ]

    if not low_margin_products.empty:
        products = ", ".join(low_margin_products.index)

        recommendations.append(
            f"Review pricing or costs for lower-margin products: "
            f"{products}."
        )

    return recommendations


if __name__ == "__main__":
    df = pd.read_csv("data/sales.csv")

    recommendations = generate_recommendations(df)

    print("\nBUSINESS RECOMMENDATIONS")
    print("=" * 60)

    for i, recommendation in enumerate(recommendations, 1):
        print(f"\n{i}. {recommendation}")
import pandas as pd


def generate_insights(df):
    insights = []

    # Revenue and profit
    revenue = df["revenue"].sum()
    profit = df["profit"].sum()

    margin = profit / revenue * 100 if revenue else 0

    if margin >= 20:
        insights.append(
            f"Overall profit margin is strong at {margin:.2f}%."
        )
    elif margin >= 10:
        insights.append(
            f"Overall profit margin is moderate at {margin:.2f}%."
        )
    else:
        insights.append(
            f"Overall profit margin is relatively low at {margin:.2f}%."
        )

    # Best product
    product_profit = df.groupby("product")["profit"].sum()
    best_product = product_profit.idxmax()

    insights.append(
        f"{best_product} is the most profitable product "
        f"based on total profit."
    )

    # Best region
    region_profit = df.groupby("region")["profit"].sum()
    best_region = region_profit.idxmax()

    insights.append(
        f"{best_region} is the most profitable region "
        f"based on total profit."
    )

    # Revenue-profit correlation
    correlation = df["revenue"].corr(df["profit"])

    if correlation >= 0.7:
        insights.append(
            f"Revenue and profit have a strong positive "
            f"relationship (correlation: {correlation:.2f})."
        )
    elif correlation >= 0.4:
        insights.append(
            f"Revenue and profit have a moderate positive "
            f"relationship (correlation: {correlation:.2f})."
        )

    # Discount-profit relationship
    discount_profit = df["discount"].corr(df["profit"])

    if discount_profit < -0.3:
        insights.append(
            f"Higher discounts are associated with lower profit "
            f"(correlation: {discount_profit:.2f})."
        )
    elif discount_profit < 0:
        insights.append(
            f"Discount and profit show a weak negative association "
            f"(correlation: {discount_profit:.2f})."
        )

    return insights


if __name__ == "__main__":
    df = pd.read_csv("data/sales.csv")

    insights = generate_insights(df)

    print("\nBUSINESS INSIGHTS")
    print("=" * 60)

    for i, insight in enumerate(insights, 1):
        print(f"\n{i}. {insight}")
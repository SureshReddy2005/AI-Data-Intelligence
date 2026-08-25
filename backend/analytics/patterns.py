import pandas as pd


def detect_patterns(df):
    patterns = []

    # Product performance
    product_stats = (
        df.groupby("product")
        .agg({
            "revenue": "sum",
            "profit": "sum",
            "quantity": "sum"
        })
        .sort_values("revenue", ascending=False)
    )

    best_revenue_product = product_stats["revenue"].idxmax()
    best_profit_product = product_stats["profit"].idxmax()

    patterns.append({
        "type": "top_product_revenue",
        "message": (
            f"{best_revenue_product} generates the highest "
            f"total revenue."
        )
    })

    patterns.append({
        "type": "top_product_profit",
        "message": (
            f"{best_profit_product} generates the highest "
            f"total profit."
        )
    })

    # Regional performance
    region_stats = (
        df.groupby("region")
        .agg({
            "revenue": "sum",
            "profit": "sum"
        })
    )

    best_region = region_stats["revenue"].idxmax()

    patterns.append({
        "type": "top_region",
        "message": (
            f"{best_region} generates the highest "
            f"regional revenue."
        )
    })

    # Correlations
    numeric_df = df.select_dtypes(include="number")
    correlation_matrix = numeric_df.corr()

    columns = correlation_matrix.columns

    for i in range(len(columns)):
        for j in range(i + 1, len(columns)):
            col1 = columns[i]
            col2 = columns[j]

            correlation = correlation_matrix.loc[col1, col2]

            if abs(correlation) >= 0.7:
                direction = "positive" if correlation > 0 else "negative"

                patterns.append({
                    "type": "strong_correlation",
                    "message": (
                        f"{col1} and {col2} have a strong "
                        f"{direction} relationship "
                        f"(correlation: {correlation:.2f})."
                    )
                })

    # Revenue-profit relationship
    revenue_profit_corr = correlation_matrix.loc[
        "revenue", "profit"
    ]

    if revenue_profit_corr >= 0.5:
        patterns.append({
            "type": "revenue_profit_relationship",
            "message": (
                "Revenue and profit show a strong positive "
                "relationship in this dataset."
            )
        })

    return patterns


if __name__ == "__main__":
    df = pd.read_csv("data/sales.csv")

    patterns = detect_patterns(df)

    print("\nPATTERN DETECTION")
    print("=" * 60)

    for i, pattern in enumerate(patterns, 1):
        print(f"\n{i}. [{pattern['type']}]")
        print(pattern["message"])
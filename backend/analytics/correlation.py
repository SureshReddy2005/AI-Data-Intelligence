import pandas as pd


def analyze_correlations(df):
    numeric_df = df.select_dtypes(include="number")

    correlation_matrix = numeric_df.corr()

    pairs = []

    columns = correlation_matrix.columns

    for i in range(len(columns)):
        for j in range(i + 1, len(columns)):
            col1 = columns[i]
            col2 = columns[j]
            value = correlation_matrix.loc[col1, col2]

            pairs.append({
                "column_1": col1,
                "column_2": col2,
                "correlation": round(value, 3)
            })

    pairs.sort(
        key=lambda x: abs(x["correlation"]),
        reverse=True
    )

    return {
        "matrix": correlation_matrix,
        "pairs": pairs
    }


if __name__ == "__main__":
    df = pd.read_csv("data/sales.csv")

    result = analyze_correlations(df)

    print("\nCORRELATION ANALYSIS")
    print("=" * 60)

    print("\nStrongest Relationships:")

    for pair in result["pairs"][:10]:
        print(
            f"{pair['column_1']} ↔ "
            f"{pair['column_2']}: "
            f"{pair['correlation']}"
        )
import pandas as pd


def analyze_statistics(df):
    numeric_columns = df.select_dtypes(include="number").columns

    statistics = {}

    for column in numeric_columns:
        statistics[column] = {
            "mean": round(df[column].mean(), 2),
            "median": round(df[column].median(), 2),
            "min": round(df[column].min(), 2),
            "max": round(df[column].max(), 2),
            "std": round(df[column].std(), 2)
        }

    categorical_columns = df.select_dtypes(include="object").columns

    categories = {}

    for column in categorical_columns:
        categories[column] = {
            "unique_values": int(df[column].nunique()),
            "most_common": df[column].mode().iloc[0]
        }

    return {
        "numeric": statistics,
        "categorical": categories
    }


if __name__ == "__main__":
    df = pd.read_csv("data/sales.csv")

    result = analyze_statistics(df)

    print("\nSTATISTICAL ANALYSIS")
    print("=" * 50)

    print("\nNUMERICAL STATISTICS")

    for column, stats in result["numeric"].items():
        print(f"\n{column}")
        print(f"  Mean: {stats['mean']}")
        print(f"  Median: {stats['median']}")
        print(f"  Min: {stats['min']}")
        print(f"  Max: {stats['max']}")
        print(f"  Std Dev: {stats['std']}")

    print("\nCATEGORICAL ANALYSIS")

    for column, stats in result["categorical"].items():
        print(f"\n{column}")
        print(f"  Unique values: {stats['unique_values']}")
        print(f"  Most common: {stats['most_common']}")
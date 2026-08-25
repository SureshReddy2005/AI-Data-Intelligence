import pandas as pd


def analyze_quality(df):
    missing = df.isnull().sum()
    missing = missing[missing > 0]

    duplicates = int(df.duplicated().sum())

    constant_columns = [
        column for column in df.columns
        if df[column].nunique(dropna=False) <= 1
    ]

    numeric_columns = df.select_dtypes(include="number").columns

    outliers = {}

    for column in numeric_columns:
        q1 = df[column].quantile(0.25)
        q3 = df[column].quantile(0.75)
        iqr = q3 - q1

        if iqr == 0:
            continue

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        count = int(
            ((df[column] < lower) | (df[column] > upper)).sum()
        )

        if count > 0:
            outliers[column] = count

    total_cells = df.shape[0] * df.shape[1]
    missing_cells = int(df.isnull().sum().sum())

    missing_rate = missing_cells / total_cells

    score = 100

    score -= min(missing_rate * 100, 30)
    score -= min(duplicates / len(df) * 100, 20)
    score -= min(len(outliers) * 2, 20)
    score -= min(len(constant_columns) * 5, 10)

    score = max(0, round(score, 2))

    return {
        "missing_values": missing.to_dict(),
        "duplicate_rows": duplicates,
        "constant_columns": constant_columns,
        "outliers": outliers,
        "missing_rate": round(missing_rate * 100, 2),
        "quality_score": score
    }


if __name__ == "__main__":
    df = pd.read_csv("data/sales.csv")

    quality = analyze_quality(df)

    print("\nDATA QUALITY REPORT")
    print("=" * 40)

    print(f"Quality Score: {quality['quality_score']}/100")
    print(f"Missing Rate: {quality['missing_rate']}%")
    print(f"Duplicate Rows: {quality['duplicate_rows']}")

    print("\nMissing Values:")
    print(quality["missing_values"])

    print("\nConstant Columns:")
    print(quality["constant_columns"])

    print("\nPotential Outliers:")
    print(quality["outliers"])
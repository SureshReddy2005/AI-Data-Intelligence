import pandas as pd


def profile_data(df):
    numeric_columns = df.select_dtypes(include="number").columns.tolist()
    categorical_columns = df.select_dtypes(include="object").columns.tolist()
    date_columns = []

    for column in categorical_columns:
        converted = pd.to_datetime(df[column], errors="coerce")
        if converted.notna().mean() > 0.8:
            date_columns.append(column)

    categorical_columns = [
        column for column in categorical_columns
        if column not in date_columns
    ]

    missing_values = df.isnull().sum()
    missing_values = missing_values[missing_values > 0].to_dict()

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": df.columns.tolist(),
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "date_columns": date_columns,
        "missing_values": missing_values,
        "duplicate_rows": int(df.duplicated().sum())
    }


if __name__ == "__main__":
    df = pd.read_csv("data/sales.csv")

    profile = profile_data(df)

    print("\nDATASET PROFILE")
    print("=" * 40)

    print(f"Rows: {profile['rows']}")
    print(f"Columns: {profile['columns']}")
    print(f"Duplicate rows: {profile['duplicate_rows']}")

    print("\nNumeric columns:")
    print(profile["numeric_columns"])

    print("\nCategorical columns:")
    print(profile["categorical_columns"])

    print("\nDate columns:")
    print(profile["date_columns"])

    print("\nMissing values:")
    print(profile["missing_values"])
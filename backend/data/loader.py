import pandas as pd


def load_csv(file_path):
    try:
        df = pd.read_csv(file_path)
        return df
    except Exception as e:
        raise ValueError(f"Could not load CSV file: {e}")


if __name__ == "__main__":
    df = load_csv("data/sales.csv")

    print("Dataset loaded successfully!")
    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")
    print("\nColumns:")
    print(list(df.columns))
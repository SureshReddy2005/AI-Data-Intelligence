import pandas as pd


def analyze_trends(df):
    df["order_date"] = pd.to_datetime(df["order_date"])

    monthly = (
        df.set_index("order_date")
        .resample("ME")
        .agg({
            "revenue": "sum",
            "profit": "sum",
            "quantity": "sum"
        })
    )

    monthly["revenue_growth"] = monthly["revenue"].pct_change() * 100
    monthly["profit_growth"] = monthly["profit"].pct_change() * 100

    best_revenue_month = monthly["revenue"].idxmax()
    worst_revenue_month = monthly["revenue"].idxmin()

    return {
        "monthly": monthly,
        "best_revenue_month": best_revenue_month,
        "worst_revenue_month": worst_revenue_month
    }


if __name__ == "__main__":
    df = pd.read_csv("data/sales.csv")

    trends = analyze_trends(df)

    print("\nTREND ANALYSIS")
    print("=" * 60)

    print("\nMonthly Performance:")

    print(
        trends["monthly"][
            ["revenue", "profit", "quantity",
             "revenue_growth", "profit_growth"]
        ].round(2)
    )

    print(
        f"\nBest Revenue Month: "
        f"{trends['best_revenue_month'].strftime('%B %Y')}"
    )

    print(
        f"Worst Revenue Month: "
        f"{trends['worst_revenue_month'].strftime('%B %Y')}"
    )
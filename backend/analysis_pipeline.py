import pandas as pd

from backend.data.profiler import profile_data
from backend.data.quality import analyze_quality

from backend.analytics.statistics import analyze_statistics
from backend.analytics.business_metrics import calculate_business_metrics
from backend.analytics.trend_analysis import analyze_trends
from backend.analytics.correlation import analyze_correlations
from backend.analytics.patterns import detect_patterns

from backend.insights.insight_engine import generate_insights
from backend.recommendations.recommendation_engine import generate_recommendations

def run_analysis(df):

    profile = profile_data(df)

    quality = analyze_quality(df)

    statistics = analyze_statistics(df)

    business_metrics = calculate_business_metrics(df)

    trends = analyze_trends(df)

    correlations = analyze_correlations(df)

    patterns = detect_patterns(df)

    insights = generate_insights(df)

    recommendations = generate_recommendations(df)

    return {
        "profile": profile,
        "quality": quality,
        "statistics": statistics,
        "business_metrics": business_metrics,
        "trends": trends,
        "correlations": correlations,
        "patterns": patterns,
        "insights": insights,
        "recommendations": recommendations
    }


if __name__ == "__main__":

    df = pd.read_csv("data/sales.csv")

    result = run_analysis(df)

    print("\n" + "=" * 70)
    print("AI DATA INTELLIGENCE - ANALYSIS PIPELINE")
    print("=" * 70)

    print("\nDATA PROFILE")
    print("-" * 40)
    print(result["profile"])

    print("\nDATA QUALITY")
    print("-" * 40)
    print(result["quality"])

    print("\nBUSINESS METRICS")
    print("-" * 40)
    print(result["business_metrics"])

    print("\nPATTERNS")
    print("-" * 40)

    for pattern in result["patterns"]:
        print("-", pattern["message"])

    print("\nINSIGHTS")
    print("-" * 40)

    for insight in result["insights"]:
        print("-", insight)

    print("\nRECOMMENDATIONS")
    print("-" * 40)

    for recommendation in result["recommendations"]:
        print("-", recommendation)

    print("\n" + "=" * 70)
    print("ANALYSIS COMPLETED")
    print("=" * 70)
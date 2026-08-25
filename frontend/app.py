import streamlit as st
import requests
import pandas as pd

API_URL = "http://127.0.0.1:8001"

st.set_page_config(
    page_title="AI Data Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("📊 AI Data Intelligence")
st.caption("AI-powered business analytics platform")

st.divider()

uploaded_file = st.file_uploader(
    "Upload your CSV dataset",
    type=["csv"]
)

if uploaded_file:

    df = pd.read_csv(uploaded_file)

    st.subheader("📋 Dataset Preview")
    st.dataframe(df.head(10), use_container_width=True)

    with st.spinner("🤖 AI is analyzing your dataset..."):

        try:
            response = requests.post(
                f"{API_URL}/analyze",
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "text/csv"
                    )
                }
            )

            if response.status_code == 200:

                data = response.json()
                analysis = data.get("analysis", {})
                metrics = analysis.get("business_metrics", {})

                st.success("Analysis completed successfully!")

                st.divider()

                # =========================
                # KPI CARDS
                # =========================

                st.header("📊 Key Business Metrics")

                c1, c2, c3, c4 = st.columns(4)

                revenue = metrics.get("total_revenue", 0)
                profit = metrics.get("total_profit", 0)
                margin = metrics.get("profit_margin", 0)
                quantity = metrics.get("total_quantity", 0)

                c1.metric(
                    "Total Revenue",
                    f"₹{revenue:,.0f}"
                )

                c2.metric(
                    "Total Profit",
                    f"₹{profit:,.0f}"
                )

                c3.metric(
                    "Profit Margin",
                    f"{margin:.2f}%"
                )

                c4.metric(
                    "Units Sold",
                    f"{quantity:,.0f}"
                )

                st.divider()

                # =========================
                # PRODUCT ANALYSIS
                # =========================

                product_revenue = metrics.get(
                    "product_revenue",
                    {}
                )

                product_profit = metrics.get(
                    "product_profit",
                    {}
                )

                if product_revenue:

                    st.header("🛍️ Product Performance")

                    col1, col2 = st.columns(2)

                    with col1:
                        st.subheader("Revenue by Product")

                        revenue_df = pd.DataFrame(
                            {
                                "Product": product_revenue.keys(),
                                "Revenue": product_revenue.values()
                            }
                        )

                        revenue_df = revenue_df.set_index("Product")

                        st.bar_chart(revenue_df)

                    with col2:
                        st.subheader("Profit by Product")

                        profit_df = pd.DataFrame(
                            {
                                "Product": product_profit.keys(),
                                "Profit": product_profit.values()
                            }
                        )

                        profit_df = profit_df.set_index("Product")

                        st.bar_chart(profit_df)

                st.divider()

                # =========================
                # REGIONAL ANALYSIS
                # =========================

                region_revenue = metrics.get(
                    "region_revenue",
                    {}
                )

                region_profit = metrics.get(
                    "region_profit",
                    {}
                )

                if region_revenue:

                    st.header("🌎 Regional Performance")

                    col1, col2 = st.columns(2)

                    with col1:

                        st.subheader("Revenue by Region")

                        region_revenue_df = pd.DataFrame(
                            {
                                "Region": region_revenue.keys(),
                                "Revenue": region_revenue.values()
                            }
                        ).set_index("Region")

                        st.bar_chart(region_revenue_df)

                    with col2:

                        st.subheader("Profit by Region")

                        region_profit_df = pd.DataFrame(
                            {
                                "Region": region_profit.keys(),
                                "Profit": region_profit.values()
                            }
                        ).set_index("Region")

                        st.bar_chart(region_profit_df)

                st.divider()

                # =========================
                # PATTERNS
                # =========================

                patterns = analysis.get("patterns", [])

                if patterns:

                    st.header("📈 Detected Patterns")

                    for pattern in patterns:

                        if isinstance(pattern, dict):

                            message = pattern.get(
                                "message",
                                "Pattern detected"
                            )

                            st.info(
                                f"**{message}**"
                            )

                        else:
                            st.info(str(pattern))

                # =========================
                # INSIGHTS
                # =========================

                insights = analysis.get("insights", [])

                if insights:

                    st.header("💡 AI Insights")

                    for insight in insights:

                        if isinstance(insight, dict):

                            message = insight.get(
                                "message",
                                str(insight)
                            )

                            st.markdown(
                                f"• {message}"
                            )

                        else:

                            st.markdown(
                                f"• {insight}"
                            )

                st.divider()

                # =========================
                # RECOMMENDATIONS
                # =========================

                recommendations = analysis.get(
                    "recommendations",
                    []
                )

                if recommendations:

                    st.header("🎯 AI Recommendations")

                    for recommendation in recommendations:

                        if isinstance(
                            recommendation,
                            dict
                        ):

                            message = recommendation.get(
                                "message",
                                str(recommendation)
                            )

                            st.success(
                                f"✓ {message}"
                            )

                        else:

                            st.success(
                                f"✓ {recommendation}"
                            )

            else:

                st.error(
                    f"API Error: {response.status_code}"
                )

                st.code(response.text)

        except requests.exceptions.ConnectionError:

            st.error(
                "❌ Cannot connect to the FastAPI backend."
            )

            st.info(
                "Make sure the backend is running on port 8001."
            )

else:

    st.info(
        "👆 Upload a CSV file to begin analysis."
    )
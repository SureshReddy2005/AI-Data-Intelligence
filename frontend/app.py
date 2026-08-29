import hashlib
import html
import pandas as pd
import requests
import streamlit as st

try:
    import plotly.express as px
    PLOTLY = True
except ImportError:
    PLOTLY = False


API_URL = "http://127.0.0.1:8001"


st.set_page_config(
    page_title="AI Data Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>
.block-container{
    max-width:1500px;
    padding-top:1.4rem;
    padding-bottom:3rem
}

.hero{
    padding:.4rem 0 1rem
}

.hero h1{
    font-size:2.8rem;
    font-weight:800;
    margin:0
}

.hero p{
    font-size:1.05rem;
    opacity:.62;
    margin-top:.35rem
}

.section-title{
    font-size:1.7rem;
    font-weight:750;
    margin:.4rem 0 1rem
}

.kpi{
    padding:1.05rem 1.15rem;
    border-radius:16px;
    border:1px solid rgba(128,128,128,.25);
    background:rgba(128,128,128,.055);
    min-height:118px
}

.kpi-label{
    font-size:.88rem;
    opacity:.7;
    font-weight:600
}

.kpi-value{
    font-size:1.9rem;
    font-weight:750;
    margin-top:.4rem
}

.kpi-sub{
    font-size:.76rem;
    opacity:.5;
    margin-top:.2rem
}

.card{
    padding:1rem 1.1rem;
    border-radius:14px;
    border:1px solid rgba(128,128,128,.22);
    background:rgba(128,128,128,.055);
    margin-bottom:.7rem
}

.footer{
    text-align:center;
    opacity:.45;
    padding:2rem 0 .5rem;
    font-size:.85rem
}

div[data-testid="stMetric"]{
    padding:1rem;
    border-radius:14px;
    border:1px solid rgba(128,128,128,.2);
    background:rgba(128,128,128,.045)
}
</style>
""", unsafe_allow_html=True)


def msg(x, default=""):
    return x.get("message", default) if isinstance(x, dict) else str(x)


def money(x):
    try:
        return f"₹{float(x):,.0f}"
    except:
        return "₹0"


def num(x, default=0):
    try:
        return float(x or 0)
    except:
        return default


def backend_ok():
    try:
        return requests.get(
            f"{API_URL}/health",
            timeout=3
        ).status_code == 200
    except:
        return False


def analyze_file(content, name):
    try:
        r = requests.post(
            f"{API_URL}/analyze",
            files={
                "file": (
                    name,
                    content,
                    "text/csv"
                )
            },
            timeout=120
        )

        if r.status_code != 200:
            return None, f"API Error: {r.status_code}\n{r.text}"

        return r.json(), None

    except requests.exceptions.ConnectionError:
        return (
            None,
            "Cannot connect to FastAPI. Start it with: "
            "uvicorn backend.main:app --reload --port 8001"
        )

    except requests.exceptions.Timeout:
        return None, "Analysis timed out. Please try again."

    except Exception as e:
        return None, f"Unexpected error: {e}"


def kpi(label, value, sub):
    st.markdown(
        f'''
        <div class="kpi">
            <div class="kpi-label">{html.escape(label)}</div>
            <div class="kpi-value">{html.escape(str(value))}</div>
            <div class="kpi-sub">{html.escape(sub)}</div>
        </div>
        ''',
        unsafe_allow_html=True
    )


def dict_df(d, key, value):
    return pd.DataFrame([
        {
            key: str(k),
            value: num(v)
        }
        for k, v in (d or {}).items()
    ])


def bar(df, x, y, title):
    if df.empty:
        st.info("No data available.")
        return

    if PLOTLY:
        fig = px.bar(
            df,
            x=x,
            y=y,
            title=title,
            text_auto=".2s"
        )

        fig.update_layout(
            height=360,
            margin=dict(
                l=10,
                r=10,
                t=45,
                b=10
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False
        )

        fig.update_traces(
            textposition="outside"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.bar_chart(
            df.set_index(x)[y],
            use_container_width=True
        )


def line(df, x, y, title):
    if df.empty:
        st.info("No data available.")
        return

    if PLOTLY:
        fig = px.line(
            df,
            x=x,
            y=y,
            title=title,
            markers=True
        )

        fig.update_layout(
            height=360,
            margin=dict(
                l=10,
                r=10,
                t=45,
                b=10
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:
        st.line_chart(
            df.set_index(x)[y],
            use_container_width=True
        )


# ============================================================
# TREND ANALYSIS
# ============================================================

def analyze_trends(df):

    df = df.copy()

    required_columns = [
        "order_date",
        "revenue",
        "profit",
        "quantity"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        return {
            "monthly": pd.DataFrame(),
            "best_revenue_month": None,
            "worst_revenue_month": None,
            "error": (
                "Missing required columns: "
                + ", ".join(missing_columns)
            )
        }

    df["order_date"] = pd.to_datetime(
        df["order_date"],
        errors="coerce"
    )

    df["revenue"] = pd.to_numeric(
        df["revenue"],
        errors="coerce"
    ).fillna(0)

    df["profit"] = pd.to_numeric(
        df["profit"],
        errors="coerce"
    ).fillna(0)

    df["quantity"] = pd.to_numeric(
        df["quantity"],
        errors="coerce"
    ).fillna(0)

    df = df.dropna(
        subset=["order_date"]
    )

    if df.empty:
        return {
            "monthly": pd.DataFrame(),
            "best_revenue_month": None,
            "worst_revenue_month": None,
            "error": "No valid order dates found."
        }

    monthly = (
        df.set_index("order_date")
        .resample("ME")
        .agg({
            "revenue": "sum",
            "profit": "sum",
            "quantity": "sum"
        })
    )

    monthly["revenue_growth"] = (
        monthly["revenue"].pct_change() * 100
    )

    monthly["profit_growth"] = (
        monthly["profit"].pct_change() * 100
    )

    best_revenue_month = monthly[
        "revenue"
    ].idxmax()

    worst_revenue_month = monthly[
        "revenue"
    ].idxmin()

    return {
        "monthly": monthly,
        "best_revenue_month": best_revenue_month,
        "worst_revenue_month": worst_revenue_month,
        "error": None
    }


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title("📊 AI Data Intelligence")

    st.caption(
        "Business Analytics Platform"
    )

    st.divider()

    page = st.radio(
        "Go to",
        [
            "🏠 Executive Dashboard",
            "📋 Dataset",
            "🧹 Data Quality",
            "🛍️ Product Performance",
            "🌎 Regional Performance",
            "📈 Trends",
            "🔍 Patterns",
            "💡 AI Insights",
            "🎯 Recommendations"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### Backend")

    if backend_ok():
        st.success("FastAPI Connected")
    else:
        st.error("FastAPI Disconnected")

    st.caption(API_URL)


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '''
    <div class="hero">
        <h1>📊 AI Data Intelligence</h1>
        <p>
            AI-powered business analytics and decision intelligence platform
        </p>
    </div>
    ''',
    unsafe_allow_html=True
)

st.divider()


# ============================================================
# FILE UPLOAD
# ============================================================

uploaded = st.file_uploader(
    "📁 Upload your CSV dataset",
    type=["csv"],
    help="Upload a CSV file to generate automated business intelligence."
)


if not uploaded:

    st.info(
        "👆 Upload a CSV file to begin your analysis."
    )

    st.markdown("### What you'll get")

    st.dataframe(
        pd.DataFrame({
            "Analysis": [
                "📊 Executive Dashboard",
                "🧹 Data Quality",
                "🛍️ Product Analysis",
                "🌎 Regional Analysis",
                "📈 Trend Analysis",
                "🔍 Pattern Detection",
                "💡 AI Insights",
                "🎯 Recommendations"
            ],
            "Description": [
                "Revenue, profit, margin, orders and business health.",
                "Completeness, duplicates, outliers and quality scoring.",
                "Product revenue, profit and profitability comparison.",
                "Regional revenue, profit and margin analysis.",
                "Time-based performance and business trends.",
                "Automatically detected business patterns.",
                "AI-generated findings from the dataset.",
                "Action-oriented suggestions based on the analysis."
            ]
        }),
        use_container_width=True,
        hide_index=True
    )

    st.stop()


# ============================================================
# READ DATASET
# ============================================================

content = uploaded.getvalue()

try:
    df = pd.read_csv(uploaded)

except Exception as e:
    st.error(
        f"Unable to read CSV file: {e}"
    )
    st.stop()


if df.empty:

    st.warning(
        "The uploaded CSV contains no rows."
    )

    st.stop()


# ============================================================
# BACKEND ANALYSIS
# ============================================================

file_hash = hashlib.md5(
    content
).hexdigest()


if st.session_state.get(
    "analysis_file_hash"
) != file_hash:

    with st.spinner(
        "🤖 AI is analyzing your dataset..."
    ):

        result, error = analyze_file(
            content,
            uploaded.name
        )

    if error:
        st.error(error)
        st.stop()

    st.session_state.analysis_file_hash = file_hash
    st.session_state.analysis_result = result


# ============================================================
# GET BACKEND RESULTS
# ============================================================

data = st.session_state.get(
    "analysis_result",
    {}
)

a = data.get(
    "analysis",
    {}
) or {}

m = a.get(
    "business_metrics",
    {}
) or {}

patterns = a.get(
    "patterns",
    []
) or []

insights = a.get(
    "insights",
    []
) or []

recommendations = a.get(
    "recommendations",
    []
) or []

trends = a.get(
    "trends",
    {}
) or {}

quality = a.get(
    "quality",
    {}
) or {}


# ============================================================
# BUSINESS METRICS
# ============================================================

revenue = num(
    m.get("total_revenue")
)

profit = num(
    m.get("total_profit")
)

margin = num(
    m.get("profit_margin")
)

qty = num(
    m.get("total_quantity")
)

orders = len(df)


product_revenue = (
    m.get("product_revenue", {})
    or {}
)

product_profit = (
    m.get("product_profit", {})
    or {}
)

region_revenue = (
    m.get("region_revenue", {})
    or {}
)

region_profit = (
    m.get("region_profit", {})
    or {}
)


top_product = (
    max(
        product_revenue,
        key=product_revenue.get
    )
    if product_revenue
    else "N/A"
)


best_region = (
    max(
        region_profit,
        key=region_profit.get
    )
    if region_profit
    else "N/A"
)


st.success(
    f"✅ Analysis completed successfully for **{uploaded.name}**"
)


# ============================================================
# EXECUTIVE DASHBOARD
# ============================================================

if page == "🏠 Executive Dashboard":

    st.markdown(
        '<div class="section-title">🏠 Executive Dashboard</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "A high-level view of business performance, profitability and AI findings."
    )

    c = st.columns(4)

    with c[0]:
        kpi(
            "💰 Total Revenue",
            money(revenue),
            "Overall sales"
        )

    with c[1]:
        kpi(
            "📈 Total Profit",
            money(profit),
            "Overall profit"
        )

    with c[2]:
        kpi(
            "📊 Profit Margin",
            f"{margin:.2f}%",
            "Profitability"
        )

    with c[3]:
        kpi(
            "📦 Units Sold",
            f"{qty:,.0f}",
            "Total quantity"
        )

    st.divider()

    st.markdown(
        "### 📌 Business Performance Indicators"
    )

    c = st.columns(4)

    avg_rev = (
        revenue / orders
        if orders
        else 0
    )

    avg_profit = (
        profit / orders
        if orders
        else 0
    )

    avg_price = (
        revenue / qty
        if qty
        else 0
    )

    with c[0]:
        kpi(
            "🧾 Orders",
            f"{orders:,}",
            "Transactions"
        )

    with c[1]:
        kpi(
            "💵 Avg. Revenue / Order",
            money(avg_rev),
            "Average order value"
        )

    with c[2]:
        kpi(
            "💰 Avg. Profit / Order",
            money(avg_profit),
            "Average contribution"
        )

    with c[3]:
        kpi(
            "🏷️ Avg. Selling Price",
            money(avg_price),
            "Revenue per unit"
        )

    st.divider()

    st.markdown(
        "### 📊 Revenue & Profit Overview"
    )

    c = st.columns(2)

    with c[0]:

        bar(
            pd.DataFrame({
                "Metric": [
                    "Revenue",
                    "Profit"
                ],
                "Amount": [
                    revenue,
                    profit
                ]
            }),
            "Metric",
            "Amount",
            "Revenue vs Profit"
        )

    with c[1]:

        bar(
            dict_df(
                product_revenue,
                "Product",
                "Revenue"
            ).sort_values(
                "Revenue",
                ascending=False
            ),
            "Product",
            "Revenue",
            "Revenue by Product"
        )

    st.divider()

    st.markdown(
        "### 🌎 Regional Performance"
    )

    bar(
        dict_df(
            region_revenue,
            "Region",
            "Revenue"
        ).sort_values(
            "Revenue",
            ascending=False
        ),
        "Region",
        "Revenue",
        "Revenue by Region"
    )

    st.divider()

    st.markdown(
        "### 🏆 Business Highlights"
    )

    c = st.columns(2)

    with c[0]:

        st.metric(
            "🛍️ Top Revenue Product",
            top_product
        )

        st.write(
            f"Revenue: **{money(product_revenue.get(top_product, 0))}**"
        )

    with c[1]:

        st.metric(
            "🌎 Most Profitable Region",
            best_region
        )

        st.write(
            f"Profit: **{money(region_profit.get(best_region, 0))}**"
        )

    st.divider()

    st.markdown(
        "### 🩺 Business Health"
    )

    if margin >= 25:

        st.success(
            f"🟢 **Strong profitability.** "
            f"Current profit margin is {margin:.2f}%."
        )

    elif margin >= 15:

        st.warning(
            f"🟡 **Moderate profitability.** "
            f"Current profit margin is {margin:.2f}%. "
            f"Pricing, discounts and operating costs should be monitored."
        )

    else:

        st.error(
            f"🔴 **Low profitability.** "
            f"Current profit margin is {margin:.2f}%. "
            f"Review pricing, discounts and costs."
        )

    if insights:

        st.markdown(
            "### 💡 AI Snapshot"
        )

        for i, x in enumerate(
            insights[:4],
            1
        ):

            st.markdown(
                f'''
                <div class="card">
                    <b>💡 Insight {i}</b>
                    <br><br>
                    {html.escape(msg(x, "Insight generated"))}
                </div>
                ''',
                unsafe_allow_html=True
            )


# ============================================================
# DATASET
# ============================================================

elif page == "📋 Dataset":

    st.markdown(
        '<div class="section-title">📋 Dataset Overview</div>',
        unsafe_allow_html=True
    )

    c = st.columns(4)

    c[0].metric(
        "Rows",
        f"{len(df):,}"
    )

    c[1].metric(
        "Columns",
        f"{len(df.columns):,}"
    )

    c[2].metric(
        "Missing Values",
        f"{int(df.isna().sum().sum()):,}"
    )

    c[3].metric(
        "File Size",
        f"{uploaded.size / 1024:.1f} KB"
    )

    st.divider()

    st.subheader(
        "🔎 Dataset Preview"
    )

    st.dataframe(
        df.head(50),
        use_container_width=True,
        height=450
    )

    st.divider()

    st.subheader(
        "📑 Dataset Information"
    )

    st.dataframe(
        pd.DataFrame({
            "Column": df.columns,
            "Data Type": [
                str(df[x].dtype)
                for x in df.columns
            ],
            "Missing Values": [
                int(df[x].isna().sum())
                for x in df.columns
            ],
            "Unique Values": [
                int(df[x].nunique())
                for x in df.columns
            ]
        }),
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# DATA QUALITY
# ============================================================

elif page == "🧹 Data Quality":

    st.markdown(
        '<div class="section-title">🧹 Data Quality & Structure</div>',
        unsafe_allow_html=True
    )

    if not quality:

        st.warning(
            "No quality analysis available."
        )

        st.stop()

    score = num(
        quality.get("quality_score")
    )

    missing_rate = num(
        quality.get("missing_rate")
    )

    duplicate_rows = int(
        num(quality.get("duplicate_rows"))
    )

    duplicate_rate = num(
        quality.get("duplicate_rate")
    )

    outlier_count = int(
        num(quality.get("outlier_count"))
    )

    completeness = max(
        0,
        100 - missing_rate
    )

    status = quality.get(
        "quality_status",
        "Unknown"
    )

    c = st.columns(4)

    c[0].metric(
        "Quality Score",
        f"{score:.1f}%"
    )

    c[1].metric(
        "Completeness",
        f"{completeness:.1f}%"
    )

    c[2].metric(
        "Duplicate Rows",
        f"{duplicate_rows:,}"
    )

    c[3].metric(
        "Duplicate Rate",
        f"{duplicate_rate:.1f}%"
    )

    st.divider()

    if score >= 90:

        st.success(
            f"🟢 **{status} data quality** — "
            f"the dataset is ready for analysis."
        )

    elif score >= 75:

        st.warning(
            f"🟡 **{status} data quality** — "
            f"some cleaning may improve the analysis."
        )

    else:

        st.error(
            f"🔴 **{status}** — "
            f"the dataset needs attention before analysis."
        )

    st.divider()

    st.subheader(
        "🔎 Column Information"
    )

    st.dataframe(
        pd.DataFrame({
            "Column": df.columns,
            "Data Type": [
                str(df[x].dtype)
                for x in df.columns
            ],
            "Missing Values": [
                int(df[x].isna().sum())
                for x in df.columns
            ],
            "Unique Values": [
                int(df[x].nunique())
                for x in df.columns
            ]
        }),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader(
        "📊 Backend Quality Report"
    )

    report = pd.DataFrame({
        "Metric": [
            "Quality Score",
            "Status",
            "Missing Rate",
            "Duplicate Rows",
            "Duplicate Rate",
            "Outlier Count",
            "Constant Columns",
            "Potential Outliers"
        ],
        "Value": [
            f"{score:.2f}/100",
            status,
            f"{missing_rate:.2f}%",
            duplicate_rows,
            f"{duplicate_rate:.2f}%",
            outlier_count,
            ", ".join(
                quality.get(
                    "constant_columns",
                    []
                )
            ) or "None",
            str(
                quality.get(
                    "outliers",
                    {}
                )
            )
        ]
    })

    st.dataframe(
        report,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# PRODUCT PERFORMANCE
# ============================================================

elif page == "🛍️ Product Performance":

    st.markdown(
        '<div class="section-title">🛍️ Product Performance</div>',
        unsafe_allow_html=True
    )

    if not product_revenue:

        st.info(
            "No product-level metrics were detected."
        )

        st.stop()

    rev = (
        dict_df(
            product_revenue,
            "Product",
            "Revenue"
        )
        .sort_values(
            "Revenue",
            ascending=False
        )
    )

    prof = (
        dict_df(
            product_profit,
            "Product",
            "Profit"
        )
        .sort_values(
            "Profit",
            ascending=False
        )
    )

    c = st.columns(2)

    with c[0]:

        bar(
            rev,
            "Product",
            "Revenue",
            "Revenue by Product"
        )

    with c[1]:

        bar(
            prof,
            "Product",
            "Profit",
            "Profit by Product"
        )

    table = rev.copy()

    table["Profit"] = (
        table["Product"]
        .map(product_profit)
        .fillna(0)
    )

    table["Margin"] = (
        table["Profit"]
        / table["Revenue"]
        * 100
    ).fillna(0)

    st.divider()

    st.subheader(
        "📋 Product Performance Table"
    )

    display = table.copy()

    display["Revenue"] = (
        display["Revenue"]
        .map(money)
    )

    display["Profit"] = (
        display["Profit"]
        .map(money)
    )

    display["Margin"] = (
        display["Margin"]
        .map(
            lambda x: f"{x:.2f}%"
        )
    )

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# REGIONAL PERFORMANCE
# ============================================================

elif page == "🌎 Regional Performance":

    st.markdown(
        '<div class="section-title">🌎 Regional Performance</div>',
        unsafe_allow_html=True
    )

    if not region_revenue:

        st.info(
            "No regional metrics were detected."
        )

        st.stop()

    rev = (
        dict_df(
            region_revenue,
            "Region",
            "Revenue"
        )
        .sort_values(
            "Revenue",
            ascending=False
        )
    )

    prof = (
        dict_df(
            region_profit,
            "Region",
            "Profit"
        )
        .sort_values(
            "Profit",
            ascending=False
        )
    )

    c = st.columns(2)

    with c[0]:

        bar(
            rev,
            "Region",
            "Revenue",
            "Revenue by Region"
        )

    with c[1]:

        bar(
            prof,
            "Region",
            "Profit",
            "Profit by Region"
        )

    table = rev.copy()

    table["Profit"] = (
        table["Region"]
        .map(region_profit)
        .fillna(0)
    )

    table["Margin"] = (
        table["Profit"]
        / table["Revenue"]
        * 100
    ).fillna(0)

    display = table.copy()

    display["Revenue"] = (
        display["Revenue"]
        .map(money)
    )

    display["Profit"] = (
        display["Profit"]
        .map(money)
    )

    display["Margin"] = (
        display["Margin"]
        .map(
            lambda x: f"{x:.2f}%"
        )
    )

    st.divider()

    st.subheader(
        "📋 Regional Performance Table"
    )

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# TREND ANALYSIS - UPDATED
# ============================================================

elif page == "📈 Trends":

    st.markdown(
        '<div class="section-title">📈 Trend Analysis</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Monthly revenue, profit and quantity performance with growth analysis."
    )

    # Run local trend analysis
    trend_data = analyze_trends(df)

    if trend_data.get("error"):

        st.warning(
            f"⚠️ {trend_data['error']}"
        )

        st.stop()

    monthly = trend_data["monthly"]

    if monthly.empty:

        st.info(
            "No valid trend data is available."
        )

        st.stop()

    # --------------------------------------------------------
    # BEST AND WORST MONTH
    # --------------------------------------------------------

    best_month = (
        trend_data["best_revenue_month"]
    )

    worst_month = (
        trend_data["worst_revenue_month"]
    )

    best_revenue = monthly.loc[
        best_month,
        "revenue"
    ]

    worst_revenue = monthly.loc[
        worst_month,
        "revenue"
    ]

    st.markdown(
        "### 🏆 Revenue Highlights"
    )

    c = st.columns(2)

    with c[0]:

        kpi(
            "📈 Best Revenue Month",
            best_month.strftime("%B %Y"),
            f"Revenue: {money(best_revenue)}"
        )

    with c[1]:

        kpi(
            "📉 Lowest Revenue Month",
            worst_month.strftime("%B %Y"),
            f"Revenue: {money(worst_revenue)}"
        )

    st.divider()

    # --------------------------------------------------------
    # MONTHLY PERFORMANCE TABLE
    # --------------------------------------------------------

    st.markdown(
        "### 📋 Monthly Performance"
    )

    display = monthly.reset_index()

    display["order_date"] = (
        display["order_date"]
        .dt.strftime("%B %Y")
    )

    display = display.rename(
        columns={
            "order_date": "Month",
            "revenue": "Revenue",
            "profit": "Profit",
            "quantity": "Quantity",
            "revenue_growth": "Revenue Growth",
            "profit_growth": "Profit Growth"
        }
    )

    display["Revenue"] = (
        display["Revenue"]
        .map(money)
    )

    display["Profit"] = (
        display["Profit"]
        .map(money)
    )

    display["Quantity"] = (
        display["Quantity"]
        .map(
            lambda x: f"{x:,.0f}"
        )
    )

    display["Revenue Growth"] = (
        display["Revenue Growth"]
        .map(
            lambda x:
            "—"
            if pd.isna(x)
            else f"{x:.2f}%"
        )
    )

    display["Profit Growth"] = (
        display["Profit Growth"]
        .map(
            lambda x:
            "—"
            if pd.isna(x)
            else f"{x:.2f}%"
        )
    )

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # --------------------------------------------------------
    # MONTHLY REVENUE
    # --------------------------------------------------------

    st.markdown(
        "### 💰 Monthly Revenue Trend"
    )

    revenue_chart = monthly.reset_index()

    revenue_chart["Month"] = (
        revenue_chart["order_date"]
        .dt.strftime("%b %Y")
    )

    line(
        revenue_chart,
        "Month",
        "revenue",
        "Monthly Revenue"
    )

    # --------------------------------------------------------
    # MONTHLY PROFIT
    # --------------------------------------------------------

    st.markdown(
        "### 📈 Monthly Profit Trend"
    )

    profit_chart = monthly.reset_index()

    profit_chart["Month"] = (
        profit_chart["order_date"]
        .dt.strftime("%b %Y")
    )

    line(
        profit_chart,
        "Month",
        "profit",
        "Monthly Profit"
    )

    # --------------------------------------------------------
    # MONTHLY QUANTITY
    # --------------------------------------------------------

    st.markdown(
        "### 📦 Monthly Quantity Trend"
    )

    quantity_chart = monthly.reset_index()

    quantity_chart["Month"] = (
        quantity_chart["order_date"]
        .dt.strftime("%b %Y")
    )

    line(
        quantity_chart,
        "Month",
        "quantity",
        "Monthly Quantity Sold"
    )

    # --------------------------------------------------------
    # GROWTH ANALYSIS
    # --------------------------------------------------------

    st.divider()

    st.markdown(
        "### 📊 Growth Analysis"
    )

    growth_chart = monthly.reset_index()

    growth_chart["Month"] = (
        growth_chart["order_date"]
        .dt.strftime("%b %Y")
    )

    growth_chart = growth_chart.dropna(
        subset=[
            "revenue_growth",
            "profit_growth"
        ],
        how="all"
    )

    if not growth_chart.empty:

        if PLOTLY:

            fig = px.line(
                growth_chart,
                x="Month",
                y=[
                    "revenue_growth",
                    "profit_growth"
                ],
                title="Revenue vs Profit Growth",
                markers=True
            )

            fig.update_layout(
                height=380,
                margin=dict(
                    l=10,
                    r=10,
                    t=45,
                    b=10
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                yaxis_title="Growth (%)",
                xaxis_title=""
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.line_chart(
                growth_chart.set_index(
                    "Month"
                )[
                    [
                        "revenue_growth",
                        "profit_growth"
                    ]
                ],
                use_container_width=True
            )


# ============================================================
# PATTERNS
# ============================================================

elif page == "🔍 Patterns":

    st.markdown(
        '<div class="section-title">🔍 Detected Patterns</div>',
        unsafe_allow_html=True
    )

    if not patterns:

        st.info(
            "No significant patterns were detected."
        )

        st.stop()

    st.caption(
        f"{len(patterns)} pattern(s) detected from your dataset."
    )

    st.divider()

    for i, x in enumerate(
        patterns,
        1
    ):

        st.markdown(
            f'''
            <div class="card">
                <b>🔎 Pattern {i}</b>
                <br><br>
                {html.escape(msg(x, "Pattern detected"))}
            </div>
            ''',
            unsafe_allow_html=True
        )


# ============================================================
# AI INSIGHTS
# ============================================================

elif page == "💡 AI Insights":

    st.markdown(
        '<div class="section-title">💡 AI Insights</div>',
        unsafe_allow_html=True
    )

    if not insights:

        st.info(
            "No AI insights were generated."
        )

        st.stop()

    st.caption(
        f"{len(insights)} AI-powered insight(s) generated."
    )

    st.divider()

    for i, x in enumerate(
        insights,
        1
    ):

        st.markdown(
            f'''
            <div class="card">
                <b>💡 Insight {i}</b>
                <br><br>
                {html.escape(msg(x, "Insight generated"))}
            </div>
            ''',
            unsafe_allow_html=True
        )


# ============================================================
# RECOMMENDATIONS
# ============================================================

elif page == "🎯 Recommendations":

    st.markdown(
        '<div class="section-title">🎯 AI Recommendations</div>',
        unsafe_allow_html=True
    )

    if not recommendations:

        st.info(
            "No recommendations were generated."
        )

        st.stop()

    st.caption(
        f"{len(recommendations)} recommendation(s) generated."
    )

    st.divider()

    for i, x in enumerate(
        recommendations,
        1
    ):

        st.markdown(
            f'''
            <div class="card">
                <b>🎯 Recommendation {i}</b>
                <br><br>
                {html.escape(msg(x, "Recommendation generated"))}
            </div>
            ''',
            unsafe_allow_html=True
        )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown(
    '''
    <div class="footer">
        AI Data Intelligence • Automated Business Analytics
    </div>
    ''',
    unsafe_allow_html=True
)
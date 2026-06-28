import streamlit as st
import plotly.express as px
import utils

# -------------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------------

st.set_page_config(
    page_title="Payment Revenue Dashboard",
    page_icon="💳",
    layout="wide"
)

st.title("💳 Payment Revenue Intelligence Dashboard")
st.markdown("Built using the IBM Financial Transactions Dataset")

st.divider()

# -------------------------------------------------------
# LOAD DATA
# -------------------------------------------------------

transactions, users, cards, mcc, fraud = utils.load_data()

transactions = utils.preprocess_transactions(transactions)

# -------------------------------------------------------
# SIDEBAR
# -------------------------------------------------------

st.sidebar.header("Dashboard Filters")

# Year Filter
years = sorted(transactions["Year"].unique())

selected_year = st.sidebar.multiselect(
    "Select Year",
    years,
    default=years
)

transactions = transactions[
    transactions["Year"].isin(selected_year)
]

# State Filter
states = sorted(
    transactions["merchant_state"]
    .dropna()
    .unique()
)

selected_state = st.sidebar.multiselect(
    "Merchant State",
    states,
    default=states
)

transactions = transactions[
    transactions["merchant_state"]
    .isin(selected_state)
]

# Payment Method Filter
methods = sorted(
    transactions["use_chip"]
    .dropna()
    .unique()
)

selected_method = st.sidebar.multiselect(
    "Payment Method",
    methods,
    default=methods
)

transactions = transactions[
    transactions["use_chip"]
    .isin(selected_method)
]

st.sidebar.write("---")

st.sidebar.write(
    f"Transactions : {len(transactions):,}"
)

# -------------------------------------------------------
# KPI SECTION
# -------------------------------------------------------

st.subheader("📊 Dashboard Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Revenue",
    f"${utils.total_revenue(transactions):,.2f}"
)

c2.metric(
    "Transactions",
    f"{utils.total_transactions(transactions):,}"
)

c3.metric(
    "Customers",
    f"{utils.total_customers(users):,}"
)

c4.metric(
    "Merchants",
    f"{utils.total_merchants(transactions):,}"
)

c5, c6, c7, c8 = st.columns(4)

c5.metric(
    "Average Transaction",
    f"${utils.average_transaction(transactions):,.2f}"
)

c6.metric(
    "Highest Transaction",
    f"${utils.highest_transaction(transactions):,.2f}"
)

c7.metric(
    "Lowest Transaction",
    f"${utils.lowest_transaction(transactions):,.2f}"
)

c8.metric(
    "States",
    utils.total_states(transactions)
)

st.divider()

# -------------------------------------------------------
# REVENUE TREND
# -------------------------------------------------------

st.subheader("📈 Monthly Revenue Trend")

trend = utils.revenue_trend(transactions)

fig = px.line(
    trend,
    x="Month",
    y="revenue",
    markers=True,
    title="Monthly Revenue"
)

fig.update_layout(height=450)

st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------------
# PAYMENT ANALYSIS
# -------------------------------------------------------

left, right = st.columns(2)

with left:

    st.subheader("💳 Payment Methods")

    method = utils.payment_method(transactions)

    fig = px.pie(
        values=method.values,
        names=method.index,
        hole=0.45
    )

    fig.update_layout(height=450)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    st.subheader("⚠ Transaction Errors")

    err = utils.errors(transactions)

    fig = px.bar(
        x=err.index,
        y=err.values,
        color=err.values
    )

    fig.update_layout(height=450)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# -------------------------------------------------------
# DATA QUALITY
# -------------------------------------------------------

st.subheader("📋 Data Quality")

quality = utils.data_quality(transactions)

q1, q2, q3, q4 = st.columns(4)

q1.metric("Rows", quality["Rows"])

q2.metric("Columns", quality["Columns"])

q3.metric("Duplicates", quality["Duplicates"])

q4.metric("Missing Values", quality["Missing Values"])

st.divider()

# ============================================================
# REVENUE BY STATE
# ============================================================

st.subheader("📍 Revenue by State")

state = utils.revenue_by_state(transactions)

fig = px.bar(
    x=state.index,
    y=state.values,
    color=state.values,
    labels={
        "x": "State",
        "y": "Revenue ($)"
    },
    title="Top States by Revenue"
)

fig.update_layout(height=500)

st.plotly_chart(fig, use_container_width=True)

# ============================================================
# REVENUE BY CITY
# ============================================================

st.subheader("🏙 Revenue by City")

city = utils.revenue_by_city(transactions)

fig = px.bar(
    x=city.index,
    y=city.values,
    color=city.values,
    labels={
        "x": "City",
        "y": "Revenue ($)"
    },
    title="Top Cities"
)

fig.update_layout(height=500)

st.plotly_chart(fig, use_container_width=True)

# ============================================================
# TOP MERCHANTS
# ============================================================

st.subheader("🏪 Top 10 Merchants")

merchant = utils.top_merchants(transactions)

merchant_df = merchant.reset_index()
merchant_df.columns = ["Merchant ID", "Revenue"]

fig = px.bar(
    merchant_df,
    x="Merchant ID",
    y="Revenue",
    color="Revenue",
    text_auto=".2s"
)

fig.update_layout(height=500)

st.plotly_chart(fig, use_container_width=True)

# ============================================================
# TOP CUSTOMERS
# ============================================================

st.subheader("👤 Top 10 Customers")

customer = utils.top_customers(transactions)

customer_df = customer.reset_index()
customer_df.columns = ["Customer ID", "Revenue"]

fig = px.bar(
    customer_df,
    x="Customer ID",
    y="Revenue",
    color="Revenue",
    text_auto=".2s"
)

fig.update_layout(height=500)

st.plotly_chart(fig, use_container_width=True)

# ============================================================
# MERCHANT CATEGORY
# ============================================================

st.subheader("🛒 Revenue by Merchant Category")

category = utils.merchant_category(transactions, mcc)

category_df = category.reset_index()
category_df.columns = ["Category", "Revenue"]

fig = px.pie(
    category_df,
    names="Category",
    values="Revenue",
    hole=0.45
)

fig.update_layout(height=600)

st.plotly_chart(fig, use_container_width=True)

# ============================================================
# DAILY REVENUE
# ============================================================

st.subheader("📅 Daily Revenue")

daily = utils.daily_revenue(transactions)

fig = px.line(
    daily,
    x="Day",
    y="revenue",
    markers=True
)

fig.update_layout(height=500)

st.plotly_chart(fig, use_container_width=True)

# ============================================================
# MONTHLY GROWTH
# ============================================================

st.subheader("📈 Monthly Growth (%)")

growth = utils.monthly_growth(transactions)

fig = px.bar(
    growth,
    x="Month",
    y="Growth %",
    color="Growth %",
    text_auto=".1f"
)

fig.update_layout(height=500)

st.plotly_chart(fig, use_container_width=True)

# ============================================================
# TRANSACTION TYPE
# ============================================================

st.subheader("💳 Debit vs Credit")

types = utils.transaction_type(transactions)

type_df = types.reset_index()
type_df.columns = ["Transaction Type", "Count"]

fig = px.pie(
    type_df,
    names="Transaction Type",
    values="Count",
    hole=0.45
)

fig.update_layout(height=450)

st.plotly_chart(fig, use_container_width=True)

# ============================================================
# TOP 20 TRANSACTIONS
# ============================================================

st.subheader("💰 Largest Transactions")

largest = transactions.sort_values(
    "revenue",
    ascending=False
).head(20)

st.dataframe(
    largest[
        [
            "date",
            "client_id",
            "merchant_id",
            "merchant_city",
            "merchant_state",
            "revenue",
            "transaction_type"
        ]
    ],
    use_container_width=True
)

# ============================================================
# DOWNLOAD DATA
# ============================================================

st.subheader("⬇ Download Processed Data")

csv = transactions.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Processed CSV",
    data=csv,
    file_name="processed_transactions.csv",
    mime="text/csv"
)

st.success("✅ Dashboard Loaded Successfully")
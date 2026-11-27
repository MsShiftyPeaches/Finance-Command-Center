import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Finance Command Center",
    page_icon="💰",
    layout="wide"
)

st.title("💰 Finance Command Center")
st.caption("Personal Finance Dashboard")

# Sidebar
st.sidebar.header("Workbook Upload")
uploaded_file = st.sidebar.file_uploader(
    "Upload your finance workbook",
    type=["xlsx", "xlsm"]
)

if uploaded_file is None:
    st.info("Upload your Excel workbook to begin.")
    st.stop()

# Load Transactions Sheet
try:
    df = pd.read_excel(
        uploaded_file,
        sheet_name="Transactions",
        engine="openpyxl"
    )
except Exception as e:
    st.error(f"Could not load Transactions sheet: {e}")
    st.stop()

# Clean numeric fields
for col in ["Debit", "Credit"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# Date handling
if "Date" in df.columns:
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# Net amount
df["Net"] = df["Credit"] - df["Debit"]

# KPIs
total_income = df["Credit"].sum()
total_expenses = df["Debit"].sum()
net_cash_flow = total_income - total_expenses
transaction_count = len(df)

st.subheader("Executive Summary")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Income",
    f"${total_income:,.2f}"
)

col2.metric(
    "Expenses",
    f"${total_expenses:,.2f}"
)

col3.metric(
    "Net Cash Flow",
    f"${net_cash_flow:,.2f}"
)

col4.metric(
    "Transactions",
    f"{transaction_count:,}"
)

st.divider()

# Monthly Cash Flow
if "Date" in df.columns:
    st.subheader("Monthly Cash Flow")

    monthly = (
        df.groupby(df["Date"].dt.to_period("M"))["Net"]
        .sum()
        .reset_index()
    )

    monthly["Date"] = monthly["Date"].astype(str)

    fig_cashflow = px.bar(
        monthly,
        x="Date",
        y="Net",
        title="Cash Flow By Month",
        color="Net"
    )

    st.plotly_chart(
        fig_cashflow,
        use_container_width=True
    )

# Spending Analysis
chart_col1, chart_col2 = st.columns(2)

with chart_col1:

    st.subheader("Top Spending Categories")

    if "Category" in df.columns:

        category_spend = (
            df.groupby("Category")["Debit"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

        fig_categories = px.bar(
            category_spend,
            title="Top 10 Categories"
        )

        st.plotly_chart(
            fig_categories,
            use_container_width=True
        )

with chart_col2:

    st.subheader("Spending Distribution")

    if "Category" in df.columns:

        category_pie = (
            df.groupby("Category")["Debit"]
            .sum()
            .reset_index()
        )

        fig_pie = px.pie(
            category_pie,
            names="Category",
            values="Debit"
        )

        st.plotly_chart(
            fig_pie,
            use_container_width=True
        )

# Transaction Search
st.divider()
st.subheader("Transaction Explorer")

search = st.text_input(
    "Search transaction descriptions"
)

filtered_df = df.copy()

if search:
    filtered_df = filtered_df[
        filtered_df["Description"]
        .astype(str)
        .str.contains(search, case=False, na=False)
    ]

st.dataframe(
    filtered_df.sort_values(
        by="Date",
        ascending=False
    ),
    use_container_width=True
)

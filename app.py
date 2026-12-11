
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Sales Forecasting Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
.block-container {
    padding-top: 1.5rem;
}
[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}
h1 {
    color: #172554;
}
h2, h3 {
    color: #1e3a8a;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    paths = [
        Path("outputs/cleaned_sales.csv"),
        Path("dataset/sales_data.csv")
    ]

    for path in paths:
        if path.exists():
            return pd.read_csv(path)

    return None


df = load_data()

if df is None:
    st.error("Sales dataset not found. Check your dataset folder.")
    st.stop()

# ---------------- COLUMN MAPPING ----------------
def find_column(options):
    for column in options:
        if column in df.columns:
            return column
    return None


date_col = find_column(["Date", "Sale_Date"])
sales_col = find_column(["Sales", "Sales_Amount", "Total_Sales"])
quantity_col = find_column(["Quantity_Sold", "Quantity"])
region_col = find_column(["Region", "State"])
product_col = find_column(["Product_Category", "Product"])
channel_col = find_column(["Sales_Channel", "Channel"])
rep_col = find_column(["Sales_Rep"])

if not date_col or not sales_col:
    st.error("Required date or sales column is missing.")
    st.write("Available columns:", df.columns.tolist())
    st.stop()

df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
df[sales_col] = pd.to_numeric(df[sales_col], errors="coerce")
df = df.dropna(subset=[date_col, sales_col])

if quantity_col:
    df[quantity_col] = pd.to_numeric(
        df[quantity_col], errors="coerce"
    ).fillna(0)

# ---------------- HEADER ----------------
st.title("📊 Sales Analytics Dashboard")
st.write(
    "Monitor business performance, analyze sales trends "
    "and explore future sales predictions."
)

st.divider()

# ---------------- SIDEBAR FILTERS ----------------
st.sidebar.title("🎯 Dashboard Filters")

filtered = df.copy()

def add_filter(label, column):
    global filtered

    if column:
        options = sorted(
            filtered[column].dropna().unique().tolist(),
            key=str
        )

        selected = st.sidebar.multiselect(
            label,
            options,
            default=options
        )

        filtered = filtered[filtered[column].isin(selected)]


add_filter("Region", region_col)
add_filter("Product", product_col)
add_filter("Sales Channel", channel_col)
add_filter("Sales Representative", rep_col)

min_date = df[date_col].min().date()
max_date = df[date_col].max().date()

date_range = st.sidebar.date_input(
    "Sale Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    filtered = filtered[
        (filtered[date_col].dt.date >= date_range[0]) &
        (filtered[date_col].dt.date <= date_range[1])
    ]

if filtered.empty:
    st.warning("No sales data found for these filters.")
    st.stop()

# ---------------- KPI CARDS ----------------
total_sales = filtered[sales_col].sum()
average_sales = filtered[sales_col].mean()
total_quantity = (
    filtered[quantity_col].sum() if quantity_col else 0
)
total_records = len(filtered)

st.subheader("📌 Business Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Sales", f"{total_sales:,.2f}")
c2.metric("Average Sales", f"{average_sales:,.2f}")
c3.metric("Units Sold", f"{total_quantity:,.0f}")
c4.metric("Total Records", f"{total_records:,}")

st.divider()

# ---------------- SALES BY REGION ----------------
st.subheader("📍 Sales Performance")

left, right = st.columns(2)

if region_col:
    with left:
        region_data = (
            filtered.groupby(region_col)[sales_col]
            .sum()
            .reset_index()
            .sort_values(sales_col, ascending=False)
        )

        fig1 = px.bar(
            region_data,
            x=region_col,
            y=sales_col,
            title="Sales by Region",
            color=sales_col,
            color_continuous_scale="Blues"
        )

        fig1.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white"
        )

        st.plotly_chart(fig1, use_container_width=True)

# ---------------- SALES BY PRODUCT ----------------
if product_col:
    with right:
        product_data = (
            filtered.groupby(product_col)[sales_col]
            .sum()
            .reset_index()
            .sort_values(sales_col, ascending=False)
        )

        fig2 = px.bar(
            product_data,
            x=product_col,
            y=sales_col,
            title="Sales by Product",
            color=sales_col,
            color_continuous_scale="Teal"
        )

        fig2.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white"
        )

        st.plotly_chart(fig2, use_container_width=True)

st.divider()

# ---------------- MONTHLY SALES TREND ----------------
st.subheader("📈 Sales Trends")

left, right = st.columns(2)

with left:
    monthly = (
        filtered.set_index(date_col)[sales_col]
        .resample("ME")
        .sum()
        .reset_index()
    )

    fig3 = px.line(
        monthly,
        x=date_col,
        y=sales_col,
        title="Monthly Sales Trend",
        markers=True
    )

    fig3.update_traces(line=dict(width=3))
    st.plotly_chart(fig3, use_container_width=True)

# ---------------- SALES CHANNEL ----------------
if channel_col:
    with right:
        channel_data = (
            filtered.groupby(channel_col)[sales_col]
            .sum()
            .reset_index()
        )

        fig4 = px.pie(
            channel_data,
            names=channel_col,
            values=sales_col,
            title="Sales by Channel",
            hole=0.45
        )

        st.plotly_chart(fig4, use_container_width=True)

st.divider()

# ---------------- SALES REPRESENTATIVE ----------------
if rep_col:
    st.subheader("👥 Sales Representative Performance")

    rep_data = (
        filtered.groupby(rep_col)[sales_col]
        .sum()
        .reset_index()
        .sort_values(sales_col, ascending=False)
    )

    fig5 = px.bar(
        rep_data,
        x=rep_col,
        y=sales_col,
        title="Sales by Representative",
        color=sales_col,
        color_continuous_scale="Viridis"
    )

    st.plotly_chart(fig5, use_container_width=True)

st.divider()

# ---------------- FUTURE SALES FORECAST ----------------
st.subheader("🔮 Future Sales Forecast")

forecast_path = Path("outputs/forecast_results.xlsx")

if forecast_path.exists():

    forecast = pd.read_excel(forecast_path)

    if {"Date", "Predicted_Sales"}.issubset(forecast.columns):

        forecast["Date"] = pd.to_datetime(
            forecast["Date"], errors="coerce"
        )

        forecast["Predicted_Sales"] = pd.to_numeric(
            forecast["Predicted_Sales"], errors="coerce"
        )

        forecast = forecast.dropna(
            subset=["Date", "Predicted_Sales"]
        )

        f1, f2 = st.columns(2)

        f1.metric(
            "Forecast Total",
            f"{forecast['Predicted_Sales'].sum():,.2f}"
        )

        f2.metric(
            "Average Predicted Sales",
            f"{forecast['Predicted_Sales'].mean():,.2f}"
        )

        fig6 = px.line(
            forecast,
            x="Date",
            y="Predicted_Sales",
            markers=True,
            title="Predicted Future Sales",
            color_discrete_sequence=["#2563eb"]
        )

        st.plotly_chart(fig6, use_container_width=True)

        st.download_button(
            "📥 Download Forecast CSV",
            forecast.to_csv(index=False),
            file_name="sales_forecast.csv",
            mime="text/csv"
        )

        st.dataframe(forecast, use_container_width=True)

    else:
        st.warning("Forecast file does not contain the expected columns.")

else:
    st.info("Generate your forecast first.")

# ---------------- DATA TABLE ----------------
st.divider()

st.subheader("📋 Sales Data")

st.dataframe(filtered, use_container_width=True)

st.download_button(
    "📥 Download Sales Data",
    filtered.to_csv(index=False),
    file_name="sales_data.csv",
    mime="text/csv"
)

# ---------------- FOOTER ----------------
st.divider()

st.caption(
    "Sales Forecasting Dashboard | Python | Pandas | "
    "Plotly | Streamlit | Machine Learning"
)


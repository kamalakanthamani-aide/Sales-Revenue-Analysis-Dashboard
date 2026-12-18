
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------- Page Configuration ----------
st.set_page_config(
    page_title="Sales & Revenue Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Lavender Theme ----------
st.markdown("""
<style>
    .stApp {
        background-color: #F3EFFF;
    }

    [data-testid="stSidebar"] {
        background-color: #E6DCFF;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #D8C9FF;
        padding: 20px;
        border-radius: 14px;
        box-shadow: 0 3px 10px rgba(100,70,150,0.08);
    }

    [data-testid="stMetricLabel"] {
        color: #665487;
    }

    [data-testid="stMetricValue"] {
        color: #493477;
    }

    h1, h2, h3 {
        color: #493477;
    }

    p, label {
        color: #51436B;
    }

    .stButton button,
    .stDownloadButton button {
        background-color: #8B6BCB;
        color: white;
        border-radius: 10px;
        border: none;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #D8C9FF;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# ---------- Dashboard Heading ----------
st.title("📊 Sales & Revenue Analysis Dashboard")
st.caption("Monitor sales performance, revenue trends and business insights.")

# ---------- Sample Dataset ----------
@st.cache_data
def load_sample_data():
    file_path = Path(__file__).parent / "data" / "sample_sales_data.csv"
    df = pd.read_csv(file_path)
    df["Order Date"] = pd.to_datetime(
        df["Order Date"], errors="coerce"
    )
    return df


# ---------- Column Standardization ----------
def standardize_columns(df):

    aliases = {
        "Order Date": [
            "order date", "date", "order_date",
            "sales date", "transaction date"
        ],
        "Order ID": [
            "order id", "order_id", "invoice id",
            "transaction id", "order number"
        ],
        "Product": [
            "product", "product name", "item", "item name"
        ],
        "Category": [
            "category", "product category", "type"
        ],
        "Region": [
            "region", "location", "state", "city", "area"
        ],
        "Quantity": [
            "quantity", "qty", "units", "units sold"
        ],
        "Unit Price": [
            "unit price", "price", "selling price", "unit_price"
        ],
        "Revenue": [
            "revenue", "sales", "sales amount",
            "total", "amount", "total sales"
        ]
    }

    normalized = {
        str(c).strip().lower(): c for c in df.columns
    }

    rename = {}

    for standard, options in aliases.items():
        for option in options:
            if option in normalized:
                rename[normalized[option]] = standard
                break

    return df.rename(columns=rename)


# ---------- Data Preparation ----------
def prepare_data(raw):

    df = standardize_columns(raw.copy())

    required = [
        "Order Date",
        "Product",
        "Quantity",
        "Unit Price"
    ]

    missing = [
        c for c in required if c not in df.columns
    ]

    if missing:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing)
        )

    df["Order Date"] = pd.to_datetime(
        df["Order Date"], errors="coerce", dayfirst=True
    )

    df["Quantity"] = pd.to_numeric(
        df["Quantity"], errors="coerce"
    )

    df["Unit Price"] = pd.to_numeric(
        df["Unit Price"], errors="coerce"
    )

    if "Revenue" not in df.columns:
        df["Revenue"] = df["Quantity"] * df["Unit Price"]

    else:
        df["Revenue"] = pd.to_numeric(
            df["Revenue"], errors="coerce"
        )

        df["Revenue"] = df["Revenue"].fillna(
            df["Quantity"] * df["Unit Price"]
        )

    if "Order ID" not in df.columns:
        df["Order ID"] = range(1, len(df) + 1)

    if "Category" not in df.columns:
        df["Category"] = "Uncategorized"

    if "Region" not in df.columns:
        df["Region"] = "Not specified"

    df = df.dropna(
        subset=["Order Date", "Product", "Quantity", "Revenue"]
    )

    df = df[
        (df["Quantity"] >= 0) &
        (df["Revenue"] >= 0)
    ]

    if df.empty:
        raise ValueError("No valid sales records found.")

    df["Month"] = (
        df["Order Date"].dt.to_period("M").dt.to_timestamp()
    )

    return df


# ---------- Sidebar Controls ----------
st.sidebar.title("⚙️ Dashboard Controls")

uploaded_file = st.sidebar.file_uploader(
    "Upload Sales Dataset",
    type=["csv", "xlsx", "xls"]
)

try:

    if uploaded_file is not None:

        if uploaded_file.name.lower().endswith(".csv"):
            raw_df = pd.read_csv(uploaded_file)

        else:
            raw_df = pd.read_excel(uploaded_file)

        data = prepare_data(raw_df)

        st.sidebar.success("Dataset uploaded successfully!")

    else:

        data = prepare_data(load_sample_data())

        st.sidebar.info("Using sample sales dataset.")

except Exception as error:

    st.error(f"Unable to load data: {error}")
    st.info("Please check your dataset columns.")
    st.stop()


# ---------- Filters ----------
st.sidebar.subheader("Filter Data")

min_date = data["Order Date"].min().date()
max_date = data["Order Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date


products = sorted(
    data["Product"].dropna().astype(str).unique()
)

categories = sorted(
    data["Category"].dropna().astype(str).unique()
)

regions = sorted(
    data["Region"].dropna().astype(str).unique()
)

selected_products = st.sidebar.multiselect(
    "Select Products",
    products,
    default=products
)

selected_categories = st.sidebar.multiselect(
    "Select Categories",
    categories,
    default=categories
)

selected_regions = st.sidebar.multiselect(
    "Select Regions",
    regions,
    default=regions
)


# ---------- Filtered Dataset ----------
filtered = data[
    (data["Order Date"].dt.date >= start_date) &
    (data["Order Date"].dt.date <= end_date) &
    (data["Product"].astype(str).isin(selected_products)) &
    (data["Category"].astype(str).isin(selected_categories)) &
    (data["Region"].astype(str).isin(selected_regions))
].copy()


if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()


# ---------- KPI Calculations ----------
total_revenue = filtered["Revenue"].sum()

total_units = filtered["Quantity"].sum()

total_orders = filtered["Order ID"].nunique()

average_order_value = (
    total_revenue / total_orders
    if total_orders else 0
)


# ---------- KPI Cards ----------
st.subheader("Business Overview")

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "💰 Total Revenue",
    f"₹{total_revenue:,.0f}"
)

k2.metric(
    "📦 Units Sold",
    f"{total_units:,.0f}"
)

k3.metric(
    "🛒 Total Orders",
    f"{total_orders:,}"
)

k4.metric(
    "📈 Average Order Value",
    f"₹{average_order_value:,.0f}"
)

st.divider()


# ---------- Revenue Trend ----------
left, right = st.columns([1.6, 1])

with left:

    st.subheader("📈 Monthly Revenue Trend")

    monthly = (
        filtered.groupby("Month", as_index=False)["Revenue"]
        .sum()
        .sort_values("Month")
    )

    fig = px.line(
        monthly,
        x="Month",
        y="Revenue",
        markers=True,
        template="plotly",
        labels={
            "Month": "Month",
            "Revenue": "Revenue (₹)"
        }
    )

    fig.update_traces(
        line=dict(color="#8064B5", width=3),
        marker=dict(color="#A78BDA", size=8)
    )

    fig.update_layout(
        paper_bgcolor="#F3EFFF",
        plot_bgcolor="#F3EFFF",
        font_color="#493477",
        margin=dict(l=10, r=10, t=20, b=10),
        height=350
    )

    st.plotly_chart(fig, use_container_width=True)


# ---------- Category Analysis ----------
with right:

    st.subheader("🥧 Sales by Category")

    category_sales = (
        filtered.groupby("Category", as_index=False)["Revenue"]
        .sum()
    )

    fig2 = px.pie(
        category_sales,
        names="Category",
        values="Revenue",
        hole=0.55,
        template="plotly"
    )

    fig2.update_layout(
        paper_bgcolor="#F3EFFF",
        font_color="#493477",
        margin=dict(l=10, r=10, t=20, b=10),
        height=350
    )

    st.plotly_chart(fig2, use_container_width=True)


# ---------- Product and Region Analysis ----------
left2, right2 = st.columns(2)

with left2:

    st.subheader("🏆 Top 10 Products by Revenue")

    top_products = (
        filtered.groupby("Product", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
        .head(10)
    )

    fig3 = px.bar(
        top_products.sort_values("Revenue"),
        x="Revenue",
        y="Product",
        orientation="h",
        template="plotly",
        labels={
            "Revenue": "Revenue (₹)",
            "Product": "Product"
        }
    )

    fig3.update_traces(
        marker_color="#9675CC"
    )

    fig3.update_layout(
        paper_bgcolor="#F3EFFF",
        plot_bgcolor="#F3EFFF",
        font_color="#493477",
        margin=dict(l=10, r=10, t=20, b=10),
        height=380
    )

    st.plotly_chart(fig3, use_container_width=True)


with right2:

    st.subheader("🌍 Revenue by Region")

    region_sales = (
        filtered.groupby("Region", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
    )

    fig4 = px.bar(
        region_sales,
        x="Region",
        y="Revenue",
        color="Region",
        template="plotly",
        labels={
            "Revenue": "Revenue (₹)"
        }
    )

    fig4.update_layout(
        paper_bgcolor="#F3EFFF",
        plot_bgcolor="#F3EFFF",
        font_color="#493477",
        showlegend=False,
        margin=dict(l=10, r=10, t=20, b=10),
        height=380
    )

    st.plotly_chart(fig4, use_container_width=True)


# ---------- Sales Records ----------
st.divider()

st.subheader("📋 Filtered Sales Records")

display_columns = [
    "Order Date",
    "Order ID",
    "Product",
    "Category",
    "Region",
    "Quantity",
    "Unit Price",
    "Revenue"
]

st.dataframe(
    filtered[display_columns].sort_values(
        "Order Date", ascending=False
    ),
    use_container_width=True,
    hide_index=True
)


# ---------- Download CSV ----------
csv_data = filtered[display_columns].to_csv(
    index=False
).encode("utf-8")

st.download_button(
    "⬇️ Download Filtered Sales Data",
    data=csv_data,
    file_name="filtered_sales_data.csv",
    mime="text/csv"
)


# ---------- Footer ----------
st.divider()

st.caption(
    "Sales & Revenue Analysis Dashboard | "
    "Developed using Python, Streamlit, Pandas and Plotly"
)

import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from io import BytesIO

st.set_page_config(page_title="Sales & Revenue Dashboard", page_icon="📊", layout="wide")

st.title("📊 Sales & Revenue Analysis Dashboard")
st.caption("Explore sales performance, revenue trends and top-performing products.")

REQUIRED = ["Order_Date", "Product", "Category", "Region", "Quantity", "Unit_Price"]

def load_uploaded_file(uploaded):
    name = uploaded.name.lower()
    if name.endswith(".csv"):
        return pd.read_csv(uploaded)
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(uploaded)
    if name.endswith((".db", ".sqlite", ".sqlite3")):
        temp = "uploaded_database.sqlite"
        with open(temp, "wb") as f:
            f.write(uploaded.getvalue())
        conn = sqlite3.connect(temp)
        tables = pd.read_sql(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name", conn
        )["name"].tolist()
        if not tables:
            conn.close()
            raise ValueError("The database does not contain any tables.")
        selected = st.sidebar.selectbox("Choose database table", tables)
        data = pd.read_sql(f'SELECT * FROM "{selected}"', conn)
        conn.close()
        return data
    raise ValueError("Please upload a CSV, Excel, or SQLite database file.")

def prepare_data(data):
    data = data.copy()
    data.columns = [str(c).strip().replace(" ", "_") for c in data.columns]
    # Support common alternative column names
    aliases = {
        "Date": "Order_Date", "OrderDate": "Order_Date", "Product_Name": "Product",
        "ProductName": "Product", "Category_Name": "Category", "Quantity_Sold": "Quantity",
        "UnitPrice": "Unit_Price", "Price": "Unit_Price", "Sales_Amount": "Sales",
        "Revenue": "Sales", "Region_Name": "Region"
    }
    data = data.rename(columns={k:v for k,v in aliases.items() if k in data.columns})
    if "Sales" not in data.columns and all(c in data.columns for c in ["Quantity", "Unit_Price"]):
        data["Sales"] = pd.to_numeric(data["Quantity"], errors="coerce") * pd.to_numeric(data["Unit_Price"], errors="coerce")
    missing = [c for c in REQUIRED if c not in data.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing) +
                         ". Required columns: " + ", ".join(REQUIRED) +
                         " (Sales can be calculated from Quantity × Unit_Price).")
    data["Order_Date"] = pd.to_datetime(data["Order_Date"], errors="coerce")
    for c in ["Quantity", "Unit_Price", "Sales"]:
        if c in data.columns:
            data[c] = pd.to_numeric(data[c], errors="coerce")
    data = data.dropna(subset=["Order_Date", "Product", "Category", "Region", "Quantity", "Unit_Price", "Sales"])
    data = data[data["Quantity"] >= 0]
    data["Month"] = data["Order_Date"].dt.to_period("M").astype(str)
    return data

st.sidebar.header("Data source")
uploaded = st.sidebar.file_uploader(
    "Upload CSV, Excel, or SQLite database",
    type=["csv", "xlsx", "xls", "db", "sqlite", "sqlite3"]
)

try:
    if uploaded is not None:
        raw = load_uploaded_file(uploaded)
        data = prepare_data(raw)
        st.sidebar.success("Uploaded data loaded successfully.")
    else:
        data = prepare_data(pd.read_csv("sample_sales_data.csv"))
        st.sidebar.info("Showing the included sample dataset. Upload your own file to analyze it.")
except Exception as e:
    st.error(f"Unable to load the data: {e}")
    st.stop()

if data.empty:
    st.warning("No valid records found in the selected data.")
    st.stop()

st.sidebar.header("Filters")
min_date = data["Order_Date"].min().date()
max_date = data["Order_Date"].max().date()
date_range = st.sidebar.date_input("Order date range", value=(min_date, max_date),
                                   min_value=min_date, max_value=max_date)
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    filtered = data[(data["Order_Date"].dt.date >= date_range[0]) &
                    (data["Order_Date"].dt.date <= date_range[1])]
else:
    filtered = data.copy()

categories = sorted(filtered["Category"].dropna().unique().tolist())
regions = sorted(filtered["Region"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect("Category", categories, default=categories)
selected_regions = st.sidebar.multiselect("Region", regions, default=regions)
filtered = filtered[filtered["Category"].isin(selected_categories) &
                    filtered["Region"].isin(selected_regions)]

if filtered.empty:
    st.warning("No records match the selected filters. Please change the filters.")
    st.stop()

total_sales = filtered["Sales"].sum()
total_orders = filtered["Order_ID"].nunique() if "Order_ID" in filtered.columns else len(filtered)
total_units = filtered["Quantity"].sum()
avg_order = total_sales / total_orders if total_orders else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"₹{total_sales:,.2f}")
c2.metric("Total Orders", f"{total_orders:,}")
c3.metric("Units Sold", f"{total_units:,.0f}")
c4.metric("Average Revenue / Order", f"₹{avg_order:,.2f}")

st.divider()
left, right = st.columns(2)
with left:
    st.subheader("Monthly Revenue Trend")
    monthly = filtered.groupby("Month", as_index=False)["Sales"].sum().sort_values("Month")
    fig = px.line(monthly, x="Month", y="Sales", markers=True,
                  labels={"Sales":"Revenue (₹)", "Month":"Month"})
    fig.update_layout(xaxis_title="Month", yaxis_title="Revenue (₹)")
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Sales by Category")
    category_sales = filtered.groupby("Category", as_index=False)["Sales"].sum().sort_values("Sales", ascending=False)
    fig = px.bar(category_sales, x="Category", y="Sales", color="Category",
                 labels={"Sales":"Revenue (₹)"})
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Top 10 Products")
    top_products = (filtered.groupby("Product", as_index=False)["Sales"].sum()
                    .sort_values("Sales", ascending=False).head(10))
    fig = px.bar(top_products.sort_values("Sales"), x="Sales", y="Product",
                 orientation="h", labels={"Sales":"Revenue (₹)"})
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Regional Performance")
    region_sales = filtered.groupby("Region", as_index=False)["Sales"].sum()
    fig = px.pie(region_sales, names="Region", values="Sales", hole=0.4)
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Sales Data")
st.dataframe(filtered.drop(columns=["Month"], errors="ignore"), use_container_width=True, hide_index=True)

csv_bytes = filtered.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download filtered data as CSV", csv_bytes,
                   file_name="filtered_sales_data.csv", mime="text/csv")

st.caption("Note: The included dataset is sample data for demonstration. Replace it with your actual business data for real analysis.")


import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ---------------- PAGE CONFIGURATION ----------------
st.set_page_config(
    page_title="Coffee Shop Sales Dashboard",
    page_icon="☕",
    layout="wide"
)

# ---------------- DASHBOARD TITLE ----------------
st.title("☕ Coffee Shop Sales Dashboard")
st.write("An interactive dashboard to analyze coffee shop sales.")

# ---------------- LOAD DATA ----------------
uploaded_file = st.file_uploader(
    "Upload your Coffee Shop Sales CSV file",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
elif __import__("os").path.exists("coffee_sales.csv"):
    df = pd.read_csv("coffee_sales.csv")
else:
    st.info("Please upload your coffee sales CSV file to view the dashboard.")
    st.stop()

# ---------------- DATA CLEANING ----------------
required_columns = [
    "money", "coffee_name", "cash_type",
    "Time_of_Day", "Weekday", "Month_name"
]

missing_columns = [col for col in required_columns if col not in df.columns]

if missing_columns:
    st.error(f"Missing required columns: {missing_columns}")
    st.stop()

# Convert money to numeric
df["money"] = pd.to_numeric(df["money"], errors="coerce")

# Convert date column if available
if "Date" in df.columns:
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# Convert hour_of_day to numeric, or derive it from Time
if "hour_of_day" in df.columns:
    df["hour_of_day"] = pd.to_numeric(
        df["hour_of_day"], errors="coerce"
    )

if "Time" in df.columns:
    if "hour_of_day" not in df.columns:
        df["hour_of_day"] = pd.NA

    missing_hours = df["hour_of_day"].isna()
    parsed_time = pd.to_datetime(
        df["Time"], errors="coerce"
    )

    df.loc[missing_hours, "hour_of_day"] = (
        parsed_time[missing_hours].dt.hour
    )

# ---------------- SIDEBAR FILTERS ----------------
st.sidebar.header("🔎 Dashboard Filters")

filtered_df = df.copy()

coffee_options = sorted(
    df["coffee_name"].dropna().unique().tolist()
)

selected_coffees = st.sidebar.multiselect(
    "Select Coffee Type",
    coffee_options,
    default=coffee_options
)

filtered_df = filtered_df[
    filtered_df["coffee_name"].isin(selected_coffees)
]

payment_options = sorted(
    df["cash_type"].dropna().astype(str).unique().tolist()
)

selected_payments = st.sidebar.multiselect(
    "Select Payment Method",
    payment_options,
    default=payment_options
)

filtered_df = filtered_df[
    filtered_df["cash_type"].astype(str).isin(selected_payments)
]

time_options = sorted(
    df["Time_of_Day"].dropna().astype(str).unique().tolist()
)

selected_times = st.sidebar.multiselect(
    "Select Time of Day",
    time_options,
    default=time_options
)

filtered_df = filtered_df[
    filtered_df["Time_of_Day"].astype(str).isin(selected_times)
]

if "Date" in filtered_df.columns and filtered_df["Date"].notna().any():
    min_date = filtered_df["Date"].min().date()
    max_date = filtered_df["Date"].max().date()

    selected_dates = st.sidebar.date_input(
        "Select Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        start_date, end_date = selected_dates

        filtered_df = filtered_df[
            filtered_df["Date"].dt.date.between(
                start_date, end_date
            )
        ]

# ---------------- DASHBOARD METRICS ----------------
st.subheader("📊 Sales Overview")

# Use only rows with recorded sales amounts for revenue metrics
valid_sales = filtered_df.dropna(subset=["money"])

total_revenue = valid_sales["money"].sum()
total_transactions = len(valid_sales)
average_sale = valid_sales["money"].mean()

if not valid_sales.empty:
    highest_sale = valid_sales["money"].max()
else:
    highest_sale = 0

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"{total_revenue:,.2f}")
col2.metric("Transactions", f"{total_transactions:,}")
col3.metric("Average Sale", f"{average_sale:,.2f}" if pd.notna(average_sale) else "0")
col4.metric("Highest Sale", f"{highest_sale:,.2f}")

st.caption(
    "Revenue metrics exclude transactions with missing or invalid money values."
)

if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ---------------- COFFEE SALES ----------------
st.subheader("☕ Sales by Coffee Type")

coffee_sales = (
    valid_sales.groupby("coffee_name")["money"]
    .sum()
    .sort_values(ascending=False)
)

if not coffee_sales.empty:
    st.bar_chart(coffee_sales)

# ---------------- HOURLY SALES ----------------
st.subheader("🕒 Sales by Hour")

if "hour_of_day" in valid_sales.columns:
    hourly_sales = (
        valid_sales.dropna(subset=["hour_of_day"])
        .groupby("hour_of_day")["money"]
        .sum()
        .sort_index()
    )

    if not hourly_sales.empty:
        st.line_chart(hourly_sales)

# ---------------- TIME OF DAY SALES ----------------
st.subheader("🌅 Sales by Time of Day")

time_sales = (
    valid_sales.groupby("Time_of_Day")["money"]
    .sum()
    .sort_values(ascending=False)
)

if not time_sales.empty:
    st.bar_chart(time_sales)

# ---------------- WEEKDAY SALES ----------------
st.subheader("📅 Sales by Weekday")

if "Weekdaysort" in valid_sales.columns:
    weekday_sales = (
        valid_sales.groupby(["Weekdaysort", "Weekday"])["money"]
        .sum()
        .reset_index()
        .sort_values("Weekdaysort")
        .set_index("Weekday")
    )
else:
    weekday_sales = (
        valid_sales.groupby("Weekday")["money"]
        .sum()
        .sort_values(ascending=False)
    )

if not weekday_sales.empty:
    st.bar_chart(weekday_sales["money"] if "money" in weekday_sales.columns else weekday_sales)

# ---------------- MONTHLY SALES ----------------
st.subheader("📆 Sales by Month")

if "Monthsort" in valid_sales.columns:
    monthly_sales = (
        valid_sales.groupby(["Monthsort", "Month_name"])["money"]
        .sum()
        .reset_index()
        .sort_values("Monthsort")
        .set_index("Month_name")
    )
else:
    monthly_sales = (
        valid_sales.groupby("Month_name")["money"]
        .sum()
        .sort_values(ascending=False)
    )

if not monthly_sales.empty:
    st.bar_chart(monthly_sales["money"] if "money" in monthly_sales.columns else monthly_sales)

# ---------------- PAYMENT METHOD ----------------
st.subheader("💳 Payment Method Distribution")

payment_counts = filtered_df["cash_type"].fillna("Unknown").value_counts()

if not payment_counts.empty:
    fig, ax = plt.subplots()
    ax.pie(
        payment_counts.values,
        labels=payment_counts.index,
        autopct="%1.1f%%",
        startangle=90
    )
    ax.set_title("Transactions by Payment Method")
    st.pyplot(fig)
    plt.close(fig)

# ---------------- DAILY SALES TREND ----------------
if "Date" in valid_sales.columns:
    st.subheader("📈 Daily Revenue Trend")

    daily_sales = (
        valid_sales.dropna(subset=["Date"])
        .groupby("Date")["money"]
        .sum()
        .sort_index()
    )

    if not daily_sales.empty:
        st.line_chart(daily_sales)

# ---------------- TOP COFFEE ----------------
st.subheader("🏆 Best-Selling Coffee")

if not filtered_df["coffee_name"].dropna().empty:
    popular_coffee = (
        filtered_df["coffee_name"].value_counts()
    )

    st.write(
        f"**Most popular coffee by number of transactions:** "
        f"{popular_coffee.index[0]}"
    )

if not coffee_sales.empty:
    st.write(
        f"**Highest revenue coffee:** {coffee_sales.index[0]}"
    )

# ---------------- DATA TABLE ----------------
st.subheader("📋 Filtered Sales Data")

st.dataframe(filtered_df, use_container_width=True)

# ---------------- DOWNLOAD DATA ----------------
csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Data",
    data=csv_data,
    file_name="filtered_coffee_sales.csv",
    mime="text/csv"
)

st.success("Dashboard loaded successfully!")

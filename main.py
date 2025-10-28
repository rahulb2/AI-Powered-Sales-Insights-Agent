import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt

# ----------------------
# Streamlit Page Setup
# ----------------------
st.set_page_config(page_title="Sales Dashboard", page_icon="📊", layout="wide")
st.title("📊 Sales Dashboard")

st.write("Upload your sales data to visualize monthly trends, KPIs, and summaries.")

# ----------------------
# File Uploader
# ----------------------
uploaded_file = st.file_uploader("Upload a sales CSV file", type=["csv"])

# ----------------------
# Load Data
# ----------------------
def load_data(file):
    df = pd.read_csv(file)
    # Try to detect date columns automatically
    for col in df.columns:
        if 'date' in col.lower():
            df[col] = pd.to_datetime(df[col], errors='coerce')
    return df

# ----------------------
# Main Logic
# ----------------------
if uploaded_file:
    df = load_data(uploaded_file)
    st.success("✅ Data loaded successfully")

    # Identify date and numeric columns
    date_cols = [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c])]
    numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]

    if not date_cols:
        st.error("No date column found. Please include a column with dates.")
    else:
        date_col = date_cols[0]
        df = df.sort_values(by=date_col)

        # Sidebar filters
        st.sidebar.header("⚙️ Filters")
        min_date, max_date = df[date_col].min(), df[date_col].max()
        selected_range = st.sidebar.date_input("Select Date Range", [min_date, max_date])

        if len(selected_range) == 2:
            start_date, end_date = selected_range
            df = df[(df[date_col] >= pd.to_datetime(start_date)) & (df[date_col] <= pd.to_datetime(end_date))]

        st.subheader("📅 Data Preview")
        st.dataframe(df.head())

        # Monthly aggregation
        df['Month'] = df[date_col].dt.to_period('M').dt.to_timestamp()
        agg_col = st.sidebar.selectbox("Select metric for visualization", numeric_cols)
        monthly_sales = df.groupby('Month')[agg_col].sum().reset_index()

        # ----------------------
        # KPIs
        # ----------------------
        total_sales = monthly_sales[agg_col].sum()
        avg_sales = monthly_sales[agg_col].mean()
        best_month = monthly_sales.loc[monthly_sales[agg_col].idxmax(), 'Month']

        kpi1, kpi2, kpi3 = st.columns(3)
        kpi1.metric("💰 Total Sales", f"${total_sales:,.2f}")
        kpi2.metric("📈 Average Monthly", f"${avg_sales:,.2f}")
        kpi3.metric("🏆 Best Month", best_month.strftime('%B %Y'))

        # ----------------------
        # Plotly Chart - Monthly Trend
        # ----------------------
        fig = px.line(monthly_sales, x='Month', y=agg_col, markers=True, title=f"Monthly {agg_col} Trend")
        fig.update_layout(xaxis_title='Month', yaxis_title=agg_col)
        st.plotly_chart(fig, use_container_width=True)

        # ----------------------
        # Matplotlib Chart - Bar Chart
        # ----------------------
        st.subheader("📊 Monthly Breakdown")
        fig2, ax = plt.subplots(figsize=(10, 5))
        ax.bar(monthly_sales['Month'].dt.strftime('%b %Y'), monthly_sales[agg_col])
        ax.set_ylabel(agg_col)
        ax.set_xlabel('Month')
        ax.set_title(f"Monthly {agg_col} Breakdown")
        plt.xticks(rotation=45)
        st.pyplot(fig2)

else:
    st.info("👆 Please upload a CSV file with at least one date column and numeric column.")

st.markdown("---")
st.caption("⚡ Built with Streamlit, Pandas, Plotly, and Matplotlib.")

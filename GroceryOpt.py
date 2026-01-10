# ==============================================================================
# 🛒 SMART INVENTORY TRACKING PANEL - SETUP AND RUN GUIDE
# ==============================================================================
# 
# 1. INSTALL REQUIRED LIBRARIES:
#    Run the following command in your Terminal or CMD:
#    pip install pandas streamlit kagglehub
#
# 2. RUN THE APPLICATION:
#    Navigate to the folder containing this file in your terminal and run:
#    streamlit run your_filename.py
#
# 3. NOTE: The app will download the dataset from Kaggle on the first run. 
#    This might take a moment depending on your connection.
# ==============================================================================


import os
import glob
import pandas as pd
import kagglehub
import streamlit as st

#1. DATA LOADING AND PREPROCESSING  
@st.cache_data
def load_and_prepare(): 
    # Download data
    path = kagglehub.dataset_download("pratyushpuri/grocery-store-sales-dataset-in-2025-1900-record")
    csv_files = glob.glob(os.path.join(path, "**", "*.csv"), recursive=True)
    if not csv_files:
        return FileNotFoundError("No CSV file found.")

    df = pd.read_csv(csv_files[0], parse_dates=['transaction_date'])

    mapping = {
        'transaction_date': 'date',
        'product_name': 'Product',
        'quantity': 'Quantity_Sold',
        'store_name': 'Store',
        'unit_price': 'Price',
        'final_amount': 'Revenue',
        'aisle': 'Category'
    }
    df = df.rename(columns=mapping)
    
    df['date'] = pd.to_datetime(df['date'])
    df['Product'] = df['Product'].str.strip().str.lower()
    df['Store'] = df['Store'].str.strip()
    df['Category'] = df['Category'].fillna('Uncategorized')
    
    df = df[df['Quantity_Sold'] > 0].copy()
    
    # Filling missing prices
    df['Price'] = df['Price'].fillna(df['Revenue'] / df['Quantity_Sold']).fillna(0)
    
    # df for daily demand to forecast
    df_sales = (df.groupby(['Store', 'Product', 'date', 'Category'], as_index=False)
                .agg(Quantity_Sold=('Quantity_Sold', 'sum'),
                     Revenue=('Revenue', 'sum'),
                     Average_Price=('Price', 'mean'))
                .sort_values(['Store', 'Product', 'date']))

    return df_sales

# 2. STATISTICAL ANALYSIS 
def analyze_skus(df_sales):
    # Calculating average sales and sales variability for each product.
    sku_stats = df_sales.groupby(['Product', 'Category']).agg(
        avg_daily_sales=('Quantity_Sold', 'mean'),
        std_daily_sales=('Quantity_Sold', 'std'),
        total_revenue=('Revenue', 'sum')).reset_index()
    
    # Coefficient of Variation (CV)
    sku_stats['cv'] = (sku_stats['std_daily_sales'] / sku_stats['avg_daily_sales']).fillna(0)
    sku_stats['Suggested_Order'] = (sku_stats['avg_daily_sales'] + (1.65 * sku_stats['std_daily_sales'].fillna(0))).round()
   
    return sku_stats

# 3. STREAMLIT INTERFACE
st.set_page_config(page_title="Smart Inventory Tracking", layout="wide")

df_sales = load_and_prepare()

if isinstance(df_sales, FileNotFoundError):
    st.error("Error loading data: No CSV file found in the dataset.")
    st.stop()

# Perform overall analysis
stats = analyze_skus(df_sales)
    
st.title("🛒 Smart Inventory Tracking for Grocery Stores")  

# Sales Metrics (Showing overall data)
col1, col2, col3 = st.columns(3)
col1.metric("Total Products", f"{stats['Product'].nunique()} Products")
avg_cv = stats['cv'].mean()
col2.metric("Average Demand Deviation", f"%{avg_cv * 100:.2f}")
col3.metric("Total Volume", f"{df_sales['Quantity_Sold'].sum():,.0f} Units")

# 4. SALES GRAPH
st.subheader("Product-Based Demand Forecasting")

# Product selection from the entire list
product_options = sorted(stats['Product'].unique())
selected_product = st.selectbox("Select the Product to be Analyzed: ", options=product_options)

# Plotting the graph from the main daily sales data
prod_data = df_sales[df_sales['Product'] == selected_product]
st.line_chart(prod_data.set_index('date')['Quantity_Sold'])

# 5. ORDER LIST 
st.subheader("📦 Orders to be Placed Today")
st.write("Based on historical sales data, here are the recommended order quantities for all products:")

# Create display table from main stats
display_stats = stats[['Product', 'Category', 'avg_daily_sales', 'cv', 'Suggested_Order']].copy()
display_stats.columns = ['Product', 'Category', 'Avg Daily Sales', 'Demand Deviation (CV)', 'Suggested Order Amount']

# Sorting by CV (Risk) and displaying
st.dataframe(
    display_stats.sort_values(by='Demand Deviation (CV)', ascending=False).head(20),
    use_container_width=True
)

# :) Thanks for checking I'm new and trying to learn new things that can work irl. 
st.markdown("---")
st.markdown("Developed with ❤️ by me and ChatGPT | Dataset from Kaggle")
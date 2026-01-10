# 🛒 Smart Inventory Tracking Panel

## Business Problem
A data-driven inventory management and demand forecasting dashboard built with **Python**, **Streamlit**, and **Pandas**. This application automates the process of determining when and how much to reorder for grocery store products using statistical safety stock logic.

## 🌟 Features

* **Automated Data Loading**: Automatically downloads the latest 2025 grocery sales dataset using `kagglehub`.
* **Demand Forecasting**: Visualizes daily sales trends for over 150+ SKUs.
* **Statistical Reordering**: Calculates the **Suggested Order Quantity** using:
    * **Daily Average Sales**: To cover expected demand.
    * **Coefficient of Variation (CV)**: To measure demand volatility and risk.
    * **Safety Stock (Z=1.65)**: To ensure a 95% service level and prevent stockouts.
* **Real-time Metrics**: Tracks total volume sold and average market volatility.

## 🚀 Setup & Installation

### 1. Prerequisites
Ensure you have Python 3.9+ installed on your machine.

### 2. Install Required Libraries
Run the following command in your terminal to install the necessary dependencies:
```bash
pip install pandas streamlit kagglehub

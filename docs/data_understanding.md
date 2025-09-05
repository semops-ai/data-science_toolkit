# **Data Preparation and Understanding:**
    * **Format:** Your financial and eCommerce data likely exists in databases, data warehouses, or files (CSV, Parquet, etc.). You'll need to load this into a format suitable for analysis and modeling, typically tabular structures (like Pandas DataFrames in Python).
    * **Cleaning:** Handle missing values, outliers, and inconsistencies. Ensure data types are correct (dates are dates, numbers are numbers, categories are categories).
    * **Feature Engineering:** Create relevant features. For time series data, this might include extracting day of week, month, year, calculating rolling averages, or identifying trends and seasonality. For eCommerce, it could involve calculating customer lifetime value, recency, frequency, monetary value (RFM), or product categories.
    * **Analyze and Model Structure/Relationships:** This is where you move from raw data to understanding patterns. You'll use data analysis libraries (like Pandas, NumPy, SciPy in Python) and potentially statistical modeling or simpler ML techniques (like correlation analysis, clustering, regression) to:
        * Identify distributions of key metrics (e.g., distribution of transaction values, time between purchases).
        * Find correlations between different columns (e.g., does marketing channel correlate with average order value?).
        * Understand relationships between different tables if your data is relational (e.g., one customer ID linked to many transactions).
        * Analyze time-series components (trend, seasonality, cycles) in your aggregate data (total revenue, total orders per day/week/month). This informs how you'll model the temporal aspect.


# Reference Architecture

Be able to research an industry or domain and quickly create ER understanding and data model 

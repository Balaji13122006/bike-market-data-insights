"""
Bike Sales India - Data Analytics Project
==========================================
Beginner-friendly end-to-end analysis of the bike_sales_india.csv dataset.

Run this file from the project folder in VS Code:
    python analysis.py

Libraries used: Pandas, NumPy, Matplotlib, Seaborn, Scikit-learn
"""

# ---------------------------------------------------------------
# Import the required libraries
# ---------------------------------------------------------------
import os
import sys
from datetime import datetime

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")            # saves charts without needing a display window
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler

# Make sure special characters print correctly on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

sns.set_style("whitegrid")
plt.rcParams["figure.dpi"] = 110

# Project folder paths (works no matter where the terminal is opened)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "bike_sales_india.csv")
OUTPUT_PATH = os.path.join(BASE_DIR, "cleaned_bike_sales_india.csv")

CURRENT_YEAR = datetime.now().year


def section(title):
    """Simple helper to print a clear section heading."""
    print("\n" + "=" * 85)
    print(title)
    print("=" * 85)


# ===============================================================
# 1. DATA LOADING
# ===============================================================
section("1. DATA LOADING")

# utf-8-sig removes the hidden BOM character at the start of the file
df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")

# Keep a copy of the raw data so we can show "before cleaning"
df_raw = df.copy()

print("First 10 rows:")
print(df.head(10))

print("\nLast 5 rows:")
print(df.tail(5))

print("\nDataset shape (rows, columns):", df.shape)

print("\nColumn names:")
print(list(df.columns))

print("\nData types:")
print(df.dtypes)

print("\nStatistical summary (numerical columns):")
print(df.describe().T)


# ===============================================================
# 2. DATA CLEANING
# ===============================================================
section("2. DATA CLEANING")

print("BEFORE CLEANING")
print("Shape:", df_raw.shape)
print("First 5 rows:")
print(df_raw.head())

# ---- 2.1 Identify missing values ---------------------------------
print("\nMissing values per column:")
print(df.isnull().sum())
print("Total missing values:", int(df.isnull().sum().sum()))

# List the numerical and categorical columns from the original file
numeric_columns = [
    "Avg Daily Distance (km)",
    "Price (INR)",
    "Year of Manufacture",
    "Engine Capacity (cc)",
    "Mileage (km/l)",
    "Registration Year",
    "Resale Price (INR)",
]
categorical_columns = [
    "State",
    "Brand",
    "Model",
    "Fuel Type",
    "Owner Type",
    "Insurance Status",
    "Seller Type",
    "City Tier",
]

# ---- 2.2 Remove unnecessary white spaces -------------------------
# Strip leading/trailing spaces and collapse double spaces in text columns
for col in categorical_columns:
    df[col] = df[col].astype(str).str.strip()
    df[col] = df[col].str.replace(r"\s+", " ", regex=True)

print("\nWhite spaces removed from all text columns.")

# ---- 2.3 Check and correct data types ----------------------------
# Convert every numerical column to a proper number
for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# ---- 2.4 Handle missing values if present ------------------------
# Numerical columns -> fill with median, categorical -> fill with mode
for col in numeric_columns:
    if df[col].isnull().any():
        df[col] = df[col].fillna(df[col].median())

for col in categorical_columns:
    if df[col].isnull().any():
        df[col] = df[col].fillna(df[col].mode()[0])

# These columns should be whole numbers
int_columns = ["Price (INR)", "Year of Manufacture",
               "Engine Capacity (cc)", "Registration Year"]
df[int_columns] = df[int_columns].astype("int64")

print("\nData types after correction:")
print(df.dtypes)
print("Missing values after handling:", int(df.isnull().sum().sum()))

# ---- 2.5 Identify and remove duplicate records -------------------
duplicate_count = int(df.duplicated().sum())
print("\nDuplicate records found:", duplicate_count)
df = df.drop_duplicates().reset_index(drop=True)
print("Shape after removing duplicates:", df.shape)

# ---- 2.6 Identify invalid values ---------------------------------
print("\nInvalid value checks:")
print("Price <= 0            :", int((df["Price (INR)"] <= 0).sum()))
print("Resale price <= 0     :", int((df["Resale Price (INR)"] <= 0).sum()))
print("Mileage <= 0          :", int((df["Mileage (km/l)"] <= 0).sum()))
print("Engine capacity <= 0  :", int((df["Engine Capacity (cc)"] <= 0).sum()))
print("Year outside 1990-now :", int(((df["Year of Manufacture"] < 1990) |
                                     (df["Year of Manufacture"] > CURRENT_YEAR)).sum()))
print("Registration year invalid:",
      int(((df["Registration Year"] < 1990) |
           (df["Registration Year"] > CURRENT_YEAR)).sum()))
print("Registration before manufacture:",
      int((df["Registration Year"] < df["Year of Manufacture"]).sum()))
print("Resale price greater than price:",
      int((df["Resale Price (INR)"] > df["Price (INR)"]).sum()))

# Remove rows that are clearly invalid (normally none in this dataset)
invalid_mask = (
    (df["Price (INR)"] <= 0) |
    (df["Resale Price (INR)"] <= 0) |
    (df["Mileage (km/l)"] <= 0) |
    (df["Engine Capacity (cc)"] <= 0) |
    (df["Year of Manufacture"] < 1990) |
    (df["Year of Manufacture"] > CURRENT_YEAR) |
    (df["Registration Year"] < 1990) |
    (df["Registration Year"] > CURRENT_YEAR) |
    (df["Registration Year"] < df["Year of Manufacture"])
)
print("Invalid rows to remove:", int(invalid_mask.sum()))
df = df[~invalid_mask].reset_index(drop=True)
print("Shape after removing invalid rows:", df.shape)

# ---- 2.7 Identify outliers using the IQR method ------------------
print("\nOutlier report (IQR method) - outliers are reported but NOT removed")
print("because they still represent valid bike values:")
for col in numeric_columns:
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    lower_limit = q1 - 1.5 * iqr
    upper_limit = q3 + 1.5 * iqr
    outlier_count = int(((df[col] < lower_limit) |
                         (df[col] > upper_limit)).sum())
    print(f"{col:28s} -> {outlier_count} outliers")

print("\nAFTER CLEANING")
print("Shape:", df.shape)
print("Missing values:", int(df.isnull().sum().sum()))
print("Duplicate records:", int(df.duplicated().sum()))
print("First 5 rows:")
print(df.head())


# ===============================================================
# 3. DATA STANDARDIZATION AND TRANSFORMATION
# ===============================================================
section("3. DATA STANDARDIZATION AND TRANSFORMATION")

# ---- 3.1 Standardize column names (snake_case) -------------------
column_mapping = {
    "State": "state",
    "Avg Daily Distance (km)": "avg_daily_distance_km",
    "Brand": "brand",
    "Model": "model",
    "Price (INR)": "price_inr",
    "Year of Manufacture": "year_of_manufacture",
    "Engine Capacity (cc)": "engine_capacity_cc",
    "Fuel Type": "fuel_type",
    "Mileage (km/l)": "mileage_kmpl",
    "Owner Type": "owner_type",
    "Registration Year": "registration_year",
    "Insurance Status": "insurance_status",
    "Seller Type": "seller_type",
    "Resale Price (INR)": "resale_price_inr",
    "City Tier": "city_tier",
}
df = df.rename(columns=column_mapping)
print("Standardized column names:")
print(list(df.columns))

# ---- 3.2 Standardize categorical values -------------------------
# Brand: make spacing consistent, then fix short capitalised names
df["brand"] = df["brand"].str.title()
df["brand"] = df["brand"].replace({
    "Ktm": "KTM",
    "Tvs": "TVS",
    "Bmw": "BMW",
    "Royalenfield": "Royal Enfield",
    "Royal Enfield": "Royal Enfield",
})

# Fuel Type: title case (Petrol, Electric, Hybrid)
df["fuel_type"] = df["fuel_type"].str.title()

# State: title case (Tamil Nadu, West Bengal, ...)
df["state"] = df["state"].str.title()

print("\nUnique brands :", sorted(df["brand"].unique()))
print("Unique fuels  :", sorted(df["fuel_type"].unique()))
print("Unique states :", sorted(df["state"].unique()))

# ---- 3.3 Numerical standardization using StandardScaler ---------
# New columns are added; original values are NOT overwritten
scale_columns = [
    "price_inr",
    "mileage_kmpl",
    "engine_capacity_cc",
    "avg_daily_distance_km",
    "resale_price_inr",
]

scaler = StandardScaler()
scaled_values = scaler.fit_transform(df[scale_columns])

for i, col in enumerate(scale_columns):
    df[col + "_scaled"] = scaled_values[:, i]

print("\nScaled columns added (original columns kept):")
print([col + "_scaled" for col in scale_columns])
print(df[scale_columns + [col + "_scaled" for col in scale_columns]].head())

# ---- 3.4 Create Bike_Age from Year of Manufacture ---------------
df["bike_age"] = CURRENT_YEAR - df["year_of_manufacture"]
print("\nBike Age created (current year =", CURRENT_YEAR, ")")
print(df[["year_of_manufacture", "bike_age"]].head())

# ---- 3.5 Create Depreciation and Depreciation Percentage --------
df["depreciation"] = df["price_inr"] - df["resale_price_inr"]
df["depreciation_percentage"] = (df["depreciation"] / df["price_inr"]) * 100
df["depreciation_percentage"] = df["depreciation_percentage"].round(2)

print("\nDepreciation and Depreciation Percentage created:")
print(df[["price_inr", "resale_price_inr",
          "depreciation", "depreciation_percentage"]].head())


# ===============================================================
# 4. DATA SELECTION
# ===============================================================
section("4. DATA SELECTION")

# Important business columns
important_columns = ["brand", "model", "state",
                     "price_inr", "mileage_kmpl", "resale_price_inr"]
print("Important columns selected:")
print(df[important_columns].head(10))

# Numerical and categorical columns selected separately
numeric_df = df.select_dtypes(include=["int64", "float64"])
categorical_df = df.select_dtypes(include=["object"])

print("\nNumerical columns:", list(numeric_df.columns))
print("Categorical columns:", list(categorical_df.columns))

print("\nNumerical data (first 5 rows):")
print(numeric_df.head())

print("\nCategorical data (first 5 rows):")
print(categorical_df.head())


# ===============================================================
# 5. DATA FILTERING
# ===============================================================
section("5. DATA FILTERING")

# Bikes priced above Rs. 1,00,000
price_filter = df[df["price_inr"] > 100000]
print("Bikes priced above Rs. 1,00,000:", len(price_filter))
print(price_filter[["brand", "model", "price_inr"]].head())

# Bikes with mileage above 50 km/l
mileage_filter = df[df["mileage_kmpl"] > 50]
print("\nBikes with mileage above 50 km/l:", len(mileage_filter))
print(mileage_filter[["brand", "model", "mileage_kmpl"]].head())

# Bikes from Tamil Nadu
tamil_nadu_filter = df[df["state"] == "Tamil Nadu"]
print("\nBikes from Tamil Nadu:", len(tamil_nadu_filter))
print(tamil_nadu_filter[["state", "brand", "model", "price_inr"]].head())

# Bikes filtered by Fuel Type (one example for each type)
print("\nBikes filtered by Fuel Type:")
for fuel in sorted(df["fuel_type"].unique()):
    fuel_filter = df[df["fuel_type"] == fuel]
    print(f"  {fuel}: {len(fuel_filter)} bikes")

# Example: only Petrol bikes
petrol_bikes = df[df["fuel_type"] == "Petrol"]
print("\nExample - Petrol bikes only:")
print(petrol_bikes[["brand", "model", "fuel_type", "price_inr"]].head())


# ===============================================================
# 6. DATA SORTING
# ===============================================================
section("6. DATA SORTING")

# Price ascending (cheapest first)
price_sorted = df.sort_values(by="price_inr", ascending=True)
print("Bikes sorted by price (ascending):")
print(price_sorted[["brand", "model", "price_inr"]].head(10))

# Mileage descending (highest mileage first)
mileage_sorted = df.sort_values(by="mileage_kmpl", ascending=False)
print("\nBikes sorted by mileage (descending):")
print(mileage_sorted[["brand", "model", "mileage_kmpl"]].head(10))

# Resale price highest to lowest
resale_sorted = df.sort_values(by="resale_price_inr", ascending=False)
print("\nBikes sorted by resale price (highest to lowest):")
print(resale_sorted[["brand", "model", "resale_price_inr"]].head(10))


# ===============================================================
# 7. GROUPBY AND AGGREGATION
# ===============================================================
section("7. GROUPBY AND AGGREGATION")

# Average price by brand
avg_price_by_brand = df.groupby("brand")["price_inr"].mean().sort_values(ascending=False)
print("Average price by brand:")
print(avg_price_by_brand.round(2))

# Average mileage by fuel type
avg_mileage_by_fuel = df.groupby("fuel_type")["mileage_kmpl"].mean().sort_values(ascending=False)
print("\nAverage mileage by fuel type:")
print(avg_mileage_by_fuel.round(2))

# Number of bike records by state
records_by_state = df.groupby("state")["brand"].count().sort_values(ascending=False)
print("\nNumber of bike records by state:")
print(records_by_state)

# Average resale price by brand
avg_resale_by_brand = df.groupby("brand")["resale_price_inr"].mean().sort_values(ascending=False)
print("\nAverage resale price by brand:")
print(avg_resale_by_brand.round(2))

# Minimum, maximum and average overall bike price
print("\nOverall bike price summary:")
print("Minimum price : Rs.", f"{df['price_inr'].min():,.2f}")
print("Maximum price : Rs.", f"{df['price_inr'].max():,.2f}")
print("Average price : Rs.", f"{df['price_inr'].mean():,.2f}")


# ===============================================================
# 8. DATA VISUALIZATION
# ===============================================================
section("8. DATA VISUALIZATION")
print("All charts are saved as PNG files in the project folder.")

# ---- 8.1 Line Chart: Year of Manufacture vs Average Bike Price ---
avg_price_by_year = df.groupby("year_of_manufacture")["price_inr"].mean().sort_index()

plt.figure(figsize=(10, 6))
plt.plot(avg_price_by_year.index, avg_price_by_year.values,
         marker="o", color="royalblue", linewidth=2, label="Average Price")
plt.title("Year of Manufacture vs Average Bike Price")
plt.xlabel("Year of Manufacture")
plt.ylabel("Average Price (INR)")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "chart_01_line_price_by_year.png"))
plt.close()
print("\n[1] Line chart saved: chart_01_line_price_by_year.png")
print("Insight: Shows how the average bike price changes with the manufacturing year.")

# ---- 8.2 Bar Chart: Brand vs Average Bike Price ------------------
plt.figure(figsize=(11, 6))
sns.barplot(x=avg_price_by_brand.index, y=avg_price_by_brand.values,
            hue=avg_price_by_brand.index, palette="viridis", legend=False)
plt.title("Average Bike Price by Brand")
plt.xlabel("Brand")
plt.ylabel("Average Price (INR)")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "chart_02_bar_price_by_brand.png"))
plt.close()
print("\n[2] Bar chart saved: chart_02_bar_price_by_brand.png")
print("Insight: Compares which brands are priced higher on average.")

# ---- 8.3 Histogram: Distribution of Bike Prices ------------------
plt.figure(figsize=(10, 6))
sns.histplot(df["price_inr"], bins=30, kde=True, color="skyblue")
plt.title("Distribution of Bike Prices")
plt.xlabel("Price (INR)")
plt.ylabel("Number of Bikes")
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "chart_03_histogram_price.png"))
plt.close()
print("\n[3] Histogram saved: chart_03_histogram_price.png")
print("Insight: Shows the spread and most common price range of bikes.")

# ---- 8.4 Pie Chart: Percentage distribution of Fuel Types --------
fuel_counts = df["fuel_type"].value_counts()

plt.figure(figsize=(8, 8))
colors = ["#66b3ff", "#99ff99", "#ffcc99"]
plt.pie(fuel_counts.values, labels=fuel_counts.index, autopct="%1.1f%%",
        colors=colors, startangle=90, wedgeprops={"edgecolor": "white"})
plt.title("Percentage Distribution of Fuel Types")
plt.legend(fuel_counts.index, loc="best")
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "chart_04_pie_fuel_type.png"))
plt.close()
print("\n[4] Pie chart saved: chart_04_pie_fuel_type.png")
print("Insight: Shows the share of each fuel type in the dataset.")

# ---- 8.5 Scatter Plot: Engine Capacity vs Mileage ----------------
plt.figure(figsize=(10, 6))
sns.scatterplot(data=df, x="engine_capacity_cc", y="mileage_kmpl",
                hue="fuel_type", alpha=0.6)
plt.title("Engine Capacity vs Mileage")
plt.xlabel("Engine Capacity (cc)")
plt.ylabel("Mileage (km/l)")
plt.legend(title="Fuel Type")
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "chart_05_scatter_engine_mileage.png"))
plt.close()
print("\n[5] Scatter plot saved: chart_05_scatter_engine_mileage.png")
print("Insight: Helps see the relationship between engine size and mileage.")

# ---- 8.6 Heatmap: Correlation between numerical columns ----------
correlation_columns = [
    "price_inr", "year_of_manufacture", "engine_capacity_cc",
    "mileage_kmpl", "avg_daily_distance_km", "registration_year",
    "resale_price_inr", "bike_age", "depreciation",
    "depreciation_percentage",
]
correlation_matrix = df[correlation_columns].corr()

plt.figure(figsize=(12, 9))
sns.heatmap(correlation_matrix, annot=True, fmt=".2f",
            cmap="coolwarm", linewidths=0.5)
plt.title("Correlation Heatmap of Numerical Columns")
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "chart_06_heatmap_correlation.png"))
plt.close()
print("\n[6] Heatmap saved: chart_06_heatmap_correlation.png")
print("Insight: Dark red/blue cells show strong positive/negative relationships.")

# ---- 8.7 Box Plot: Bike Price distribution by Brand --------------
plt.figure(figsize=(11, 6))
sns.boxplot(data=df, x="brand", y="price_inr",
            hue="brand", palette="Set2", legend=False)
plt.title("Bike Price Distribution by Brand")
plt.xlabel("Brand")
plt.ylabel("Price (INR)")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(os.path.join(BASE_DIR, "chart_07_box_price_by_brand.png"))
plt.close()
print("\n[7] Box plot saved: chart_07_box_price_by_brand.png")
print("Insight: Shows median price and price spread for each brand.")


# ===============================================================
# 9. SAVE THE CLEANED DATASET
# ===============================================================
section("9. SAVE THE CLEANED DATASET")

df.to_csv(OUTPUT_PATH, index=False)
print("Cleaned and transformed dataset saved to:")
print(OUTPUT_PATH)
print("Final shape:", df.shape)
print("Final columns:")
print(list(df.columns))


# ===============================================================
# 10. FINAL SUMMARY AND KEY INSIGHTS
# ===============================================================
section("10. FINAL SUMMARY AND KEY INSIGHTS")

print("Most expensive brand on average :", avg_price_by_brand.index[0],
      f"(Rs. {avg_price_by_brand.iloc[0]:,.2f})")
print("Most affordable brand on average:", avg_price_by_brand.index[-1],
      f"(Rs. {avg_price_by_brand.iloc[-1]:,.2f})")
print("Fuel type with best mileage    :", avg_mileage_by_fuel.index[0],
      f"({avg_mileage_by_fuel.iloc[0]:.2f} km/l)")
print("State with most bike records   :", records_by_state.index[0],
      f"({records_by_state.iloc[0]} records)")
print("Average depreciation percentage:", f"{df['depreciation_percentage'].mean():.2f}%")
print("Average bike age               :", f"{df['bike_age'].mean():.2f} years")
print("\nAnalysis completed successfully!")

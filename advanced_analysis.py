"""
Bike Sales India - Advanced Data Analytics and Business Report
===============================================================
This script continues from the completed analysis.py stage.

It reads:
    - bike_sales_india.csv (original, read-only validation)
    - cleaned_bike_sales_india.csv (cleaned and transformed data)

It creates:
    - advanced_analysis.py (this file)
    - kpi_summary.csv
    - business_insights.txt
    - chart_08_segment_analysis.png
    - chart_09_state_analysis.png
    - chart_10_brand_retention.png
    - chart_11_price_resale_age_depreciation.png
    - bike_sales_analysis_report.pdf
    - bike_sales_analysis_report.docx

The original dataset is never modified.
"""

import os
import sys
import warnings
from datetime import datetime
from xml.sax.saxutils import escape

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import seaborn as sns
from PIL import Image as PILImage

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas as reportlab_canvas
from reportlab.platypus import (
    Image as ReportImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)
from reportlab.platypus.tableofcontents import TableOfContents

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

warnings.filterwarnings("ignore")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 220)

sns.set_style("whitegrid")
plt.rcParams["figure.dpi"] = 120

# ---------------------------------------------------------------------------
# File paths and visual identity
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORIGINAL_FILE = os.path.join(BASE_DIR, "bike_sales_india.csv")
CLEANED_FILE = os.path.join(BASE_DIR, "cleaned_bike_sales_india.csv")

KPI_FILE = os.path.join(BASE_DIR, "kpi_summary.csv")
INSIGHTS_FILE = os.path.join(BASE_DIR, "business_insights.txt")
PDI_FILE = os.path.join(BASE_DIR, "bike_sales_analysis_report.pdf")
DOCX_FILE = os.path.join(BASE_DIR, "bike_sales_analysis_report.docx")

CHART_01 = os.path.join(BASE_DIR, "chart_01_line_price_by_year.png")
CHART_02 = os.path.join(BASE_DIR, "chart_02_bar_price_by_brand.png")
CHART_03 = os.path.join(BASE_DIR, "chart_03_histogram_price.png")
CHART_04 = os.path.join(BASE_DIR, "chart_04_pie_fuel_type.png")
CHART_05 = os.path.join(BASE_DIR, "chart_05_scatter_engine_mileage.png")
CHART_06 = os.path.join(BASE_DIR, "chart_06_heatmap_correlation.png")
CHART_07 = os.path.join(BASE_DIR, "chart_07_box_price_by_brand.png")
CHART_08 = os.path.join(BASE_DIR, "chart_08_segment_analysis.png")
CHART_09 = os.path.join(BASE_DIR, "chart_09_state_analysis.png")
CHART_10 = os.path.join(BASE_DIR, "chart_10_brand_retention.png")
CHART_11 = os.path.join(BASE_DIR, "chart_11_price_resale_age_depreciation.png")

NAVY = colors.HexColor("#1F3864")
NAVY_HEX = "#1F3864"
ACCENT = colors.HexColor("#2E86AB")
ACCENT_HEX = "#2E86AB"
GOLD = colors.HexColor("#C9A227")
GOLD_HEX = "#C9A227"
LIGHT_GREY = colors.HexColor("#F2F5F9")
MID_GREY = colors.HexColor("#D9D9D9")
TEXT_GREY = colors.HexColor("#555555")

REPORT_TITLE = "Bike Sales India \u2013 Comprehensive Data Analytics and Business Insights Report"
REPORT_DATE = datetime.now().strftime("%d %B %Y")
CURRENT_YEAR = datetime.now().year


# ---------------------------------------------------------------------------
# Small formatting helpers
# ---------------------------------------------------------------------------
def section(title):
    """Print a clear console section heading."""
    print("\n" + "=" * 92)
    print(title)
    print("=" * 92)


def money(value):
    """Format a number as Indian rupees with no decimals."""
    return f"Rs. {value:,.0f}"


def money2(value):
    """Format a number as Indian rupees with two decimals."""
    return f"Rs. {value:,.2f}"


def number(value):
    """Format a number with thousands separators."""
    return f"{value:,.0f}"


def pct(value):
    """Format a percentage value."""
    return f"{value:.2f}%"


# ===========================================================================
# 1. LOAD AND VALIDATE DATA
# ===========================================================================
section("1. LOAD AND VALIDATE DATA")

if not os.path.exists(CLEANED_FILE):
    raise FileNotFoundError("cleaned_bike_sales_india.csv not found. Run analysis.py first.")

if not os.path.exists(ORIGINAL_FILE):
    raise FileNotFoundError("bike_sales_india.csv not found in the project folder.")

df = pd.read_csv(CLEANED_FILE)
raw_df = pd.read_csv(ORIGINAL_FILE, encoding="utf-8-sig")

print("Original dataset shape :", raw_df.shape)
print("Cleaned dataset shape  :", df.shape)
print("Columns in cleaned file:")
print(list(df.columns))

assert len(df) == len(raw_df), "Row count changed between original and cleaned files."
assert df.isnull().sum().sum() == 0, "Cleaned dataset still contains missing values."

cleaned_column_count = df.shape[1]

# Numerical and categorical variables in the cleaned dataset
numeric_cols_all = df.select_dtypes(include=[np.number]).columns.tolist()
categorical_cols_all = df.select_dtypes(include=["object"]).columns.tolist()

print("\nNumerical columns :", len(numeric_cols_all))
print("Categorical columns:", len(categorical_cols_all))
print("Missing values:", int(df.isnull().sum().sum()))
print("Duplicate records:", int(df.duplicated().sum()))


# ===========================================================================
# 2. DESCRIPTIVE STATISTICS
# ===========================================================================
section("2. DESCRIPTIVE STATISTICAL ANALYSIS")

stats_variables = {
    "price_inr": "Price (INR)",
    "resale_price_inr": "Resale Price (INR)",
    "mileage_kmpl": "Mileage (km/l)",
    "engine_capacity_cc": "Engine Capacity (cc)",
    "avg_daily_distance_km": "Avg Daily Distance (km)",
    "bike_age": "Bike Age (years)",
    "depreciation": "Depreciation (INR)",
    "depreciation_percentage": "Depreciation (%)",
}

stats_rows = []
for col, label in stats_variables.items():
    series = df[col]
    stats_rows.append({
        "Variable": label,
        "Mean": series.mean(),
        "Median": series.median(),
        "Mode": series.mode().iloc[0],
        "Minimum": series.min(),
        "Maximum": series.max(),
        "Std Dev": series.std(),
        "Variance": series.var(),
        "Q1": series.quantile(0.25),
        "Q3": series.quantile(0.75),
        "IQR": series.quantile(0.75) - series.quantile(0.25),
        "Skewness": series.skew(),
    })

stats_df = pd.DataFrame(stats_rows)
print(stats_df.round(2).to_string(index=False))


# ===========================================================================
# 3. KEY PERFORMANCE INDICATORS
# ===========================================================================
section("3. KEY PERFORMANCE INDICATORS")

total_records = len(df)
avg_price = df["price_inr"].mean()
median_price = df["price_inr"].median()
avg_resale = df["resale_price_inr"].mean()
median_resale = df["resale_price_inr"].median()
avg_mileage = df["mileage_kmpl"].mean()
avg_age = df["bike_age"].mean()
avg_dep_pct = df["depreciation_percentage"].mean()
avg_dep_amount = df["depreciation"].mean()

brand_stats = df.groupby("brand").agg(
    records=("brand", "size"),
    avg_price=("price_inr", "mean"),
    avg_mileage=("mileage_kmpl", "mean"),
    avg_resale=("resale_price_inr", "mean"),
    avg_depreciation_pct=("depreciation_percentage", "mean"),
).sort_values("avg_price", ascending=False)

brand_stats["retention_pct"] = (
    df.groupby("brand")["resale_price_inr"].sum()
    / df.groupby("brand")["price_inr"].sum()
    * 100
)
brand_stats = brand_stats.round(2)

highest_price_brand = brand_stats["avg_price"].idxmax()
lowest_price_brand = brand_stats["avg_price"].idxmin()
highest_retention_brand = brand_stats["retention_pct"].idxmax()
lowest_retention_brand = brand_stats["retention_pct"].idxmin()
lowest_dep_brand = brand_stats["avg_depreciation_pct"].idxmin()
highest_dep_brand = brand_stats["avg_depreciation_pct"].idxmax()
highest_mileage_brand = brand_stats["avg_mileage"].idxmax()
lowest_mileage_brand = brand_stats["avg_mileage"].idxmin()

brand_counts = df["brand"].value_counts()
brand_median = df.groupby("brand")["price_inr"].median()
fuel_counts = df["fuel_type"].value_counts()
most_common_brand = brand_counts.idxmax()
most_common_brand_count = int(brand_counts.max())
most_common_fuel = fuel_counts.idxmax()
most_common_fuel_count = int(fuel_counts.max())

state_stats = df.groupby("state").agg(
    records=("state", "size"),
    avg_price=("price_inr", "mean"),
    avg_resale=("resale_price_inr", "mean"),
    avg_mileage=("mileage_kmpl", "mean"),
    avg_depreciation_pct=("depreciation_percentage", "mean"),
).sort_values("records", ascending=False)
state_stats = state_stats.round(2)

top_state = state_stats["records"].idxmax()
highest_price_state = state_stats["avg_price"].idxmax()
lowest_price_state = state_stats["avg_price"].idxmin()
highest_resale_state = state_stats["avg_resale"].idxmax()
lowest_resale_state = state_stats["avg_resale"].idxmin()
highest_dep_state = state_stats["avg_depreciation_pct"].idxmax()
lowest_dep_state = state_stats["avg_depreciation_pct"].idxmin()

retention_overall = df["resale_price_inr"].sum() / df["price_inr"].sum() * 100
price_skew = df["price_inr"].skew()
resale_skew = df["resale_price_inr"].skew()
mileage_skew = df["mileage_kmpl"].skew()

kpi_items = [
    ("Total bike records", f"{total_records:,}", "Rows in the cleaned dataset"),
    ("Average bike price", money2(avg_price), "Mean of Price (INR)"),
    ("Average resale price", money2(avg_resale), "Mean of Resale Price (INR)"),
    ("Average mileage", f"{avg_mileage:.2f} km/l", "Mean recorded mileage"),
    ("Average bike age", f"{avg_age:.2f} years", f"Reference year = {CURRENT_YEAR}"),
    ("Average depreciation", pct(avg_dep_pct), "Mean depreciation percentage"),
    ("Highest average price brand", f"{highest_price_brand} ({money2(brand_stats.loc[highest_price_brand, 'avg_price'])})", "Brand-level mean price"),
    ("Lowest average price brand", f"{lowest_price_brand} ({money2(brand_stats.loc[lowest_price_brand, 'avg_price'])})", "Brand-level mean price"),
    ("State with most records", f"{top_state} ({state_stats.loc[top_state, 'records']:,})", "Record count, not sales volume"),
    ("Most frequent brand", f"{most_common_brand} ({most_common_brand_count:,})", "Record count, not sales volume"),
    ("Most frequent fuel type", f"{most_common_fuel} ({most_common_fuel_count:,})", "Record count, not sales volume"),
    ("Overall resale retention", pct(retention_overall), "Total resale value / total price"),
]

print(pd.DataFrame(kpi_items, columns=["KPI", "Value", "Details"]).to_string(index=False))


# ===========================================================================
# 4. MARKET SEGMENTATION
# ===========================================================================
section("4. CUSTOMER AND MARKET SEGMENTATION")

tercile_1 = df["price_inr"].quantile(1 / 3)
tercile_2 = df["price_inr"].quantile(2 / 3)

# Practical thresholds, rounded from the data-driven terciles
budget_limit = 150000
premium_limit = 275000

df["segment"] = pd.cut(
    df["price_inr"],
    bins=[-np.inf, budget_limit, premium_limit, np.inf],
    labels=["Budget", "Mid-range", "Premium"],
)

segment_order = ["Budget", "Mid-range", "Premium"]
segment_stats = df.groupby("segment", observed=True).agg(
    records=("segment", "size"),
    avg_price=("price_inr", "mean"),
    avg_mileage=("mileage_kmpl", "mean"),
    avg_resale=("resale_price_inr", "mean"),
    avg_depreciation_pct=("depreciation_percentage", "mean"),
    avg_age=("bike_age", "mean"),
).reindex(segment_order)

print("Data-driven terciles :", money2(tercile_1), "and", money2(tercile_2))
print("Applied thresholds   : Budget <= Rs. 1,50,000; Mid-range Rs. 1,50,001-2,75,000; Premium > Rs. 2,75,000")
print(segment_stats.round(2).to_string())


# ===========================================================================
# 5. CORRELATION ANALYSIS
# ===========================================================================
section("5. CORRELATION AND RELATIONSHIP ANALYSIS")

corr_columns = [
    "price_inr",
    "resale_price_inr",
    "engine_capacity_cc",
    "mileage_kmpl",
    "bike_age",
    "depreciation",
    "depreciation_percentage",
]
corr = df[corr_columns].corr()

r_price_resale = corr.loc["price_inr", "resale_price_inr"]
r_price_dep = corr.loc["price_inr", "depreciation"]
r_resale_dep_pct = corr.loc["resale_price_inr", "depreciation_percentage"]
r_dep_dep_pct = corr.loc["depreciation", "depreciation_percentage"]
r_engine_mileage = corr.loc["engine_capacity_cc", "mileage_kmpl"]
r_age_dep_pct = corr.loc["bike_age", "depreciation_percentage"]
r_price_engine = corr.loc["price_inr", "engine_capacity_cc"]
r_price_mileage = corr.loc["price_inr", "mileage_kmpl"]

print(corr.round(3).to_string())
print("\nKey correlations:")
print(f"Price vs resale price          : {r_price_resale:.3f}")
print(f"Price vs depreciation amount   : {r_price_dep:.3f}")
print(f"Resale vs depreciation percent : {r_resale_dep_pct:.3f}")
print(f"Engine capacity vs mileage     : {r_engine_mileage:.3f}")
print(f"Bike age vs depreciation %     : {r_age_dep_pct:.3f}")


# ===========================================================================
# 6. YEARLY AVERAGE PRICE (for chart interpretation)
# ===========================================================================
year_avg = df.groupby("year_of_manufacture")["price_inr"].mean().sort_index()
year_min_value = year_avg.min()
year_max_value = year_avg.max()
year_min_label = int(year_avg.idxmin())
year_max_label = int(year_avg.idxmax())

fuel_stats = df.groupby("fuel_type").agg(
    records=("fuel_type", "size"),
    avg_mileage=("mileage_kmpl", "mean"),
    avg_price=("price_inr", "mean"),
).sort_values("records", ascending=False)
fuel_stats["share_pct"] = fuel_stats["records"] / total_records * 100


# ===========================================================================
# 7. CREATE ADDITIONAL VALUE-ADD CHARTS
# ===========================================================================
section("6. CREATE ADDITIONAL ANALYTICAL CHARTS")

# Chart 8: Market segment analysis
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
seg_counts = segment_stats["records"]
axes[0].bar(seg_counts.index, seg_counts.values, color=[ACCENT_HEX, NAVY_HEX, GOLD_HEX])
axes[0].set_title("Record Count by Price Segment")
axes[0].set_xlabel("Segment")
axes[0].set_ylabel("Number of Records")
for i, value in enumerate(seg_counts.values):
    axes[0].text(i, value + 30, f"{value:,}", ha="center", fontsize=9)

x = np.arange(len(segment_order))
width = 0.38
axes[1].bar(x - width / 2, segment_stats["avg_price"], width,
            label="Average price", color=NAVY_HEX)
axes[1].bar(x + width / 2, segment_stats["avg_resale"], width,
            label="Average resale", color=ACCENT_HEX)
axes[1].set_xticks(x)
axes[1].set_xticklabels(segment_order)
axes[1].set_title("Average Price vs Resale Price by Segment")
axes[1].set_xlabel("Segment")
axes[1].set_ylabel("Amount (INR)")
axes[1].yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/1000:.0f}k"))
axes[1].legend()
plt.suptitle("Market Segmentation: Volume, Price and Resale Value", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(CHART_08, dpi=170, bbox_inches="tight")
plt.close()

# Chart 9: State-level record counts and average prices
fig, axes = plt.subplots(1, 2, figsize=(15, 7))
state_sorted = state_stats.sort_values("records", ascending=True)
axes[0].barh(state_sorted.index, state_sorted["records"], color=NAVY_HEX)
axes[0].set_title("Record Count by State")
axes[0].set_xlabel("Number of Records")
axes[0].set_ylabel("State")
for i, value in enumerate(state_sorted["records"]):
    axes[0].text(value + 4, i, f"{value:,}", va="center", fontsize=8)

state_price_sorted = state_stats.sort_values("avg_price", ascending=True)
axes[1].barh(state_price_sorted.index, state_price_sorted["avg_price"], color=GOLD_HEX)
axes[1].set_title("Average Bike Price by State")
axes[1].set_xlabel("Average Price (INR)")
axes[1].set_ylabel("State")
axes[1].xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/1000:.0f}k"))
for i, value in enumerate(state_price_sorted["avg_price"]):
    axes[1].text(value + 150, i, f"{value/1000:.1f}k", va="center", fontsize=8)

plt.suptitle("Geographical Distribution of Records and Average Price", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(CHART_09, dpi=170, bbox_inches="tight")
plt.close()

# Chart 10: Brand resale retention and depreciation
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
retention_sorted = brand_stats.sort_values("retention_pct", ascending=True)
axes[0].barh(retention_sorted.index, retention_sorted["retention_pct"], color=ACCENT_HEX)
axes[0].set_title("Resale Value Retention by Brand")
axes[0].set_xlabel("Retention (%)")
axes[0].set_ylabel("Brand")
axes[0].set_xlim(55, 62)
for i, value in enumerate(retention_sorted["retention_pct"]):
    axes[0].text(value + 0.05, i, f"{value:.2f}%", va="center", fontsize=8)

dep_sorted = brand_stats.sort_values("avg_depreciation_pct", ascending=True)
axes[1].barh(dep_sorted.index, dep_sorted["avg_depreciation_pct"], color=GOLD_HEX)
axes[1].set_title("Average Depreciation by Brand")
axes[1].set_xlabel("Average Depreciation (%)")
axes[1].set_ylabel("Brand")
axes[1].set_xlim(38, 42)
for i, value in enumerate(dep_sorted["avg_depreciation_pct"]):
    axes[1].text(value + 0.02, i, f"{value:.2f}%", va="center", fontsize=8)

plt.suptitle("Brand Performance: Retention and Depreciation", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(CHART_10, dpi=170, bbox_inches="tight")
plt.close()

# Chart 11: Price vs resale and age vs depreciation
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
axes[0].scatter(df["price_inr"], df["resale_price_inr"], s=8, alpha=0.25, color=NAVY_HEX)
fit = np.polyfit(df["price_inr"], df["resale_price_inr"], 1)
x_line = np.linspace(df["price_inr"].min(), df["price_inr"].max(), 100)
axes[0].plot(x_line, fit[0] * x_line + fit[1], color=GOLD_HEX, linewidth=2)
axes[0].set_title(f"Price vs Resale Price (r = {r_price_resale:.3f})")
axes[0].set_xlabel("Price (INR)")
axes[0].set_ylabel("Resale Price (INR)")
axes[0].xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/1000:.0f}k"))
axes[0].yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v/1000:.0f}k"))

axes[1].scatter(df["bike_age"], df["depreciation_percentage"], s=8, alpha=0.25, color=ACCENT_HEX)
axes[1].set_title(f"Bike Age vs Depreciation % (r = {r_age_dep_pct:.3f})")
axes[1].set_xlabel("Bike Age (years)")
axes[1].set_ylabel("Depreciation (%)")

plt.suptitle("Relationship Analysis: Resale Value and Age-Related Depreciation", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(CHART_11, dpi=170, bbox_inches="tight")
plt.close()

new_chart_files = [CHART_08, CHART_09, CHART_10, CHART_11]
for chart_file in new_chart_files:
    print("Created:", os.path.basename(chart_file))


# ===========================================================================
# 8. KPI SUMMARY CSV
# ===========================================================================
section("7. WRITE KPI SUMMARY CSV")

kpi_df = pd.DataFrame(kpi_items, columns=["KPI", "Value", "Details"])
kpi_df.to_csv(KPI_FILE, index=False, encoding="utf-8-sig")
print("Saved:", KPI_FILE)
print(kpi_df.to_string(index=False))


# ===========================================================================
# 9. BUSINESS INSIGHTS TEXT FILE
# ===========================================================================
section("8. WRITE BUSINESS INSIGHTS")

factual_insights = [
    f"1. The cleaned dataset contains {total_records:,} bike records and {cleaned_column_count} cleaned columns (plus a temporary segment field), with no missing values, no duplicate records and no IQR-flagged outliers.",
    f"2. The average bike price is {money2(avg_price)} and the median is {money2(median_price)}; skewness is {price_skew:.3f}, indicating a near-symmetric price distribution.",
    f"3. The average resale price is {money2(avg_resale)} and overall resale retention is {retention_overall:.2f}%; the average depreciation is {pct(avg_dep_pct)}.",
    f"4. Recorded mileage averages {avg_mileage:.2f} km/l: Electric {fuel_stats.loc['Electric', 'avg_mileage']:.2f}, Hybrid {fuel_stats.loc['Hybrid', 'avg_mileage']:.2f} and Petrol {fuel_stats.loc['Petrol', 'avg_mileage']:.2f}. Electric and hybrid units require verification.",
    f"5. The average bike age is {avg_age:.2f} years using {CURRENT_YEAR} as the reference year; ages range from {df['bike_age'].min()} to {df['bike_age'].max()} years.",
    f"6. {highest_price_brand} has the highest average price ({money2(brand_stats.loc[highest_price_brand, 'avg_price'])}); {lowest_price_brand} has the lowest ({money2(brand_stats.loc[lowest_price_brand, 'avg_price'])}). The spread is only {money2(brand_stats.loc[highest_price_brand, 'avg_price'] - brand_stats.loc[lowest_price_brand, 'avg_price'])}.",
    f"7. Resale retention ranges narrowly from {brand_stats['retention_pct'].min():.2f}% to {brand_stats['retention_pct'].max():.2f}%; {highest_retention_brand} is highest and {lowest_retention_brand} is lowest.",
    f"8. Brand-wise depreciation ranges from {brand_stats['avg_depreciation_pct'].min():.2f}% ({lowest_dep_brand}) to {brand_stats['avg_depreciation_pct'].max():.2f}% ({highest_dep_brand}).",
    f"9. {top_state} has the most records ({state_stats.loc[top_state, 'records']:,}), but all states are close: the top five are " + ", ".join([f"{s} ({int(state_stats.loc[s, 'records']):,})" for s in state_stats.head(5).index]) + ".",
    f"10. Average price across states ranges from {money2(state_stats['avg_price'].min())} ({lowest_price_state}) to {money2(state_stats['avg_price'].max())} ({highest_price_state}), a spread of only {money2(state_stats['avg_price'].max() - state_stats['avg_price'].min())}.",
    f"11. Using rounded tercile thresholds of Rs. 1,50,000 and Rs. 2,75,000, the segments contain {int(segment_stats.loc['Budget', 'records']):,} Budget, {int(segment_stats.loc['Mid-range', 'records']):,} Mid-range and {int(segment_stats.loc['Premium', 'records']):,} Premium records.",
    f"12. Average mileage is almost identical across price segments: Budget {segment_stats.loc['Budget', 'avg_mileage']:.2f}, Mid-range {segment_stats.loc['Mid-range', 'avg_mileage']:.2f} and Premium {segment_stats.loc['Premium', 'avg_mileage']:.2f} km/l.",
    f"13. Price and resale price are strongly positively correlated (r = {r_price_resale:.3f}); this is partly structural because depreciation is calculated from price and resale price.",
    f"14. Engine capacity and mileage are effectively uncorrelated (r = {r_engine_mileage:.3f}); bike age and depreciation percentage are also effectively uncorrelated (r = {r_age_dep_pct:.3f}) in this dataset.",
    f"15. The most frequent brand is {most_common_brand} ({most_common_brand_count:,} records, {most_common_brand_count / total_records * 100:.2f}%) and the most frequent fuel type is {most_common_fuel} ({most_common_fuel_count:,} records, {most_common_fuel_count / total_records * 100:.2f}%).",
]

assumptions = [
    "A1. Price bands for Budget, Mid-range and Premium are analyst-defined thresholds rounded from the dataset's 33rd and 67th percentiles. Different thresholds would change segment sizes.",
    "A2. Customer segments are inferred from price and recorded bike attributes only; the dataset contains no income, age, occupation or actual buyer information.",
    "A3. Record counts are treated as representation in the dataset, not as sales volume. No transaction or sales-date field exists.",
]

recommendation_insights = [
    "R1. Manufacturers should validate and standardise efficiency units, especially for electric and hybrid bikes, before using mileage in marketing or total-cost-of-ownership claims.",
    "R2. Dealers should plan inventory around the three price bands because records are spread widely across Budget, Mid-range and Premium categories.",
    "R3. Marketing teams should avoid overemphasising brand-based price positioning because average brand prices differ by only about 4.3%, while segment-specific messaging may be more useful.",
    "R4. Resale businesses can use the observed retention corridor of about 59-60% as a starting benchmark, but must validate it with local transaction data.",
    "R5. All recommendations require validation with actual sales, cost and customer data before financial commitments are made.",
]

with open(INSIGHTS_FILE, "w", encoding="utf-8") as file:
    file.write("BIKE SALES INDIA - BUSINESS INSIGHTS\n")
    file.write("=" * 70 + "\n")
    file.write(f"Prepared: {REPORT_DATE}\n")
    file.write(f"Source: cleaned_bike_sales_india.csv ({total_records:,} records)\n\n")
    file.write("FACTUAL FINDINGS (calculated directly from the dataset)\n")
    file.write("-" * 70 + "\n")
    for item in factual_insights:
        file.write(item + "\n")
    file.write("\nASSUMPTIONS\n")
    file.write("-" * 70 + "\n")
    for item in assumptions:
        file.write(item + "\n")
    file.write("\nRECOMMENDATIONS (proposed actions requiring validation)\n")
    file.write("-" * 70 + "\n")
    for item in recommendation_insights:
        file.write(item + "\n")

print("Saved:", INSIGHTS_FILE)
print(f"{len(factual_insights)} factual insights written.")


# ===========================================================================
# 10. REPORT CONTENT BLOCKS (shared by PDF and DOCX)
# ===========================================================================
section("9. BUILD REPORT CONTENT")

blocks = []


def add_h1(text):
    blocks.append(("h1", text))


def add_h2(text):
    blocks.append(("h2", text))


def add_p(text):
    blocks.append(("p", text))


def add_bullets(items):
    blocks.append(("bullets", items))


def add_table(caption, headers, rows, widths_cm):
    blocks.append(("table", (caption, headers, rows, widths_cm)))


def add_image(path, caption):
    blocks.append(("image", (path, caption)))


# ---- 1. Executive Summary ----
add_h1("1. Executive Summary")
add_p(
    "This report extends the completed cleaning, transformation and exploratory analysis of the Bike Sales India dataset. "
    "Its purpose is to convert the cleaned data into decision-ready insight on pricing, resale value, mileage, brand performance, "
    "geography, market segments and relationships among key variables. The analysis is descriptive and evidence-based; it does not "
    "attempt to forecast sales or estimate profit because the required historical and financial fields are not present."
)
add_p(
    f"Across {total_records:,} bike records, the average price is {money2(avg_price)} and the median price is {money2(median_price)}, "
    f"indicating a near-symmetric distribution (skewness {price_skew:.3f}). The average resale price is {money2(avg_resale)}, equivalent "
    f"to overall resale retention of {retention_overall:.2f}% and average depreciation of {avg_dep_pct:.2f}%. Recorded mileage averages "
    f"{avg_mileage:.2f} km/l, although electric and hybrid values require unit verification."
)
add_p(
    f"Brand and state averages are unusually close. {highest_price_brand} has the highest average price at "
    f"{money2(brand_stats.loc[highest_price_brand, 'avg_price'])} and {lowest_price_brand} the lowest at "
    f"{money2(brand_stats.loc[lowest_price_brand, 'avg_price'])}, a spread of only "
    f"{money2(brand_stats.loc[highest_price_brand, 'avg_price'] - brand_stats.loc[lowest_price_brand, 'avg_price'])}. "
    f"{top_state} has the most records ({state_stats.loc[top_state, 'records']:,}), but record counts are balanced across all ten states. "
    f"The price-resale correlation is strong (r = {r_price_resale:.3f}), while engine capacity versus mileage "
    f"(r = {r_engine_mileage:.3f}) and bike age versus depreciation percentage (r = {r_age_dep_pct:.3f}) show no meaningful relationship."
)
add_p(
    "Key opportunities include price-band portfolio planning, resale-value positioning and a carefully validated electric/hybrid efficiency "
    "message. Key challenges are the apparent uniformity of the data, weak differentiation between brands and states, unverified efficiency "
    "units and the absence of sales dates, customer demographics, transaction prices, costs or profit fields."
)
add_bullets([
    f"Dataset size: {total_records:,} records and {len(df.columns)} columns after segmentation (23 columns in the cleaned file plus the temporary segment field).",
    f"Price profile: mean {money2(avg_price)}, median {money2(median_price)}, range {money2(df['price_inr'].min())} to {money2(df['price_inr'].max())}.",
    f"Resale profile: mean {money2(avg_resale)}, average retention {retention_overall:.2f}%, average depreciation {avg_dep_pct:.2f}%.",
    f"Mileage profile: overall {avg_mileage:.2f} km/l; Electric {fuel_stats.loc['Electric', 'avg_mileage']:.2f}, Hybrid {fuel_stats.loc['Hybrid', 'avg_mileage']:.2f}, Petrol {fuel_stats.loc['Petrol', 'avg_mileage']:.2f}.",
    f"Market structure: Budget {segment_stats.loc['Budget', 'records']:,}, Mid-range {segment_stats.loc['Mid-range', 'records']:,}, Premium {segment_stats.loc['Premium', 'records']:,} records.",
    "All findings are factual calculations from the dataset; recommendations are separate proposals requiring business validation.",
])

# ---- 2. Business Objectives ----
add_h1("2. Business Objectives")
add_p("The report addresses the following business questions:")
add_bullets([
    "Profile the dataset and assess its quality, completeness and fitness for descriptive business analysis.",
    "Quantify central tendency, dispersion, skewness and outliers for the main numerical variables.",
    "Benchmark brands and states on price, mileage, resale value and depreciation.",
    "Segment the market by price and compare brand, fuel and resale characteristics across segments.",
    "Measure the strength and direction of relationships among price, resale, engine capacity, mileage and age.",
    "Translate the findings into practical recommendations while documenting limitations and the need for validation.",
])

# ---- 3. Dataset Overview ----
add_h1("3. Dataset Overview")
add_p(
    f"The cleaned dataset contains {total_records:,} rows and {cleaned_column_count} columns, plus a temporary segment field created for this analysis "
    f"(24 columns in the working copy). Of the {cleaned_column_count} cleaned columns, {len(numeric_cols_all)} are numerical and {len(categorical_cols_all)} are categorical. The original file "
    "has 15 columns; the cleaned file adds five standardised numerical columns (using StandardScaler) and three engineered columns "
    "(bike_age, depreciation and depreciation_percentage)."
)
add_p(
    "The variables describe the state, brand, model, price, manufacturing year, engine capacity, fuel type, mileage, owner type, "
    "registration year, insurance status, seller type, resale price and city tier. Prices and resale prices are recorded in Indian rupees; "
    "mileage is recorded as km/l; engine capacity is recorded in cc; average daily distance is recorded in km. Manufacturing and registration "
    "years span 2015 to 2024. There is no sale date, transaction value, discount, cost or profit field."
)
add_p(
    "Data quality checks found no missing values, no duplicate records, no invalid values across the tested business rules and no IQR-flagged "
    "outliers in the original numeric fields. Data types are appropriate after preprocessing, and text fields are consistently trimmed."
)
add_table(
    "Table 1: Data quality checklist",
    ["Check", "Result", "Comment"],
    [
        ["Missing values", "0", "No imputation required"],
        ["Duplicate records", "0", "No rows removed"],
        ["Invalid values", "0", "Price, mileage, engine, year and registration checks passed"],
        ["IQR outliers", "0", "No extreme values flagged in original numeric fields"],
        ["Data types", "Corrected", "Numerical fields converted and integer fields standardised"],
        ["White spaces", "Removed", "Text fields stripped and internal spaces collapsed"],
        ["Row preservation", f"{len(df):,}", "Same row count as the original dataset"],
    ],
    [4.2, 2.8, 9.5],
)
add_p(
    "Data-quality assessment: although no technical defects were found, several distributional signals suggest that the dataset may be "
    "synthetic or simulated. Eight brands and three fuel types are almost evenly represented; brand and state averages differ only "
    f"marginally; engine capacity is uncorrelated with mileage (r = {r_engine_mileage:.3f}); and bike age is uncorrelated with depreciation "
    f"percentage (r = {r_age_dep_pct:.3f}). This is an analytical assessment, not a confirmed fact about the source."
)
add_h2("3.1 Summary of Completed Preprocessing")
add_bullets([
    "Loaded the CSV with BOM handling and displayed the first/last rows, shape, columns, data types and statistical summary.",
    "Checked and handled missing values using median/mode rules; none were present.",
    "Removed duplicate records; none were present.",
    "Corrected data types and converted year, price and engine fields to integers.",
    "Trimmed leading/trailing spaces and collapsed repeated internal spaces in text fields.",
    "Checked invalid values and IQR outliers; none were found or removed.",
    "Standardised column names to snake_case and standardised brand, fuel and state values.",
    "Added standardised numerical columns without overwriting originals.",
    "Created Bike_Age, Depreciation and Depreciation_Percentage.",
    "Saved the transformed data as cleaned_bike_sales_india.csv without changing the original file.",
])

# ---- 4. Methodology ----
add_h1("4. Methodology")
add_p("The analysis uses a transparent, reproducible descriptive workflow:")
add_bullets([
    "Validated row counts, data types and missing values in the cleaned dataset against the original file.",
    "Calculated mean, median, mode, minimum, maximum, standard deviation, variance, quartiles, IQR and skewness for key numerical variables.",
    "Built KPI tables and grouped summaries by brand, state and price segment.",
    "Measured Pearson correlations among price, resale, engine capacity, mileage, age and depreciation.",
    "Created three practical price segments using tercile-derived, rounded thresholds of Rs. 1,50,000 and Rs. 2,75,000.",
    "Reused the seven existing charts from the earlier analysis and added four charts for segmentation, geography, brand retention and relationship analysis.",
    "Generated this report programmatically in PDF and DOCX with consistent headings, tables, figures and page numbers.",
])
add_p(
    "Factual findings are direct calculations from the dataset. Assumptions are explicitly labelled interpretations, such as the choice of "
    "price thresholds or the inference of customer groups. Recommendations are proposed actions that require validation with actual sales, "
    "cost and customer data. Correlation is treated as association, not causation."
)

# ---- 5. Descriptive Statistical Analysis ----
add_h1("5. Descriptive Statistical Analysis")
add_p(
    f"The price distribution is almost perfectly symmetric: mean {money2(avg_price)}, median {money2(median_price)} and skewness "
    f"{price_skew:.3f}. The interquartile range is {money2(df['price_inr'].quantile(0.75) - df['price_inr'].quantile(0.25))}, and the full "
    f"range is {money2(df['price_inr'].min())} to {money2(df['price_inr'].max())}. The absence of IQR outliers reflects a wide but "
    "continuous spread rather than a cluster of extreme values."
)
add_p(
    f"Resale price has a moderate positive skew ({resale_skew:.3f}): mean {money2(avg_resale)} and median {money2(median_resale)}. "
    f"Mileage has a mild negative skew ({mileage_skew:.3f}), with a mean of {avg_mileage:.2f} km/l and median of "
    f"{df['mileage_kmpl'].median():.2f} km/l. Engine capacity and average daily distance are broadly centred, and bike age is evenly spread "
    f"between {df['bike_age'].min()} and {df['bike_age'].max()} years."
)
add_table(
    "Table 2: Central tendency and range",
    ["Variable", "Mean", "Median", "Mode", "Minimum", "Maximum"],
    [[row["Variable"], f"{row['Mean']:,.2f}", f"{row['Median']:,.2f}", f"{row['Mode']:,.2f}",
      f"{row['Minimum']:,.2f}", f"{row['Maximum']:,.2f}"] for row in stats_rows],
    [4.2, 2.55, 2.55, 2.55, 2.55, 2.55],
)
add_table(
    "Table 3: Dispersion, quartiles and skewness",
    ["Variable", "Std Dev", "Variance", "Q1", "Q3", "IQR", "Skewness"],
    [[row["Variable"], f"{row['Std Dev']:,.2f}", f"{row['Variance']:,.2f}", f"{row['Q1']:,.2f}",
      f"{row['Q3']:,.2f}", f"{row['IQR']:,.2f}", f"{row['Skewness']:.3f}"] for row in stats_rows],
    [3.8, 2.35, 2.75, 2.05, 2.05, 2.05, 1.95],
)
add_p(
    "Important patterns: price is near-symmetric and widely spread; resale price is moderately right-skewed; mileage is mildly left-skewed; "
    "and depreciation percentage is fairly stable around 40%. Mode values are reported for completeness, but for continuous variables the "
    "mean, median and quartiles are more useful business benchmarks. No IQR outliers were detected, but that does not validate every "
    "record; unit plausibility is discussed in the Limitations section."
)

# ---- 6. KPI Summary ----
add_h1("6. KPI Summary")
add_p(
    "The KPI table consolidates the headline metrics. Record counts describe dataset representation and must not be interpreted as actual "
    "sales volume because no sales or transaction field exists."
)
add_table(
    "Table 4: Key performance indicators",
    ["KPI", "Value", "Details"],
    [[item[0], item[1], item[2]] for item in kpi_items],
    [5.2, 5.6, 6.2],
)
add_p(
    f"The headline picture is a market with an average price of {money2(avg_price)}, average resale of {money2(avg_resale)} and average "
    f"retention of {retention_overall:.2f}%. Mileage is high on paper at {avg_mileage:.2f} km/l, driven by electric and hybrid records. "
    f"The most represented brand is {most_common_brand} and the most represented fuel type is {most_common_fuel}, but both leads are small "
    "and should not be treated as market-share evidence."
)

# ---- 7. Brand Performance ----
add_h1("7. Brand Performance Analysis")
add_p(
    f"Brands are compared on average price, mileage, resale value, depreciation and retention. {highest_price_brand} is the premium brand "
    f"by average price ({money2(brand_stats.loc[highest_price_brand, 'avg_price'])}) and {lowest_price_brand} the most affordable "
    f"({money2(brand_stats.loc[lowest_price_brand, 'avg_price'])}). However, the difference is only "
    f"{money2(brand_stats.loc[highest_price_brand, 'avg_price'] - brand_stats.loc[lowest_price_brand, 'avg_price'])}, about "
    f"{(brand_stats.loc[highest_price_brand, 'avg_price'] - brand_stats.loc[lowest_price_brand, 'avg_price']) / avg_price * 100:.2f}% of the overall average price."
)
add_table(
    "Table 5: Brand performance summary",
    ["Brand", "Records", "Avg Price (INR)", "Avg Mileage (km/l)", "Avg Resale (INR)", "Dep. (%)", "Retention (%)"],
    [[brand, f"{int(row['records']):,}", f"{row['avg_price']:,.0f}", f"{row['avg_mileage']:.2f}",
      f"{row['avg_resale']:,.0f}", f"{row['avg_depreciation_pct']:.2f}", f"{row['retention_pct']:.2f}"]
     for brand, row in brand_stats.iterrows()],
    [3.05, 1.65, 2.45, 2.15, 2.5, 2.1, 2.3],
)
add_bullets([
    f"Premium brand by average price: {highest_price_brand} at {money2(brand_stats.loc[highest_price_brand, 'avg_price'])}.",
    f"Most affordable brand: {lowest_price_brand} at {money2(brand_stats.loc[lowest_price_brand, 'avg_price'])}.",
    f"Best resale retention: {highest_retention_brand} at {brand_stats.loc[highest_retention_brand, 'retention_pct']:.2f}%; lowest: {lowest_retention_brand} at {brand_stats.loc[lowest_retention_brand, 'retention_pct']:.2f}%.",
    f"Lowest average depreciation: {lowest_dep_brand} at {brand_stats.loc[lowest_dep_brand, 'avg_depreciation_pct']:.2f}%; highest: {highest_dep_brand} at {brand_stats.loc[highest_dep_brand, 'avg_depreciation_pct']:.2f}%.",
    f"Mileage range by brand is narrow: {brand_stats['avg_mileage'].min():.2f} to {brand_stats['avg_mileage'].max():.2f} km/l; {highest_mileage_brand} is highest and {lowest_mileage_brand} is lowest.",
])
add_p(
    "The practical implication is that brand alone is a weak differentiator in this dataset. The retention spread is under one percentage "
    "point and the average-price spread is about 4.3%. Brand positioning should therefore be supported by features, service quality, "
    "warranty and verified resale performance rather than price tier alone."
)

# ---- 8. Geographical Analysis ----
add_h1("8. Geographical Analysis")
add_p(
    f"Record counts are balanced across the ten states, ranging from {state_stats['records'].min():,} to {state_stats['records'].max():,}. "
    f"The top five states by record count are " +
    ", ".join([f"{s} ({int(state_stats.loc[s, 'records']):,})" for s in state_stats.head(5).index]) + ". "
    "These are counts of records in the dataset, not sales volumes."
)
add_table(
    "Table 6: State-wise performance summary",
    ["State", "Records", "Avg Price (INR)", "Avg Resale (INR)", "Avg Mileage (km/l)", "Dep. (%)"],
    [[state, f"{int(row['records']):,}", f"{row['avg_price']:,.0f}", f"{row['avg_resale']:,.0f}",
      f"{row['avg_mileage']:.2f}", f"{row['avg_depreciation_pct']:.2f}"]
     for state, row in state_stats.iterrows()],
    [3.4, 1.8, 2.8, 2.8, 2.5, 2.2],
)
add_bullets([
    f"Highest average price: {highest_price_state} at {money2(state_stats.loc[highest_price_state, 'avg_price'])}; lowest: {lowest_price_state} at {money2(state_stats.loc[lowest_price_state, 'avg_price'])}.",
    f"Highest average resale: {highest_resale_state} at {money2(state_stats.loc[highest_resale_state, 'avg_resale'])}; lowest: {lowest_resale_state} at {money2(state_stats.loc[lowest_resale_state, 'avg_resale'])}.",
    f"Highest average depreciation: {highest_dep_state} at {state_stats.loc[highest_dep_state, 'avg_depreciation_pct']:.2f}%; lowest: {lowest_dep_state} at {state_stats.loc[lowest_dep_state, 'avg_depreciation_pct']:.2f}%.",
    f"The state-level average price spread is only {money2(state_stats['avg_price'].max() - state_stats['avg_price'].min())}, which limits strong geographic conclusions.",
])
add_p(
    "Geographical patterns are weak. The data suggests broad national representation rather than concentrated regional demand. Potential "
    "opportunities include state-specific campaigns in the top five states and further investigation of the highest-price and highest-resale "
    "markets, but spend allocation should be validated against actual sales and conversion data."
)

# ---- 9. Segmentation ----
add_h1("9. Customer and Market Segmentation")
add_p(
    f"The price terciles of the dataset are {money2(tercile_1)} and {money2(tercile_2)}. For business usability these were rounded to "
    f"Rs. 1,50,000 and Rs. 2,75,000, producing Budget (<= Rs. 1,50,000), Mid-range (Rs. 1,50,001 to Rs. 2,75,000) and Premium (> Rs. 2,75,000) "
    "segments. The thresholds are an analytical assumption; different cut-offs would change segment sizes."
)
add_table(
    "Table 7: Price segment profile",
    ["Segment", "Records", "Avg Price (INR)", "Avg Mileage (km/l)", "Avg Resale (INR)", "Dep. (%)", "Avg Age (years)"],
    [[segment, f"{int(row['records']):,}", f"{row['avg_price']:,.0f}", f"{row['avg_mileage']:.2f}",
      f"{row['avg_resale']:,.0f}", f"{row['avg_depreciation_pct']:.2f}", f"{row['avg_age']:.2f}"]
     for segment, row in segment_stats.iterrows()],
    [2.35, 1.65, 2.6, 2.35, 2.7, 2.0, 2.1],
)
add_p(
    f"The segments contain {int(segment_stats.loc['Budget', 'records']):,} Budget, {int(segment_stats.loc['Mid-range', 'records']):,} "
    f"Mid-range and {int(segment_stats.loc['Premium', 'records']):,} Premium records. Average price rises from "
    f"{money2(segment_stats.loc['Budget', 'avg_price'])} to {money2(segment_stats.loc['Premium', 'avg_price'])}, and average resale rises from "
    f"{money2(segment_stats.loc['Budget', 'avg_resale'])} to {money2(segment_stats.loc['Premium', 'avg_resale'])}. In contrast, average mileage "
    f"is almost flat across segments ({segment_stats['avg_mileage'].min():.2f} to {segment_stats['avg_mileage'].max():.2f} km/l), and "
    f"depreciation is also similar ({segment_stats['avg_depreciation_pct'].min():.2f}% to {segment_stats['avg_depreciation_pct'].max():.2f}%). "
    "Brand and fuel mixes are nearly balanced across the three segments."
)
add_bullets([
    "Budget segment - inferred target group: price-sensitive commuters and first-time buyers. Evidence: average price about Rs. 1.00 lakh and average resale about Rs. 0.60 lakh.",
    "Mid-range segment - inferred target group: value-seeking buyers upgrading from entry models. Evidence: average price about Rs. 2.13 lakh and the largest record count.",
    "Premium segment - inferred target group: enthusiasts and higher-budget buyers. Evidence: average price about Rs. 3.38 lakh and average resale about Rs. 2.02 lakh.",
    "Important distinction: these customer groups are inferred from price and recorded bike attributes. The dataset does not contain actual customer demographics, income, age, occupation or buying behaviour.",
])

# ---- 10. Correlation ----
add_h1("10. Correlation and Relationship Analysis")
add_p(
    "Pearson correlation was used to measure linear association. Values near +1 indicate a strong positive relationship, values near -1 a "
    "strong negative relationship and values near 0 a negligible linear relationship. Correlation does not imply causation."
)
add_table(
    "Table 8: Key correlation results",
    ["Variable pair", "r", "Strength", "Interpretation"],
    [
        ["Price vs resale price", f"{r_price_resale:.3f}", "Strong positive", "Higher-priced bikes tend to have higher resale values; partly structural."],
        ["Price vs depreciation amount", f"{r_price_dep:.3f}", "Strong positive", "Depreciation amount rises with price; partly arithmetic."],
        ["Depreciation amount vs depreciation %", f"{r_dep_dep_pct:.3f}", "Moderate positive", "Larger absolute depreciation is associated with a higher percentage."],
        ["Resale price vs depreciation %", f"{r_resale_dep_pct:.3f}", "Moderate negative", "Higher-resale bikes tend to have lower depreciation percentages."],
        ["Engine capacity vs mileage", f"{r_engine_mileage:.3f}", "Negligible", "No meaningful linear relationship in this dataset."],
        ["Bike age vs depreciation %", f"{r_age_dep_pct:.3f}", "Negligible", "Age does not explain depreciation in this dataset."],
        ["Price vs engine capacity", f"{r_price_engine:.3f}", "Negligible", "Engine size does not explain price here."],
        ["Price vs mileage", f"{r_price_mileage:.3f}", "Negligible", "Mileage does not explain price here."],
    ],
    [4.4, 1.3, 2.5, 8.0],
)
add_bullets([
    f"Strong positive relationship: price and resale price (r = {r_price_resale:.3f}).",
    f"Strong positive but partly structural relationship: price and depreciation amount (r = {r_price_dep:.3f}).",
    f"Moderate negative relationship: resale price and depreciation percentage (r = {r_resale_dep_pct:.3f}).",
    f"Negligible relationships: engine capacity versus mileage (r = {r_engine_mileage:.3f}) and bike age versus depreciation percentage (r = {r_age_dep_pct:.3f}).",
])
add_p(
    "The price-resale relationship is partly built into the data because depreciation is calculated from price and resale price. The weak "
    "engine-mileage and age-depreciation relationships contradict typical real-world expectations and reinforce the possibility that the "
    "dataset is simulated or missing important explanatory variables. No causal claim should be made from these correlations."
)

# ---- 11. Visualization Interpretation ----
add_h1("11. Visualization Interpretation")
add_p(
    "This section interprets the seven existing charts and four additional charts created for this advanced analysis. The additional charts "
    "were added because they provide specific value for segmentation, geography, brand retention and relationship analysis."
)

viz_items = [
    {
        "title": "Line Chart: Year of Manufacture vs Average Bike Price",
        "file": CHART_01,
        "objective": "Examine whether average bike price follows a trend across manufacturing years.",
        "observation": f"Average price moves within a narrow band, from {money(year_min_value)} in {year_min_label} to {money(year_max_value)} in {year_max_label}. In 2024 it is {money(year_avg.loc[2024])}.",
        "evidence": f"The full year-to-year range is {money(year_max_value - year_min_value)}, about {(year_max_value - year_min_value) / avg_price * 100:.2f}% of the overall average price, with no monotonic trend.",
        "insight": "Manufacturing year is not a strong price driver in this dataset; price is spread broadly across all years.",
        "recommendation": "Do not price bikes on model year alone. Combine year with condition, specifications and verified resale comparables.",
    },
    {
        "title": "Bar Chart: Brand vs Average Bike Price",
        "file": CHART_02,
        "objective": "Compare average price across brands and identify premium versus affordable brands.",
        "observation": f"{highest_price_brand} has the highest average price at {money(brand_stats.loc[highest_price_brand, 'avg_price'])}; {lowest_price_brand} has the lowest at {money(brand_stats.loc[lowest_price_brand, 'avg_price'])}.",
        "evidence": f"The spread is {money(brand_stats.loc[highest_price_brand, 'avg_price'] - brand_stats.loc[lowest_price_brand, 'avg_price'])}, only {(brand_stats.loc[highest_price_brand, 'avg_price'] - brand_stats.loc[lowest_price_brand, 'avg_price']) / avg_price * 100:.2f}% of the overall average.",
        "insight": "Brand price premiums are weak; all brands operate in a similar price corridor.",
        "recommendation": "Compete on features, service and resale strength rather than price tier alone; validate brand premiums with transaction data.",
    },
    {
        "title": "Histogram: Distribution of Bike Prices",
        "file": CHART_03,
        "objective": "Understand the shape, spread and concentration of bike prices.",
        "observation": f"Prices are spread across the full range of {money(df['price_inr'].min())} to {money(df['price_inr'].max())} without a single dominant cluster.",
        "evidence": f"Mean {money(avg_price)} is almost equal to median {money(median_price)}; skewness is {price_skew:.3f}; IQR is {money(df['price_inr'].quantile(0.25))} to {money(df['price_inr'].quantile(0.75))}.",
        "insight": "Records are distributed broadly across price points, which supports a multi-price-band portfolio.",
        "recommendation": "Plan inventory and marketing around multiple price bands instead of assuming one dominant price point.",
    },
    {
        "title": "Pie Chart: Percentage Distribution of Fuel Types",
        "file": CHART_04,
        "objective": "Measure the representation of each fuel type in the dataset.",
        "observation": f"Hybrid has {fuel_counts.get('Hybrid', 0):,} records ({fuel_counts.get('Hybrid', 0) / total_records * 100:.2f}%), Petrol {fuel_counts.get('Petrol', 0):,} ({fuel_counts.get('Petrol', 0) / total_records * 100:.2f}%) and Electric {fuel_counts.get('Electric', 0):,} ({fuel_counts.get('Electric', 0) / total_records * 100:.2f}%).",
        "evidence": "The three fuel types are almost equally represented, with less than one percentage point between the largest and smallest shares.",
        "insight": "No single fuel type dominates the dataset; the recorded market is diversified.",
        "recommendation": "Maintain a balanced fuel-type portfolio and verify electric/hybrid efficiency units before making cost claims.",
    },
    {
        "title": "Scatter Plot: Engine Capacity vs Mileage",
        "file": CHART_05,
        "objective": "Test whether engine capacity is associated with recorded mileage.",
        "observation": "The points show no visible upward or downward pattern; high and low mileages occur across the engine range.",
        "evidence": f"Pearson correlation is {r_engine_mileage:.3f}, which is effectively zero; R-squared is approximately {r_engine_mileage ** 2:.4f}.",
        "insight": "In this dataset, engine capacity does not explain mileage, contrary to typical real-world expectations.",
        "recommendation": "Collect verified real-world efficiency data before using engine capacity as a proxy for mileage or operating cost.",
    },
    {
        "title": "Heatmap: Correlation between Numerical Columns",
        "file": CHART_06,
        "objective": "Identify strong positive and negative linear relationships among numerical variables.",
        "observation": f"The strongest cells involve price, resale and depreciation; engine capacity, mileage and bike age are largely independent of the price variables.",
        "evidence": f"Price-resale r = {r_price_resale:.3f}, price-depreciation r = {r_price_dep:.3f}, resale-depreciation percentage r = {r_resale_dep_pct:.3f}, engine-mileage r = {r_engine_mileage:.3f}, age-depreciation percentage r = {r_age_dep_pct:.3f}.",
        "insight": "Only price and resale-related variables move together strongly; most operational variables do not explain price in this dataset.",
        "recommendation": "Use multivariate and verified data for pricing decisions; do not infer causation from the heatmap.",
    },
    {
        "title": "Box Plot: Bike Price Distribution by Brand",
        "file": CHART_07,
        "objective": "Compare the median, spread and overlap of bike prices across brands.",
        "observation": "The boxes overlap heavily, and every brand spans a similar range from about Rs. 50,000 to about Rs. 4,00,000.",
        "evidence": f"Brand medians range from {money(brand_median.min())} ({brand_median.idxmin()}) to {money(brand_median.max())} ({brand_median.idxmax()}), while the overall price range is {money(df['price_inr'].min())} to {money(df['price_inr'].max())}.",
        "insight": "The brand label is not a strong predictor of price in this dataset.",
        "recommendation": "Segment by price band, usage and features rather than relying on brand alone for pricing or targeting.",
    },
    {
        "title": "Segment Analysis: Volume, Price and Resale Value",
        "file": CHART_08,
        "objective": "Compare record counts, average price and average resale value across Budget, Mid-range and Premium segments.",
        "observation": f"Budget has {int(segment_stats.loc['Budget', 'records']):,} records, Mid-range {int(segment_stats.loc['Mid-range', 'records']):,} and Premium {int(segment_stats.loc['Premium', 'records']):,}.",
        "evidence": f"Average resale rises from {money(segment_stats.loc['Budget', 'avg_resale'])} in Budget to {money(segment_stats.loc['Premium', 'avg_resale'])} in Premium, while average mileage stays within {segment_stats['avg_mileage'].min():.2f}-{segment_stats['avg_mileage'].max():.2f} km/l.",
        "insight": "Price segments separate resale value strongly but do not separate mileage or fuel characteristics.",
        "recommendation": "Use segment-specific financing, trade-in and positioning; do not assume premium bikes are more efficient.",
    },
    {
        "title": "Geographical Analysis: Records and Average Price by State",
        "file": CHART_09,
        "objective": "Assess state-level record volume and average price differences.",
        "observation": f"{top_state} leads with {state_stats.loc[top_state, 'records']:,} records, while the lowest state has {state_stats['records'].min():,}; average prices range from {money(state_stats['avg_price'].min())} to {money(state_stats['avg_price'].max())}.",
        "evidence": f"The top five states account for {state_stats.head(5)['records'].sum():,} records ({state_stats.head(5)['records'].sum() / total_records * 100:.2f}% of the total), and the average-price spread is only {money(state_stats['avg_price'].max() - state_stats['avg_price'].min())}.",
        "insight": "The dataset is geographically balanced, with no strong state concentration or price premium.",
        "recommendation": "Use top states for initial campaign testing, but allocate budget only after validating actual sales and conversion data.",
    },
    {
        "title": "Brand Performance: Resale Retention and Depreciation",
        "file": CHART_10,
        "objective": "Compare brand-level resale retention and average depreciation.",
        "observation": f"Retention ranges from {brand_stats['retention_pct'].min():.2f}% to {brand_stats['retention_pct'].max():.2f}%, and depreciation ranges from {brand_stats['avg_depreciation_pct'].min():.2f}% to {brand_stats['avg_depreciation_pct'].max():.2f}%.",
        "evidence": f"{highest_retention_brand} has the highest retention at {brand_stats.loc[highest_retention_brand, 'retention_pct']:.2f}%; {lowest_retention_brand} has the lowest at {brand_stats.loc[lowest_retention_brand, 'retention_pct']:.2f}%. The spread is only {brand_stats['retention_pct'].max() - brand_stats['retention_pct'].min():.2f} percentage points.",
        "insight": "Brand retention differences exist but are too small to support strong brand-level conclusions.",
        "recommendation": "Use retention as one weak input in used-bike valuation and monitor it with real transaction data.",
    },
    {
        "title": "Relationship Analysis: Price vs Resale and Age vs Depreciation",
        "file": CHART_11,
        "objective": "Visualise the strong price-resale relationship and test the expected age-depreciation relationship.",
        "observation": f"Price and resale price rise together, while bike age shows no visible pattern with depreciation percentage.",
        "evidence": f"Price-resale r = {r_price_resale:.3f}; bike age-depreciation percentage r = {r_age_dep_pct:.3f}.",
        "insight": "Resale price is closely aligned with price, but age does not explain depreciation in this dataset, which is a data limitation.",
        "recommendation": "Use price and verified comparables for resale valuation; collect longitudinal condition and transaction data to model age effects properly.",
    },
]

for index, item in enumerate(viz_items, start=1):
    add_h2(f"11.{index} {item['title']}")
    add_image(item["file"], f"Figure {index}: {item['title']}")
    add_bullets([
        f"Objective: {item['objective']}",
        f"Key observation: {item['observation']}",
        f"Statistical evidence: {item['evidence']}",
        f"Business insight: {item['insight']}",
        f"Business recommendation: {item['recommendation']}",
    ])

# ---- 12. Key Findings ----
add_h1("12. Key Findings")
add_bullets([
    f"Price is near-symmetric: mean {money2(avg_price)}, median {money2(median_price)}, skewness {price_skew:.3f}.",
    f"Resale price averages {money2(avg_resale)} with moderate right skew ({resale_skew:.3f}) and overall retention of {retention_overall:.2f}%.",
    f"Average depreciation is {avg_dep_pct:.2f}%, with an interquartile range of {stats_df.loc[stats_df['Variable'] == 'Depreciation (%)', 'IQR'].iloc[0]:.2f} percentage points.",
    f"Recorded mileage averages {avg_mileage:.2f} km/l; Electric ({fuel_stats.loc['Electric', 'avg_mileage']:.2f}) and Hybrid ({fuel_stats.loc['Hybrid', 'avg_mileage']:.2f}) are about double Petrol ({fuel_stats.loc['Petrol', 'avg_mileage']:.2f}), subject to unit verification.",
    f"The average bike age is {avg_age:.2f} years, with ages evenly spread from {df['bike_age'].min()} to {df['bike_age'].max()}.",
    f"{highest_price_brand} is the highest-priced brand on average and {lowest_price_brand} the lowest, but the spread is only {money(brand_stats.loc[highest_price_brand, 'avg_price'] - brand_stats.loc[lowest_price_brand, 'avg_price'])}.",
    f"Resale retention varies by less than one percentage point across brands: {brand_stats['retention_pct'].min():.2f}% to {brand_stats['retention_pct'].max():.2f}%.",
    f"{top_state} has the most records ({state_stats.loc[top_state, 'records']:,}), but all ten states fall between {state_stats['records'].min():,} and {state_stats['records'].max():,} records.",
    f"Average price across states ranges only from {money(state_stats['avg_price'].min())} to {money(state_stats['avg_price'].max())}.",
    f"Price segments contain {int(segment_stats.loc['Budget', 'records']):,} Budget, {int(segment_stats.loc['Mid-range', 'records']):,} Mid-range and {int(segment_stats.loc['Premium', 'records']):,} Premium records.",
    f"Mileage is nearly identical across price segments ({segment_stats['avg_mileage'].min():.2f}-{segment_stats['avg_mileage'].max():.2f} km/l), while average resale rises from {money(segment_stats.loc['Budget', 'avg_resale'])} to {money(segment_stats.loc['Premium', 'avg_resale'])}.",
    f"Price and resale price are strongly correlated (r = {r_price_resale:.3f}), partly because depreciation is derived from both.",
    f"Engine capacity and mileage (r = {r_engine_mileage:.3f}) and bike age and depreciation (r = {r_age_dep_pct:.3f}) are effectively uncorrelated.",
    f"No missing values, duplicate records, invalid rows or IQR outliers were found, but the near-uniform category mix and weak expected relationships suggest possible synthetic or simulated data.",
])

# ---- 13. Recommendations ----
add_h1("13. Business Recommendations")
add_p(
    "The recommendations below are proposals, not proven causal actions. Each is linked to evidence and an expected benefit, and each should "
    "be validated with actual sales, cost and customer data before investment."
)
add_h2("13.1 Bike Manufacturers")
add_bullets([
    "Validate and standardise efficiency units, especially for electric and hybrid bikes. Evidence: recorded averages are 80.11 km/l for Electric, 79.50 km/l for Hybrid and 42.24 km/l for Petrol. Expected benefit: credible comparisons, compliant marketing and better total-cost-of-ownership claims.",
    "Differentiate beyond price through features, warranty, service quality and residual-value programmes. Evidence: the brand average-price spread is only about 4.3% and retention varies by less than one percentage point. Expected benefit: reduced price-only competition and stronger brand preference.",
    f"Use resale retention and depreciation as product-quality signals. Evidence: average retention is about {retention_overall:.2f}% and average depreciation is {avg_dep_pct:.2f}%. Expected benefit: better lifecycle value communication and stronger customer loyalty.",
])
add_h2("13.2 Bike Dealers")
add_bullets([
    "Plan inventory around Budget, Mid-range and Premium price bands. Evidence: the three segments contain 2,869, 3,638 and 3,493 records respectively. Expected benefit: a balanced portfolio that covers multiple affordability levels.",
    "Maintain a balanced fuel-type mix. Evidence: Hybrid, Petrol and Electric represent 33.60%, 33.57% and 32.83% of records. Expected benefit: reduced overstock risk and broader customer coverage.",
    "Use price and resale comparables together for used-bike pricing. Evidence: price and resale have r = 0.905. Expected benefit: more consistent valuations and healthier margins.",
])
add_h2("13.3 Marketing Teams")
add_bullets([
    "Use segment-specific messaging: affordability for Budget, value and upgrade for Mid-range, and features and status for Premium. Evidence: segment prices and resale values differ sharply, while mileage is almost flat. Expected benefit: more relevant campaigns and better conversion.",
    "Prioritise initial campaigns in the top five record states, but confirm with actual sales data. Evidence: Punjab (1,051), Maharashtra (1,030), Rajasthan (1,017), Uttar Pradesh (1,003) and Gujarat (1,002) lead, yet the range across all states is narrow. Expected benefit: efficient media testing without overcommitting budget.",
    "Promote electric and hybrid running-cost benefits only after unit verification. Evidence: recorded averages are about 80 km/l versus 42.24 km/l for Petrol. Expected benefit: a credible economy message and reduced reputational risk.",
])
add_h2("13.4 Resale Businesses")
add_bullets([
    f"Use the observed 59-60% retention corridor and {avg_dep_pct:.2f}% average depreciation as initial pricing benchmarks. Evidence: overall retention is {retention_overall:.2f}% and average depreciation is {avg_dep_pct:.2f}%. Expected benefit: disciplined buy/sell pricing.",
    "Treat brand retention differences as weak signals. Evidence: Kawasaki leads at 60.21% and Bajaj trails at 59.25%, a spread of under one percentage point. Expected benefit: avoids overpaying for brand reputation alone.",
    "Combine price, resale and condition checks in valuation workflows. Evidence: price-resale r = 0.905, but age and depreciation are uncorrelated in this dataset. Expected benefit: better risk control and fewer mispriced trades.",
])
add_h2("13.5 Customers")
add_bullets([
    "Compare transaction or on-road prices rather than list price alone. Evidence: average brand prices differ by only about 4.3%. Expected benefit: better negotiation and value capture.",
    "Verify electric/hybrid efficiency units and battery condition before purchase. Evidence: recorded electric/hybrid mileage is about 80 km/l in a km/l field. Expected benefit: avoids misinformed running-cost expectations.",
    f"Plan around total cost of ownership, including depreciation. Evidence: depreciation ranges from {df['depreciation_percentage'].min():.2f}% to {df['depreciation_percentage'].max():.2f}% and resale retention averages about {retention_overall:.2f}%. Expected benefit: more realistic budgeting and resale planning.",
])

# ---- 14. Limitations ----
add_h1("14. Limitations")
add_bullets([
    "No sales date or transaction date exists. Manufacturing year and registration year are not sales dates, and record counts are not sales volume.",
    "No transaction price, discount, dealer margin, cost or profit fields exist. Revenue and profit cannot be calculated from this dataset.",
    "No customer demographics, income, age, occupation or buying-behaviour fields exist. Owner Type indicates ownership sequence (First, Second, Third), not a customer profile.",
    "Electric and hybrid mileage is recorded in km/l, which is not a standard efficiency unit for electric vehicles. Values of 60-100 km/l should be treated as unverified until the measurement definition is confirmed.",
    "The dataset appears unusually balanced and shows near-zero relationships between variables that are normally related, such as engine capacity and mileage, and age and depreciation. This suggests possible synthetic or simulated data.",
    "Correlation does not imply causation. Price and resale are strongly correlated partly because depreciation is arithmetically derived from both.",
    "The price-segment thresholds are analyst-defined and rounded from terciles; different thresholds would change segment sizes and descriptions.",
    "Brand and state differences are very small. Statistical significance testing was not performed, and practical business significance may be limited.",
    "IQR checks found no outliers, but the absence of outliers does not prove that every value is accurate or plausible.",
    "The dataset is cross-sectional; it does not support time-series forecasting, seasonality analysis or causal impact measurement.",
    "Resale price may not reflect actual market transactions, local demand, vehicle condition, service history or negotiation outcomes.",
    "Bike age uses the current year as the reference. Changing the reference date changes the age values and any age-related summaries.",
])

# ---- 15. Future Scope ----
add_h1("15. Future Scope")
add_bullets([
    "Sales forecasting: acquire monthly or quarterly sales, registration and pricing history, then apply ARIMA, Prophet or machine-learning models with external factors such as fuel prices and interest rates.",
    "Bike price prediction: build regression or gradient-boosting models using verified features such as age, condition, engine capacity, brand, location and service history, with proper train/test validation.",
    "Customer segmentation: collect actual customer demographics and behavioural data, then apply RFM analysis, clustering or persona development.",
    "Resale price prediction: use real transaction data, condition scores, ownership history, mileage and regional demand to build a valuation model.",
    "Interactive business intelligence: create Power BI, Tableau or Streamlit dashboards with filters for brand, state, fuel type, segment and price range.",
    "Data-quality programme: confirm the source, measurement units and collection process for electric/hybrid efficiency, prices and resale values.",
    "Marketing measurement: run controlled A/B tests or regional pilots to validate the proposed segment and state-level recommendations.",
    "Longitudinal analysis: track the same models over time to measure depreciation curves, reliability and residual-value trends.",
])

# ---- 16. Conclusion ----
add_h1("16. Conclusion")
add_p(
    f"The Bike Sales India dataset contains {total_records:,} records with an average price of {money2(avg_price)}, average resale of "
    f"{money2(avg_resale)} and average depreciation of {avg_dep_pct:.2f}%. The market is broadly spread across price bands, brands, fuel types "
    "and states. The strongest relationship is between price and resale price, while most other expected relationships are weak in this dataset."
)
add_p(
    "The main business opportunity is to use price-band segmentation, resale-value positioning and verified efficiency messaging to serve "
    "different customer groups. The main constraint is that the dataset does not contain actual sales, customer, cost or profit data and "
    "shows signs of synthetic balance. The recommended next step is to validate these findings with real transaction and customer data "
    "before making major commercial commitments."
)

# ---- 17. Appendix ----
add_h1("17. Appendix - Delivered Files")
add_bullets([
    "advanced_analysis.py - reproducible advanced analysis and report-generation script.",
    "kpi_summary.csv - headline KPIs in machine-readable form.",
    "business_insights.txt - factual findings, assumptions and recommendations.",
    "chart_08_segment_analysis.png - price-segment volume, price and resale chart.",
    "chart_09_state_analysis.png - state-level record and average-price chart.",
    "chart_10_brand_retention.png - brand resale-retention and depreciation chart.",
    "chart_11_price_resale_age_depreciation.png - relationship analysis chart.",
    "bike_sales_analysis_report.pdf - professional PDF report with page numbers and table of contents.",
    "bike_sales_analysis_report.docx - editable Word report with headings, tables, images and page numbers.",
])

print("Report content blocks created:", len(blocks))


# ===========================================================================
# 11. PDF REPORT GENERATION
# ===========================================================================
section("10. GENERATE PDF REPORT")


class ReportDocTemplate(SimpleDocTemplate):
    """SimpleDocTemplate that records Heading 1 entries for the TOC."""

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name == "H1Report":
            self.notify(
                "TOCEntry",
                (0, flowable.getPlainText(), self.page),
            )


def pdf_cover_page(canvas, doc):
    """Draw a corporate cover band but no page number."""
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, A4[1] - 2.2 * cm, A4[0], 2.2 * cm, fill=1, stroke=0)
    canvas.setFillColor(GOLD)
    canvas.rect(0, A4[1] - 2.45 * cm, A4[0], 0.25 * cm, fill=1, stroke=0)
    canvas.setFillColor(ACCENT)
    canvas.rect(2 * cm, 5.0 * cm, 4.5 * cm, 0.18 * cm, fill=1, stroke=0)
    canvas.restoreState()


def pdf_later_pages(canvas, doc):
    """Draw footer title and page number on every page after the cover."""
    canvas.saveState()
    canvas.setStrokeColor(MID_GREY)
    canvas.setLineWidth(0.5)
    canvas.line(2 * cm, 1.55 * cm, A4[0] - 2 * cm, 1.55 * cm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(TEXT_GREY)
    canvas.drawString(2 * cm, 1.1 * cm, "Bike Sales India - Advanced Analytics Report")
    canvas.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"Page {doc.page}")
    canvas.restoreState()


pdf_styles = getSampleStyleSheet()

cover_title_style = ParagraphStyle(
    "CoverTitle",
    parent=pdf_styles["Title"],
    fontName="Helvetica-Bold",
    fontSize=26,
    leading=33,
    textColor=NAVY,
    alignment=TA_CENTER,
    spaceAfter=12,
)
cover_subtitle_style = ParagraphStyle(
    "CoverSubtitle",
    parent=pdf_styles["Normal"],
    fontName="Helvetica",
    fontSize=13,
    leading=19,
    textColor=ACCENT,
    alignment=TA_CENTER,
    spaceAfter=6,
)
cover_small_style = ParagraphStyle(
    "CoverSmall",
    parent=pdf_styles["Normal"],
    fontName="Helvetica",
    fontSize=10,
    leading=15,
    textColor=TEXT_GREY,
    alignment=TA_CENTER,
)
toc_title_style = ParagraphStyle(
    "TOCTitle",
    parent=pdf_styles["Heading1"],
    fontName="Helvetica-Bold",
    fontSize=18,
    leading=22,
    textColor=NAVY,
    spaceAfter=12,
)
h1_report_style = ParagraphStyle(
    "H1Report",
    parent=pdf_styles["Heading1"],
    fontName="Helvetica-Bold",
    fontSize=15,
    leading=19,
    textColor=NAVY,
    spaceBefore=10,
    spaceAfter=4,
)
h2_report_style = ParagraphStyle(
    "H2Report",
    parent=pdf_styles["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=11.5,
    leading=15,
    textColor=ACCENT,
    spaceBefore=11,
    spaceAfter=4,
)
body_pdf_style = ParagraphStyle(
    "BodyPDF",
    parent=pdf_styles["BodyText"],
    fontName="Helvetica",
    fontSize=9.6,
    leading=13.8,
    alignment=TA_JUSTIFY,
    textColor=colors.HexColor("#1A1A1A"),
    spaceAfter=6,
)
bullet_pdf_style = ParagraphStyle(
    "BulletPDF",
    parent=body_pdf_style,
    leftIndent=15,
    bulletIndent=4,
    spaceAfter=3,
)
caption_pdf_style = ParagraphStyle(
    "CaptionPDF",
    parent=pdf_styles["Normal"],
    fontName="Helvetica-Bold",
    fontSize=8.5,
    leading=11,
    textColor=NAVY,
    spaceBefore=4,
    spaceAfter=3,
)
small_pdf_style = ParagraphStyle(
    "SmallPDF",
    parent=pdf_styles["Normal"],
    fontName="Helvetica",
    fontSize=7.8,
    leading=10,
    textColor=TEXT_GREY,
    spaceAfter=8,
)
table_cell_style = ParagraphStyle(
    "TableCell",
    parent=pdf_styles["Normal"],
    fontName="Helvetica",
    fontSize=7.4,
    leading=9.2,
)
table_header_style = ParagraphStyle(
    "TableHeader",
    parent=pdf_styles["Normal"],
    fontName="Helvetica-Bold",
    fontSize=7.4,
    leading=9.2,
    textColor=colors.white,
)


def pdf_paragraph(text, style=body_pdf_style):
    """Escape text before creating a Paragraph."""
    return Paragraph(escape(str(text)), style)


def pdf_table(headers, rows, widths_cm):
    """Create a professionally formatted ReportLab table."""
    data = [[Paragraph(escape(str(h)), table_header_style) for h in headers]]
    for row in rows:
        data.append([Paragraph(escape(str(cell)), table_cell_style) for cell in row])

    table = Table(data, colWidths=[w * cm for w in widths_cm], repeatRows=1)
    table_style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.4),
        ("GRID", (0, 0), (-1, -1), 0.35, MID_GREY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    for row_index in range(1, len(data)):
        if row_index % 2 == 0:
            table_style.append(("BACKGROUND", (0, row_index), (-1, row_index), LIGHT_GREY))
    table.setStyle(TableStyle(table_style))
    return table


def pdf_image(path, max_width=15.8 * cm, max_height=11.8 * cm):
    """Scale an image to fit the report page while preserving its aspect ratio."""
    pixel_width, pixel_height = PILImage.open(path).size
    ratio = pixel_height / pixel_width
    width = max_width
    height = width * ratio
    if height > max_height:
        height = max_height
        width = height / ratio
    return ReportImage(path, width=width, height=height)


pdf_story = []

# Cover page
pdf_story.append(Spacer(1, 2.6 * cm))
pdf_story.append(pdf_paragraph("BIKE SALES INDIA", cover_subtitle_style))
pdf_story.append(Spacer(1, 0.35 * cm))
pdf_story.append(pdf_paragraph("Comprehensive Data Analytics and Business Insights Report", cover_title_style))
pdf_story.append(Spacer(1, 0.3 * cm))
pdf_story.append(pdf_paragraph("A descriptive business analytics study of pricing, resale value, mileage, brand performance, geography and market segmentation", cover_subtitle_style))
pdf_story.append(Spacer(1, 1.2 * cm))
pdf_story.append(HRFlowable(width="60%", thickness=1.1, color=GOLD, spaceBefore=4, spaceAfter=18, hAlign="CENTER"))
pdf_story.append(pdf_paragraph(f"Prepared by: Senior Data Analyst", cover_small_style))
pdf_story.append(pdf_paragraph("Prepared for: Business Leadership and Stakeholders", cover_small_style))
pdf_story.append(pdf_paragraph(f"Report date: {REPORT_DATE}", cover_small_style))
pdf_story.append(pdf_paragraph(f"Dataset: bike_sales_india.csv | Cleaned records: {total_records:,}", cover_small_style))
pdf_story.append(Spacer(1, 1.4 * cm))
pdf_story.append(pdf_paragraph("Version 1.0 | Business use | Source data: cleaned_bike_sales_india.csv", cover_small_style))
pdf_story.append(PageBreak())

# Table of contents
pdf_story.append(pdf_paragraph("Table of Contents", toc_title_style))
pdf_toc = TableOfContents()
pdf_toc.levelStyles = [
    ParagraphStyle(
        name="TOCLevel0",
        fontName="Helvetica",
        fontSize=9.8,
        leading=16,
        textColor=colors.HexColor("#1A1A1A"),
    )
]
pdf_toc.dotsMinLevel = 0
pdf_story.append(pdf_toc)
pdf_story.append(PageBreak())

# Main report blocks
for block_type, content in blocks:
    if block_type == "h1":
        pdf_story.append(pdf_paragraph(content, h1_report_style))
        pdf_story.append(HRFlowable(width="100%", thickness=0.7, color=ACCENT,
                                    spaceBefore=1, spaceAfter=8))
    elif block_type == "h2":
        pdf_story.append(pdf_paragraph(content, h2_report_style))
    elif block_type == "p":
        pdf_story.append(pdf_paragraph(content, body_pdf_style))
    elif block_type == "bullets":
        for item in content:
            pdf_story.append(Paragraph(escape(str(item)), bullet_pdf_style, bulletText="â€¢"))
    elif block_type == "table":
        caption, headers, rows, widths_cm = content
        pdf_story.append(pdf_paragraph(caption, caption_pdf_style))
        pdf_story.append(pdf_table(headers, rows, widths_cm))
        pdf_story.append(Spacer(1, 0.25 * cm))
    elif block_type == "image":
        path, caption = content
        pdf_story.append(pdf_image(path))
        pdf_story.append(pdf_paragraph(caption, small_pdf_style))

pdf_doc = ReportDocTemplate(
    PDI_FILE,
    pagesize=A4,
    rightMargin=2 * cm,
    leftMargin=2 * cm,
    topMargin=2 * cm,
    bottomMargin=2.2 * cm,
    title="Bike Sales India - Comprehensive Data Analytics and Business Insights Report",
    author="Senior Data Analyst",
    subject="Advanced data analytics and business insights report",
    creator="advanced_analysis.py",
)
pdf_doc.multiBuild(pdf_story, onFirstPage=pdf_cover_page, onLaterPages=pdf_later_pages)
print("Saved:", PDI_FILE)


# ===========================================================================
# 12. DOCX REPORT GENERATION
# ===========================================================================
section("11. GENERATE DOCX REPORT")

doc = Document()

# Page setup
section_obj = doc.sections[0]
section_obj.page_width = Cm(21.0)
section_obj.page_height = Cm(29.7)
section_obj.top_margin = Cm(2.0)
section_obj.bottom_margin = Cm(2.0)
section_obj.left_margin = Cm(2.0)
section_obj.right_margin = Cm(2.0)
section_obj.different_first_page_header_footer = True

# Base styles
styles = doc.styles
normal_style = styles["Normal"]
normal_style.font.name = "Calibri"
normal_style.font.size = Pt(10.5)
normal_style.paragraph_format.space_after = Pt(5)
normal_style.paragraph_format.line_spacing = 1.12

for style_name in ["Heading 1", "Heading 2", "Title"]:
    style = styles[style_name]
    style.font.name = "Calibri"

styles["Heading 1"].font.size = Pt(16)
styles["Heading 1"].font.bold = True
styles["Heading 1"].font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
styles["Heading 1"].paragraph_format.space_before = Pt(14)
styles["Heading 1"].paragraph_format.space_after = Pt(6)

styles["Heading 2"].font.size = Pt(12.5)
styles["Heading 2"].font.bold = True
styles["Heading 2"].font.color.rgb = RGBColor(0x2E, 0x86, 0xAB)
styles["Heading 2"].paragraph_format.space_before = Pt(10)
styles["Heading 2"].paragraph_format.space_after = Pt(4)


def docx_shade_cell(cell, fill_color):
    """Apply background shading to a DOCX table cell."""
    tc_properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill_color)
    tc_properties.append(shading)


def docx_set_cell_text(cell, text, bold=False, color=None, size=8.5):
    """Write formatted text into a DOCX table cell."""
    cell.text = ""
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(str(text))
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = "Calibri"
    if color is not None:
        run.font.color.rgb = color


def docx_add_rule(doc):
    """Add a horizontal rule under a paragraph."""
    paragraph = doc.add_paragraph()
    p_properties = paragraph._p.get_or_add_pPr()
    p_border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "2E86AB")
    p_border.append(bottom)
    p_properties.append(p_border)


def docx_add_table(caption, headers, rows):
    """Add a formatted table with header shading and a caption."""
    caption_paragraph = doc.add_paragraph()
    caption_run = caption_paragraph.add_run(caption)
    caption_run.bold = True
    caption_run.font.size = Pt(9)
    caption_run.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
    caption_paragraph.paragraph_format.space_before = Pt(6)
    caption_paragraph.paragraph_format.space_after = Pt(3)

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True

    header_cells = table.rows[0].cells
    for index, header in enumerate(headers):
        docx_shade_cell(header_cells[index], "1F3864")
        docx_set_cell_text(header_cells[index], header, bold=True,
                           color=RGBColor(0xFF, 0xFF, 0xFF), size=8)
        header_cells[index].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    for row_index, row in enumerate(rows):
        cells = table.add_row().cells
        for index, value in enumerate(row):
            docx_set_cell_text(cells[index], value, size=8)
            cells[index].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
            if row_index % 2 == 1:
                docx_shade_cell(cells[index], "F2F5F9")

    doc.add_paragraph()
    return table


def docx_add_image(path, caption):
    """Insert a centred image with a caption."""
    doc.add_picture(path, width=Inches(6.1))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_paragraph = doc.add_paragraph()
    caption_run = caption_paragraph.add_run(caption)
    caption_run.italic = True
    caption_run.font.size = Pt(8)
    caption_run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


def docx_add_toc(doc):
    """Insert a Word TOC field that updates when the document is opened."""
    paragraph = doc.add_paragraph()
    run = paragraph.add_run()

    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = 'TOC \\o "1-1" \\h \\z \\u'
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "Table of contents will populate when fields are updated."
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")

    run._r.append(begin)
    run._r.append(instruction)
    run._r.append(separate)
    run._r.append(placeholder)
    run._r.append(end)

    note = doc.add_paragraph()
    note_run = note.add_run("If the page numbers are not visible, right-click the table of contents and select Update Field.")
    note_run.italic = True
    note_run.font.size = Pt(8)
    note_run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    # Ask Word to update fields automatically when the file opens
    settings_element = doc.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings_element.append(update_fields)


def docx_add_page_number_footer(section):
    """Add 'Page X of Y' to the main footer."""
    footer = section.footer
    paragraph = footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.text = ""

    run = paragraph.add_run("Page ")
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instruction)
    run._r.append(end)

    run = paragraph.add_run(" of ")
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = "NUMPAGES"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instruction)
    run._r.append(end)


def docx_add_header(section):
    """Add a small report title to the main header."""
    header = section.header
    paragraph = header.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Bike Sales India - Advanced Analytics Report")
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    run.italic = True


docx_add_page_number_footer(section_obj)
docx_add_header(section_obj)

# Cover page
doc.add_paragraph()
doc.add_paragraph()
title_paragraph = doc.add_paragraph()
title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
title_run = title_paragraph.add_run("BIKE SALES INDIA")
title_run.bold = True
title_run.font.size = Pt(16)
title_run.font.color.rgb = RGBColor(0x2E, 0x86, 0xAB)

main_title_paragraph = doc.add_paragraph()
main_title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
main_title_run = main_title_paragraph.add_run(
    "Comprehensive Data Analytics and Business Insights Report"
)
main_title_run.bold = True
main_title_run.font.size = Pt(26)
main_title_run.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)

subtitle_paragraph = doc.add_paragraph()
subtitle_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle_run = subtitle_paragraph.add_run(
    "A descriptive business analytics study of pricing, resale value, mileage, brand performance, geography and market segmentation"
)
subtitle_run.font.size = Pt(12)
subtitle_run.font.color.rgb = RGBColor(0x2E, 0x86, 0xAB)

docx_add_rule(doc)

for line in [
    "Prepared by: Senior Data Analyst",
    "Prepared for: Business Leadership and Stakeholders",
    f"Report date: {REPORT_DATE}",
    f"Dataset: bike_sales_india.csv | Cleaned records: {total_records:,}",
    "Version 1.0 | Business use | Source data: cleaned_bike_sales_india.csv",
]:
    cover_paragraph = doc.add_paragraph()
    cover_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cover_run = cover_paragraph.add_run(line)
    cover_run.font.size = Pt(10)
    cover_run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

doc.add_page_break()

# Table of contents
toc_heading = doc.add_paragraph()
toc_heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
toc_run = toc_heading.add_run("Table of Contents")
toc_run.bold = True
toc_run.font.size = Pt(18)
toc_run.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
docx_add_toc(doc)
doc.add_page_break()

# Main report blocks
for block_type, content in blocks:
    if block_type == "h1":
        doc.add_heading(content, level=1)
        docx_add_rule(doc)
    elif block_type == "h2":
        doc.add_heading(content, level=2)
    elif block_type == "p":
        paragraph = doc.add_paragraph(content)
        paragraph.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    elif block_type == "bullets":
        for item in content:
            paragraph = doc.add_paragraph(item, style="List Bullet")
            paragraph.paragraph_format.space_after = Pt(2)
    elif block_type == "table":
        caption, headers, rows, widths_cm = content
        docx_add_table(caption, headers, rows)
    elif block_type == "image":
        path, caption = content
        docx_add_image(path, caption)

# Document properties
doc.core_properties.title = REPORT_TITLE
doc.core_properties.author = "Senior Data Analyst"
doc.core_properties.subject = "Advanced data analytics and business insights report"
doc.core_properties.comments = "Generated by advanced_analysis.py"

doc.save(DOCX_FILE)
print("Saved:", DOCX_FILE)


# ===========================================================================
# 13. VERIFICATION
# ===========================================================================
section("12. VERIFY OUTPUTS")

required_files = [
    KPI_FILE,
    INSIGHTS_FILE,
    PDI_FILE,
    DOCX_FILE,
    CHART_08,
    CHART_09,
    CHART_10,
    CHART_11,
]

for file_path in required_files:
    exists = os.path.exists(file_path)
    size_kb = os.path.getsize(file_path) / 1024 if exists else 0
    print(f"{'OK' if exists else 'MISSING':8s} {os.path.basename(file_path):55s} {size_kb:10,.1f} KB")
    assert exists, f"Missing output file: {file_path}"
    assert size_kb > 0.1, f"Output file is too small: {file_path}"

# Reopen the DOCX to confirm structure
check_doc = Document(DOCX_FILE)
print("\nDOCX verification:")
print("Paragraphs:", len(check_doc.paragraphs))
print("Tables    :", len(check_doc.tables))
print("Images    :", len(check_doc.inline_shapes))

assert len(check_doc.tables) >= 8, "Expected at least eight tables in the DOCX report."
assert len(check_doc.inline_shapes) >= 11, "Expected eleven chart images in the DOCX report."

# Recheck key totals
assert int(segment_stats["records"].sum()) == total_records, "Segment counts do not add up."
assert len(factual_insights) >= 10, "Business insights file must contain at least 10 insights."

print("\nVerification summary:")
print("Total records       :", f"{total_records:,}")
print("Average price       :", money2(avg_price))
print("Average resale      :", money2(avg_resale))
print("Average mileage     :", f"{avg_mileage:.2f} km/l")
print("Average depreciation:", pct(avg_dep_pct))
print("Price-resale r      :", f"{r_price_resale:.3f}")
print("\nAdvanced analysis and report generation completed successfully.")


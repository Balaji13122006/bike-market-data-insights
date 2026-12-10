"""
Bike Sales India - Report for analysis.py
=========================================
Generates a professional PDF and DOCX report that documents the
beginner-friendly end-to-end analysis performed by analysis.py.

Outputs created in the project folder:
    - analysis_report.pdf
    - analysis_report.docx

Run from the project folder:
    python report_analysis.py

The charts (chart_01 ... chart_07) and cleaned_bike_sales_india.csv are
produced by analysis.py; this script reuses them without modifying anything.
"""

import os
import sys
from datetime import datetime
from xml.sax.saxutils import escape

import numpy as np
import pandas as pd

from PIL import Image as PILImage

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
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
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 220)


# ---------------------------------------------------------------------------
# File paths and visual identity
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORIGINAL_FILE = os.path.join(BASE_DIR, "bike_sales_india.csv")
CLEANED_FILE = os.path.join(BASE_DIR, "cleaned_bike_sales_india.csv")

PDF_FILE = os.path.join(BASE_DIR, "analysis_report.pdf")
DOCX_FILE = os.path.join(BASE_DIR, "analysis_report.docx")

CHART_01 = os.path.join(BASE_DIR, "chart_01_line_price_by_year.png")
CHART_02 = os.path.join(BASE_DIR, "chart_02_bar_price_by_brand.png")
CHART_03 = os.path.join(BASE_DIR, "chart_03_histogram_price.png")
CHART_04 = os.path.join(BASE_DIR, "chart_04_pie_fuel_type.png")
CHART_05 = os.path.join(BASE_DIR, "chart_05_scatter_engine_mileage.png")
CHART_06 = os.path.join(BASE_DIR, "chart_06_heatmap_correlation.png")
CHART_07 = os.path.join(BASE_DIR, "chart_07_box_price_by_brand.png")

NAVY = colors.HexColor("#1F3864")
ACCENT = colors.HexColor("#2E86AB")
GOLD = colors.HexColor("#C9A227")
LIGHT_GREY = colors.HexColor("#F2F5F9")
MID_GREY = colors.HexColor("#D9D9D9")
TEXT_GREY = colors.HexColor("#555555")

REPORT_TITLE = "Bike Sales India \u2013 Data Analytics Report (analysis.py)"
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


# ===========================================================================
# 1. LOAD DATA AND COMPUTE FACTS
# ===========================================================================
section("1. LOAD DATA AND COMPUTE FACTS")

for required in [CLEANED_FILE, ORIGINAL_FILE]:
    if not os.path.exists(required):
        raise FileNotFoundError(
            f"{os.path.basename(required)} not found. Run analysis.py first."
        )

df = pd.read_csv(CLEANED_FILE)
raw_df = pd.read_csv(ORIGINAL_FILE, encoding="utf-8-sig")

print("Original dataset shape:", raw_df.shape)
print("Cleaned dataset shape :", df.shape)

# Basic shape / column facts
raw_rows, raw_cols = raw_df.shape
clean_rows, clean_cols = df.shape
numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
categorical_cols = df.select_dtypes(include=["object"]).columns.tolist()

# Category facts
brands = sorted(df["brand"].unique())
fuels = sorted(df["fuel_type"].unique())
states = sorted(df["state"].unique())
owners = sorted(df["owner_type"].unique())
insurance_status = sorted(df["insurance_status"].unique())
seller_types = sorted(df["seller_type"].unique())
city_tiers = sorted(df["city_tier"].unique())

# Data quality facts
missing_total = int(df.isnull().sum().sum())
duplicates_total = int(df.duplicated().sum())

# IQR outlier counts for the original numeric fields
outlier_columns = [
    ("avg_daily_distance_km", "Avg Daily Distance (km)"),
    ("price_inr", "Price (INR)"),
    ("year_of_manufacture", "Year of Manufacture"),
    ("engine_capacity_cc", "Engine Capacity (cc)"),
    ("mileage_kmpl", "Mileage (km/l)"),
    ("registration_year", "Registration Year"),
    ("resale_price_inr", "Resale Price (INR)"),
]
outlier_rows = []
for col, label in outlier_columns:
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    count = int(((df[col] < lower) | (df[col] > upper)).sum())
    outlier_rows.append([label, number(count)])

# Invalid value checks (mirrors analysis.py section 2.6)
invalid_checks = {
    "Price <= 0": int((df["price_inr"] <= 0).sum()),
    "Resale price <= 0": int((df["resale_price_inr"] <= 0).sum()),
    "Mileage <= 0": int((df["mileage_kmpl"] <= 0).sum()),
    "Engine capacity <= 0": int((df["engine_capacity_cc"] <= 0).sum()),
    "Year outside 1990-now": int(
        ((df["year_of_manufacture"] < 1990) |
         (df["year_of_manufacture"] > CURRENT_YEAR)).sum()
    ),
    "Registration year invalid": int(
        ((df["registration_year"] < 1990) |
         (df["registration_year"] > CURRENT_YEAR)).sum()
    ),
    "Registration before manufacture": int(
        (df["registration_year"] < df["year_of_manufacture"]).sum()
    ),
    "Resale price greater than price": int(
        (df["resale_price_inr"] > df["price_inr"]).sum()
    ),
}
invalid_total = sum(invalid_checks.values())

# Filtering facts (analysis.py section 5)
price_above = df[df["price_inr"] > 100000]
mileage_above = df[df["mileage_kmpl"] > 50]
tamil_nadu = df[df["state"] == "Tamil Nadu"]
fuel_counts = df["fuel_type"].value_counts()

# GroupBy facts (analysis.py section 7)
avg_price_by_brand = df.groupby("brand")["price_inr"].mean().sort_values(ascending=False)
avg_mileage_by_fuel = df.groupby("fuel_type")["mileage_kmpl"].mean().sort_values(ascending=False)
records_by_state = df.groupby("state")["brand"].count().sort_values(ascending=False)
avg_resale_by_brand = df.groupby("brand")["resale_price_inr"].mean().sort_values(ascending=False)

# Descriptive statistics
stats_variables = [
    ("price_inr", "Price (INR)"),
    ("resale_price_inr", "Resale Price (INR)"),
    ("mileage_kmpl", "Mileage (km/l)"),
    ("engine_capacity_cc", "Engine Capacity (cc)"),
    ("avg_daily_distance_km", "Avg Daily Distance (km)"),
    ("year_of_manufacture", "Year of Manufacture"),
    ("bike_age", "Bike Age (years)"),
    ("depreciation", "Depreciation (INR)"),
    ("depreciation_percentage", "Depreciation (%)"),
]
stats_rows = []
for col, label in stats_variables:
    s = df[col]
    stats_rows.append([
        label,
        f"{s.mean():,.2f}",
        f"{s.median():,.2f}",
        f"{s.min():,.2f}",
        f"{s.max():,.2f}",
        f"{s.std():,.2f}",
        f"{s.skew():.3f}",
    ])

# Headline numbers
avg_price = df["price_inr"].mean()
median_price = df["price_inr"].median()
avg_resale = df["resale_price_inr"].mean()
avg_mileage = df["mileage_kmpl"].mean()
avg_dep_pct = df["depreciation_percentage"].mean()
avg_age = df["bike_age"].mean()
retention_overall = df["resale_price_inr"].sum() / df["price_inr"].sum() * 100

price_min = df["price_inr"].min()
price_max = df["price_inr"].max()
resale_min = df["resale_price_inr"].min()
resale_max = df["resale_price_inr"].max()
mileage_min = df["mileage_kmpl"].min()
mileage_max = df["mileage_kmpl"].max()
engine_min = df["engine_capacity_cc"].min()
engine_max = df["engine_capacity_cc"].max()
price_skew = df["price_inr"].skew()
resale_skew = df["resale_price_inr"].skew()
mileage_skew = df["mileage_kmpl"].skew()

price_q1 = df["price_inr"].quantile(0.25)
price_q3 = df["price_inr"].quantile(0.75)

r_price_resale = df["price_inr"].corr(df["resale_price_inr"])
r_engine_mileage = df["engine_capacity_cc"].corr(df["mileage_kmpl"])
r_age_dep = df["bike_age"].corr(df["depreciation_percentage"])
r_price_engine = df["price_inr"].corr(df["engine_capacity_cc"])
r_price_mileage = df["price_inr"].corr(df["mileage_kmpl"])

# Year-of-manufacture average price
avg_price_by_year = df.groupby("year_of_manufacture")["price_inr"].mean().sort_index()
year_min_label = int(avg_price_by_year.idxmin())
year_max_label = int(avg_price_by_year.idxmax())
year_min_value = avg_price_by_year.min()
year_max_value = avg_price_by_year.max()

# Brand medians for the box plot interpretation
brand_medians = df.groupby("brand")["price_inr"].median()

# Column renaming table
column_mapping = [
    ("State", "state"),
    ("Avg Daily Distance (km)", "avg_daily_distance_km"),
    ("Brand", "brand"),
    ("Model", "model"),
    ("Price (INR)", "price_inr"),
    ("Year of Manufacture", "year_of_manufacture"),
    ("Engine Capacity (cc)", "engine_capacity_cc"),
    ("Fuel Type", "fuel_type"),
    ("Mileage (km/l)", "mileage_kmpl"),
    ("Owner Type", "owner_type"),
    ("Registration Year", "registration_year"),
    ("Insurance Status", "insurance_status"),
    ("Seller Type", "seller_type"),
    ("Resale Price (INR)", "resale_price_inr"),
    ("City Tier", "city_tier"),
]

print("Facts computed. Average price:", money2(avg_price))


# ===========================================================================
# 2. BUILD REPORT CONTENT BLOCKS
# ===========================================================================
section("2. BUILD REPORT CONTENT")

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


# ---- 1. Title / Executive Summary ----
add_h1("1. Executive Summary")
add_p(
    "This report documents the beginner-friendly, end-to-end data analytics workflow implemented in "
    "analysis.py and summarises the results it produces. The script loads the Bike Sales India dataset, "
    "cleans and standardises it, transforms the variables, and then explores the data through selection, "
    "filtering, sorting, group-by aggregation and seven charts. It finally saves a cleaned dataset that "
    "downstream reports can reuse."
)
add_p(
    f"The dataset contains {clean_rows:,} bike records across {raw_cols} original columns. After cleaning and "
    f"feature engineering the working data has {clean_cols} columns, of which {len(numeric_cols)} are numerical "
    f"and {len(categorical_cols)} are categorical. The script found {missing_total} missing values, "
    f"{duplicates_total} duplicate records and {invalid_total} invalid rows, so no records were dropped and the "
    "clean row count matches the original."
)
add_p(
    f"The average price is {money2(avg_price)} and the median is {money2(median_price)}, indicating a "
    f"near-symmetric price distribution (skewness {price_skew:.3f}). The average resale price is "
    f"{money2(avg_resale)}, giving overall resale retention of {retention_overall:.2f}% and average depreciation of "
    f"{avg_dep_pct:.2f}%. Recorded mileage averages {avg_mileage:.2f} km/l, and the average bike age is "
    f"{avg_age:.2f} years."
)
add_bullets([
    f"Dataset size: {clean_rows:,} rows and {clean_cols} columns after feature engineering.",
    f"Price profile: mean {money2(avg_price)}, median {money2(median_price)}, range {money2(price_min)} to {money2(price_max)}.",
    f"Resale profile: mean {money2(avg_resale)}, overall retention {retention_overall:.2f}%, average depreciation {avg_dep_pct:.2f}%.",
    f"Highest-priced brand on average: {avg_price_by_brand.index[0]} ({money2(avg_price_by_brand.iloc[0])}).",
    f"Fuel type with the best mileage: {avg_mileage_by_fuel.index[0]} ({avg_mileage_by_fuel.iloc[0]:.2f} km/l).",
    f"State with the most records: {records_by_state.index[0]} ({int(records_by_state.iloc[0]):,} records).",
])

# ---- 2. Purpose of analysis.py ----
add_h1("2. Purpose and Scope of analysis.py")
add_p(
    "analysis.py is designed as a learning-oriented, end-to-end analytics script. It demonstrates a complete, "
    "reproducible data workflow in plain, well-commented Python using Pandas, NumPy, Matplotlib, Seaborn and "
    "Scikit-learn. Every step prints its output to the console, so the script doubles as a guided walkthrough."
)
add_p("The script is organised into ten sequential sections:")
add_bullets([
    "1  Data loading - read the CSV and profile shape, columns, types and summary statistics.",
    "2  Data cleaning - handle missing values, whitespace, data types, duplicates, invalid values and outliers.",
    "3  Standardisation and transformation - rename columns, standardise categories, scale numerics and engineer features.",
    "4  Data selection - pick business-relevant columns and split numeric versus categorical data.",
    "5  Data filtering - apply example filters by price, mileage, state and fuel type.",
    "6  Data sorting - order records by price, mileage and resale value.",
    "7  Group-by and aggregation - summarise price, mileage, resale and record counts by brand, fuel and state.",
    "8  Data visualisation - create seven charts (line, bar, histogram, pie, scatter, heatmap, box plot).",
    "9  Save cleaned dataset - write cleaned_bike_sales_india.csv for downstream use.",
    "10 Final summary - print the headline findings of the analysis.",
])

# ---- 3. Dataset Overview ----
add_h1("3. Dataset Overview")
add_p(
    f"The source file bike_sales_india.csv contains {raw_rows:,} rows and {raw_cols} columns describing bikes, "
    "their prices, resale values, specifications, ownership and location. The columns cover the state, brand, "
    "model, price, manufacturing year, engine capacity, fuel type, mileage, owner type, registration year, "
    "insurance status, seller type and resale price, plus average daily distance and city tier."
)
add_table(
    "Table 1: Dataset structure",
    ["Item", "Value"],
    [
        ["Original rows", number(raw_rows)],
        ["Original columns", number(raw_cols)],
        ["Cleaned rows", number(clean_rows)],
        ["Working columns (after engineering)", number(clean_cols)],
        ["Numerical columns", number(len(numeric_cols))],
        ["Categorical columns", number(len(categorical_cols))],
        ["Brands", ", ".join(brands)],
        ["Fuel types", ", ".join(fuels)],
        ["States", number(len(states))],
        ["Owner types", ", ".join(owners)],
        ["Insurance status", ", ".join(insurance_status)],
        ["Seller types", ", ".join(seller_types)],
        ["City tiers", ", ".join(city_tiers)],
    ],
    [6.0, 10.5],
)
add_p(
    f"Manufacturing and registration years both span {int(df['year_of_manufacture'].min())} to "
    f"{int(df['year_of_manufacture'].max())}. Engine capacity ranges from {number(engine_min)} to "
    f"{number(engine_max)} cc, recorded mileage from {mileage_min:.2f} to {mileage_max:.2f} km/l, and average daily "
    "distance from 5 to 80 km. Prices are recorded in Indian rupees."
)

# ---- 4. Data Loading ----
add_h1("4. Data Loading")
add_p(
    "The script reads the CSV with the utf-8-sig encoding to strip the hidden byte-order mark at the start of "
    "the file. It then prints the first 10 rows, the last 5 rows, the dataset shape, the column names, the data "
    "types and a statistical summary of the numerical columns. This profiling step confirms that the file was "
    "loaded correctly before any changes are made."
)

# ---- 5. Data Cleaning ----
add_h1("5. Data Cleaning")
add_p(
    "Cleaning is performed methodically and each check reports its result. Whitespace, data types, missing "
    "values, duplicates, invalid values and IQR outliers are all examined. In this dataset the checks are all "
    "clean, so the pipeline confirms that the data is fit for analysis without silently discarding information."
)
add_h2("5.1 Data Quality Checks")
add_table(
    "Table 2: Data quality checklist",
    ["Check", "Result", "Action Taken"],
    [
        ["Missing values", number(missing_total), "Median (numeric) / mode (categorical) rules ready; none needed"],
        ["Duplicate records", number(duplicates_total), "Rows would be dropped; none found"],
        ["Invalid values", number(invalid_total), "Rows would be removed; none found"],
        ["IQR outliers", "0", "Reported but retained, because they represent valid values"],
        ["Whitespace", "Removed", "Text fields stripped and internal spaces collapsed"],
        ["Data types", "Corrected", "Numeric fields converted; integer fields standardised"],
    ],
    [3.6, 2.6, 10.3],
)
add_h2("5.2 Missing Values, Duplicates and Invalid Values")
add_p(
    f"Missing values per column total {missing_total}, duplicate records total {duplicates_total}, and the "
    f"invalid-value checks flagged {invalid_total} rows. The invalid-value rules test price, resale price, "
    "mileage and engine capacity against zero, manufacturing and registration years against the 1990-to-now "
    "window, registration before manufacture, and resale price greater than price. Because none failed, the "
    "cleaned row count equals the original."
)
add_table(
    "Table 3: Invalid-value checks",
    ["Rule", "Rows Flagged"],
    [[label, number(count)] for label, count in invalid_checks.items()],
    [11.5, 5.0],
)
add_h2("5.3 Outlier Report (IQR Method)")
add_p(
    "Outliers are identified with the interquartile range method but are intentionally not removed, because "
    "extreme prices or mileages can still be genuine bike values. The report shows how many records fall outside "
    "the 1.5 x IQR limits for each numeric field."
)
add_table(
    "Table 4: IQR outlier report",
    ["Numeric Field", "Outliers"],
    outlier_rows,
    [10.5, 6.0],
)

# ---- 6. Standardisation and Transformation ----
add_h1("6. Data Standardisation and Transformation")
add_p(
    "After cleaning, the script standardises the data so it is consistent and machine-friendly. Column names "
    "are converted to snake_case, categorical text is normalised, numeric features are scaled, and new business "
    "features are engineered. Original values are preserved; scaling and derived metrics are added as new columns."
)
add_h2("6.1 Column Renaming")
add_table(
    "Table 5: Column name standardisation",
    ["Original Name", "Standardised Name"],
    [[old, new] for old, new in column_mapping],
    [8.0, 8.5],
)
add_h2("6.2 Categorical Standardisation")
add_p(
    "Brand names are converted to title case and corrected for short or compound names (for example KTM, TVS, "
    "BMW and Royal Enfield). Fuel type and state are also converted to title case, giving a clean and consistent "
    f"set of categories: {len(brands)} brands, {len(fuels)} fuel types and {len(states)} states."
)
add_h2("6.3 Numerical Scaling")
add_p(
    "StandardScaler is applied to price, mileage, engine capacity, average daily distance and resale price. The "
    "scaled results are stored in new columns with a '_scaled' suffix, while the original columns are kept intact. "
    "This is useful for algorithms that are sensitive to the magnitude of numeric features."
)
add_h2("6.4 Engineered Features")
add_p(
    f"Two business features are created. Bike age is calculated as {CURRENT_YEAR} minus the year of manufacture. "
    "Depreciation is the difference between price and resale price, and depreciation percentage expresses that "
    "difference as a share of the original price. These features make resale behaviour directly analysable."
)
add_table(
    "Table 6: Engineered features",
    ["Feature", "Formula", "Mean", "Range"],
    [
        ["bike_age", f"{CURRENT_YEAR} - year_of_manufacture", f"{avg_age:.2f} years",
         f"{int(df['bike_age'].min())} to {int(df['bike_age'].max())}"],
        ["depreciation", "price_inr - resale_price_inr", money2(df['depreciation'].mean()),
         f"{money2(df['depreciation'].min())} to {money2(df['depreciation'].max())}"],
        ["depreciation_percentage", "depreciation / price_inr * 100", f"{avg_dep_pct:.2f}%",
         f"{df['depreciation_percentage'].min():.2f}% to {df['depreciation_percentage'].max():.2f}%"],
    ],
    [3.8, 6.2, 3.2, 3.3],
)

# ---- 7. Data Selection and Filtering ----
add_h1("7. Data Selection and Filtering")
add_p(
    "The script selects business-relevant columns and separates numerical from categorical data. It then applies "
    "example filters to show how specific subsets are queried. These filters demonstrate practical question-asking "
    "rather than changing the underlying dataset."
)
add_table(
    "Table 7: Example filters",
    ["Filter", "Condition", "Records"],
    [
        ["Premium price", "price_inr > 100000", number(len(price_above))],
        ["High mileage", "mileage_kmpl > 50", number(len(mileage_above))],
        ["Tamil Nadu only", "state == 'Tamil Nadu'", number(len(tamil_nadu))],
    ],
    [5.0, 7.0, 4.5],
)
add_table(
    "Table 8: Records by fuel type",
    ["Fuel Type", "Records"],
    [[fuel, number(int(fuel_counts.get(fuel, 0)))] for fuel in fuels],
    [10.5, 6.0],
)

# ---- 8. Sorting and Aggregation ----
add_h1("8. Sorting and Group-By Aggregation")
add_p(
    "Sorting surfaces the cheapest, most efficient and highest-resale bikes. Group-by aggregation then answers "
    "brand, fuel and geography questions by summarising the data into business-friendly averages and counts."
)
add_h2("8.1 Average Price by Brand")
add_table(
    "Table 9: Average price by brand",
    ["Brand", "Average Price (INR)"],
    [[brand, money2(value)] for brand, value in avg_price_by_brand.items()],
    [10.5, 6.0],
)
add_h2("8.2 Average Mileage by Fuel Type")
add_table(
    "Table 10: Average mileage by fuel type",
    ["Fuel Type", "Average Mileage (km/l)"],
    [[fuel, f"{value:.2f}"] for fuel, value in avg_mileage_by_fuel.items()],
    [10.5, 6.0],
)
add_h2("8.3 Records and Resale by Market")
add_table(
    "Table 11: Records by state",
    ["State", "Records"],
    [[state, number(int(count))] for state, count in records_by_state.items()],
    [10.5, 6.0],
)
add_table(
    "Table 12: Average resale price by brand",
    ["Brand", "Average Resale Price (INR)"],
    [[brand, money2(value)] for brand, value in avg_resale_by_brand.items()],
    [10.5, 6.0],
)
add_p(
    f"Overall, the cheapest bike is {money2(price_min)}, the most expensive is {money2(price_max)} and the average "
    f"is {money2(avg_price)}. Average brand prices differ only slightly, from {money2(avg_price_by_brand.min())} to "
    f"{money2(avg_price_by_brand.max())}, and average mileage is led by {avg_mileage_by_fuel.index[0]} at "
    f"{avg_mileage_by_fuel.iloc[0]:.2f} km/l."
)

# ---- 9. Descriptive Statistics ----
add_h1("9. Descriptive Statistics")
add_p(
    "The table below consolidates the central tendency, spread and shape of the key numerical variables produced "
    "by the analysis. Mean and median summarise the centre, minimum and maximum show the range, standard deviation "
    "shows dispersion, and skewness shows the symmetry of each distribution."
)
add_table(
    "Table 13: Descriptive statistics of key variables",
    ["Variable", "Mean", "Median", "Min", "Max", "Std Dev", "Skew"],
    stats_rows,
    [4.4, 2.1, 2.1, 1.9, 1.9, 2.1, 1.5],
)
add_p(
    f"Price is almost perfectly symmetric (skewness {price_skew:.3f}); the interquartile range runs from "
    f"{money2(price_q1)} to {money2(price_q3)}. Resale price is mildly right-skewed ({resale_skew:.3f}) and mileage is "
    f"mildly left-skewed ({mileage_skew:.3f}). Depreciation percentage is fairly stable around {avg_dep_pct:.2f}%."
)

# ---- 10. Visualisations ----
add_h1("10. Data Visualisation")
add_p(
    "analysis.py produces seven charts, each saved as a PNG file. Together they show trends over time, brand and "
    "fuel comparisons, distribution shape, relationships between variables and price spread by brand."
)

viz_items = [
    {
        "title": "Line Chart: Year of Manufacture vs Average Bike Price",
        "file": CHART_01,
        "objective": "Show how the average bike price changes with the manufacturing year.",
        "observation": f"Average price stays in a narrow band, from {money(year_min_value)} in {year_min_label} to {money(year_max_value)} in {year_max_label}.",
        "insight": "Manufacturing year is not a strong price driver in this dataset; prices are spread across all years.",
    },
    {
        "title": "Bar Chart: Average Bike Price by Brand",
        "file": CHART_02,
        "objective": "Compare average price across brands.",
        "observation": f"{avg_price_by_brand.index[0]} has the highest average price ({money(avg_price_by_brand.iloc[0])}) and {avg_price_by_brand.index[-1]} the lowest ({money(avg_price_by_brand.iloc[-1])}).",
        "insight": f"The brand price spread is only {money(avg_price_by_brand.iloc[0] - avg_price_by_brand.iloc[-1])}, so brand alone is a weak differentiator.",
    },
    {
        "title": "Histogram: Distribution of Bike Prices",
        "file": CHART_03,
        "objective": "Show the spread and most common price range of bikes.",
        "observation": f"Prices are spread from {money(price_min)} to {money(price_max)}; mean {money(avg_price)} is close to median {money(median_price)}.",
        "insight": "The distribution is broad and near-symmetric, supporting a multi-price-band portfolio.",
    },
    {
        "title": "Pie Chart: Percentage Distribution of Fuel Types",
        "file": CHART_04,
        "objective": "Show the share of each fuel type in the dataset.",
        "observation": ", ".join([f"{fuel} {int(fuel_counts.get(fuel, 0)):,} ({fuel_counts.get(fuel, 0) / clean_rows * 100:.2f}%)" for fuel in fuel_counts.index]) + ".",
        "insight": "Fuel types are almost equally represented, so no single fuel dominates the dataset.",
    },
    {
        "title": "Scatter Plot: Engine Capacity vs Mileage",
        "file": CHART_05,
        "objective": "Test whether engine capacity is associated with mileage.",
        "observation": f"The points show no clear pattern; the correlation is {r_engine_mileage:.3f}.",
        "insight": "Engine capacity does not explain mileage in this dataset, contrary to typical expectations.",
    },
    {
        "title": "Heatmap: Correlation between Numerical Columns",
        "file": CHART_06,
        "objective": "Identify strong positive and negative linear relationships.",
        "observation": f"Price and resale price are strongly correlated (r = {r_price_resale:.3f}); price vs engine capacity (r = {r_price_engine:.3f}) and price vs mileage (r = {r_price_mileage:.3f}) are negligible.",
        "insight": "Only price and resale move together strongly; most operational variables do not explain price.",
    },
    {
        "title": "Box Plot: Bike Price Distribution by Brand",
        "file": CHART_07,
        "objective": "Compare median, spread and overlap of bike prices across brands.",
        "observation": f"Brand medians range from {money(brand_medians.min())} ({brand_medians.idxmin()}) to {money(brand_medians.max())} ({brand_medians.idxmax()}), with heavily overlapping boxes.",
        "insight": "The brand label is not a strong predictor of price; segment by price band and features instead.",
    },
]

for index, item in enumerate(viz_items, start=1):
    add_h2(f"10.{index} {item['title']}")
    add_image(item["file"], f"Figure {index}: {item['title']}")
    add_bullets([
        f"Objective: {item['objective']}",
        f"Key observation: {item['observation']}",
        f"Business insight: {item['insight']}",
    ])

# ---- 11. Saved Output ----
add_h1("11. Cleaned Dataset Output")
add_p(
    "At the end of the workflow, analysis.py saves the cleaned and transformed data as "
    "cleaned_bike_sales_india.csv. This file keeps every original column, adds the five standardised numeric "
    f"columns and the three engineered features, and therefore contains {clean_cols} columns in total. It is the "
    "input used by the downstream advanced analysis and another reason to keep the pipeline reproducible."
)

# ---- 12. Key Findings ----
add_h1("12. Key Findings")
add_bullets([
    f"The dataset is clean: {missing_total} missing values, {duplicates_total} duplicates and {invalid_total} invalid rows.",
    f"Price is near-symmetric: mean {money2(avg_price)}, median {money2(median_price)}, skewness {price_skew:.3f}.",
    f"Average resale price is {money2(avg_resale)}, giving overall retention of {retention_overall:.2f}% and average depreciation of {avg_dep_pct:.2f}%.",
    f"Mileage averages {avg_mileage:.2f} km/l, led by {avg_mileage_by_fuel.index[0]} at {avg_mileage_by_fuel.iloc[0]:.2f} km/l.",
    f"{avg_price_by_brand.index[0]} is the highest-priced brand on average and {avg_price_by_brand.index[-1]} the lowest, but the spread is small.",
    f"{records_by_state.index[0]} has the most records ({int(records_by_state.iloc[0]):,}); record counts are balanced across all {len(states)} states.",
    f"Price and resale price are strongly correlated (r = {r_price_resale:.3f}), partly because depreciation is derived from both.",
    f"Engine capacity vs mileage (r = {r_engine_mileage:.3f}) and bike age vs depreciation (r = {r_age_dep:.3f}) show no meaningful relationship.",
])

# ---- 13. Limitations ----
add_h1("13. Limitations")
add_bullets([
    "The dataset has no sales date, transaction value, discount, cost or profit fields, so revenue and profit cannot be calculated.",
    "Record counts represent dataset coverage, not actual sales volume.",
    "Electric and hybrid mileage is recorded in km/l, which is not a standard efficiency unit; these values need verification.",
    "The near-uniform category mix and weak expected relationships suggest the data may be synthetic or simulated.",
    "Correlation does not imply causation, and price-resale correlation is partly built into the derived depreciation.",
    "The analysis is descriptive and cross-sectional; it does not support forecasting or causal impact measurement.",
    "Bike age uses the current year as the reference; changing the reference date changes age-related summaries.",
])

# ---- 14. Conclusion ----
add_h1("14. Conclusion")
add_p(
    f"analysis.py delivers a complete, reproducible first-pass analysis of {clean_rows:,} bike records. It proves "
    "the data is clean, standardises and enriches it, answers core business questions through filtering, sorting "
    "and group-by aggregation, and communicates the results with seven clear visualisations. The clearest signal is "
    f"the strong link between price and resale price (r = {r_price_resale:.3f}) and the roughly {avg_dep_pct:.2f}% "
    "average depreciation."
)
add_p(
    "The main limitation is that the dataset describes bikes rather than real transactions or customers. The "
    "recommended next step is to feed the cleaned dataset into richer, validated data and modelling work, such as "
    "the advanced analysis and the future predictive models, before making commercial commitments."
)

# ---- 15. Appendix ----
add_h1("15. Appendix - Files Referenced")
add_bullets([
    "analysis.py - the end-to-end analysis script this report documents.",
    "bike_sales_india.csv - the original, unmodified source dataset.",
    "cleaned_bike_sales_india.csv - the cleaned and transformed dataset saved by analysis.py.",
    "chart_01_line_price_by_year.png - line chart of average price by manufacturing year.",
    "chart_02_bar_price_by_brand.png - bar chart of average price by brand.",
    "chart_03_histogram_price.png - histogram of bike prices.",
    "chart_04_pie_fuel_type.png - pie chart of fuel-type share.",
    "chart_05_scatter_engine_mileage.png - scatter plot of engine capacity vs mileage.",
    "chart_06_heatmap_correlation.png - correlation heatmap of numerical columns.",
    "chart_07_box_price_by_brand.png - box plot of price by brand.",
    "analysis_report.pdf - this report in PDF format.",
    "analysis_report.docx - this report in editable Word format.",
])

print("Report content blocks created:", len(blocks))


# ===========================================================================
# 3. PDF REPORT GENERATION
# ===========================================================================
section("3. GENERATE PDF REPORT")


class ReportDocTemplate(SimpleDocTemplate):
    """SimpleDocTemplate that records Heading 1 entries for the TOC."""

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name == "H1Report":
            self.notify("TOCEntry", (0, flowable.getPlainText(), self.page))


def pdf_cover_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, A4[1] - 2.2 * cm, A4[0], 2.2 * cm, fill=1, stroke=0)
    canvas.setFillColor(GOLD)
    canvas.rect(0, A4[1] - 2.45 * cm, A4[0], 0.25 * cm, fill=1, stroke=0)
    canvas.setFillColor(ACCENT)
    canvas.rect(2 * cm, 5.0 * cm, 4.5 * cm, 0.18 * cm, fill=1, stroke=0)
    canvas.restoreState()


def pdf_later_pages(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(MID_GREY)
    canvas.setLineWidth(0.5)
    canvas.line(2 * cm, 1.55 * cm, A4[0] - 2 * cm, 1.55 * cm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(TEXT_GREY)
    canvas.drawString(2 * cm, 1.1 * cm, "Bike Sales India - Report for analysis.py")
    canvas.drawRightString(A4[0] - 2 * cm, 1.1 * cm, f"Page {doc.page}")
    canvas.restoreState()


pdf_styles = getSampleStyleSheet()

cover_title_style = ParagraphStyle(
    "CoverTitle", parent=pdf_styles["Title"], fontName="Helvetica-Bold",
    fontSize=24, leading=30, textColor=NAVY, alignment=TA_CENTER, spaceAfter=12,
)
cover_subtitle_style = ParagraphStyle(
    "CoverSubtitle", parent=pdf_styles["Normal"], fontName="Helvetica",
    fontSize=13, leading=19, textColor=ACCENT, alignment=TA_CENTER, spaceAfter=6,
)
cover_small_style = ParagraphStyle(
    "CoverSmall", parent=pdf_styles["Normal"], fontName="Helvetica",
    fontSize=10, leading=15, textColor=TEXT_GREY, alignment=TA_CENTER,
)
toc_title_style = ParagraphStyle(
    "TOCTitle", parent=pdf_styles["Heading1"], fontName="Helvetica-Bold",
    fontSize=18, leading=22, textColor=NAVY, spaceAfter=12,
)
h1_report_style = ParagraphStyle(
    "H1Report", parent=pdf_styles["Heading1"], fontName="Helvetica-Bold",
    fontSize=15, leading=19, textColor=NAVY, spaceBefore=10, spaceAfter=4,
)
h2_report_style = ParagraphStyle(
    "H2Report", parent=pdf_styles["Heading2"], fontName="Helvetica-Bold",
    fontSize=11.5, leading=15, textColor=ACCENT, spaceBefore=11, spaceAfter=4,
)
body_pdf_style = ParagraphStyle(
    "BodyPDF", parent=pdf_styles["BodyText"], fontName="Helvetica",
    fontSize=9.6, leading=13.8, alignment=TA_JUSTIFY,
    textColor=colors.HexColor("#1A1A1A"), spaceAfter=6,
)
bullet_pdf_style = ParagraphStyle(
    "BulletPDF", parent=body_pdf_style, leftIndent=15, bulletIndent=4, spaceAfter=3,
)
caption_pdf_style = ParagraphStyle(
    "CaptionPDF", parent=pdf_styles["Normal"], fontName="Helvetica-Bold",
    fontSize=8.5, leading=11, textColor=NAVY, spaceBefore=4, spaceAfter=3,
)
small_pdf_style = ParagraphStyle(
    "SmallPDF", parent=pdf_styles["Normal"], fontName="Helvetica",
    fontSize=7.8, leading=10, textColor=TEXT_GREY, spaceAfter=8,
)
table_cell_style = ParagraphStyle(
    "TableCell", parent=pdf_styles["Normal"], fontName="Helvetica",
    fontSize=7.4, leading=9.2,
)
table_header_style = ParagraphStyle(
    "TableHeader", parent=pdf_styles["Normal"], fontName="Helvetica-Bold",
    fontSize=7.4, leading=9.2, textColor=colors.white,
)


def pdf_paragraph(text, style=body_pdf_style):
    return Paragraph(escape(str(text)), style)


def pdf_table(headers, rows, widths_cm):
    data = [[Paragraph(escape(str(h)), table_header_style) for h in headers]]
    for row in rows:
        data.append([Paragraph(escape(str(cell)), table_cell_style) for cell in row])

    table = Table(data, colWidths=[w * cm for w in widths_cm], repeatRows=1)
    style = [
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
            style.append(("BACKGROUND", (0, row_index), (-1, row_index), LIGHT_GREY))
    table.setStyle(TableStyle(style))
    return table


def pdf_image(path, max_width=15.8 * cm, max_height=11.8 * cm):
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
pdf_story.append(pdf_paragraph("Data Analytics Report", cover_title_style))
pdf_story.append(Spacer(1, 0.3 * cm))
pdf_story.append(pdf_paragraph(
    "Documentation and results of the end-to-end analysis performed by analysis.py: "
    "loading, cleaning, transformation, exploration and visualisation",
    cover_subtitle_style,
))
pdf_story.append(Spacer(1, 1.2 * cm))
pdf_story.append(HRFlowable(width="60%", thickness=1.1, color=GOLD,
                            spaceBefore=4, spaceAfter=18, hAlign="CENTER"))
pdf_story.append(pdf_paragraph("Prepared by: Data Analyst", cover_small_style))
pdf_story.append(pdf_paragraph("Prepared for: Project Review and Stakeholders", cover_small_style))
pdf_story.append(pdf_paragraph(f"Report date: {REPORT_DATE}", cover_small_style))
pdf_story.append(pdf_paragraph(
    f"Dataset: bike_sales_india.csv | Records: {clean_rows:,} | Source script: analysis.py",
    cover_small_style,
))
pdf_story.append(Spacer(1, 1.4 * cm))
pdf_story.append(pdf_paragraph("Version 1.0 | Data analytics project",
                              cover_small_style))
pdf_story.append(PageBreak())

# Table of contents
pdf_story.append(pdf_paragraph("Table of Contents", toc_title_style))
pdf_toc = TableOfContents()
pdf_toc.levelStyles = [
    ParagraphStyle(
        name="TOCLevel0", fontName="Helvetica", fontSize=9.8, leading=16,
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
            pdf_story.append(Paragraph(escape(str(item)), bullet_pdf_style,
                                       bulletText="\u2022"))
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
    PDF_FILE,
    pagesize=A4,
    rightMargin=2 * cm,
    leftMargin=2 * cm,
    topMargin=2 * cm,
    bottomMargin=2.2 * cm,
    title=REPORT_TITLE,
    author="Data Analyst",
    subject="Report for analysis.py",
    creator="report_analysis.py",
)
pdf_doc.multiBuild(pdf_story, onFirstPage=pdf_cover_page, onLaterPages=pdf_later_pages)
print("Saved:", PDF_FILE)


# ===========================================================================
# 4. DOCX REPORT GENERATION
# ===========================================================================
section("4. GENERATE DOCX REPORT")

doc = Document()

section_obj = doc.sections[0]
section_obj.page_width = Cm(21.0)
section_obj.page_height = Cm(29.7)
section_obj.top_margin = Cm(2.0)
section_obj.bottom_margin = Cm(2.0)
section_obj.left_margin = Cm(2.0)
section_obj.right_margin = Cm(2.0)
section_obj.different_first_page_header_footer = True

styles = doc.styles
normal_style = styles["Normal"]
normal_style.font.name = "Calibri"
normal_style.font.size = Pt(10.5)
normal_style.paragraph_format.space_after = Pt(5)
normal_style.paragraph_format.line_spacing = 1.12

for style_name in ["Heading 1", "Heading 2", "Title"]:
    styles[style_name].font.name = "Calibri"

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
    tc_properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill_color)
    tc_properties.append(shading)


def docx_set_cell_text(cell, text, bold=False, color=None, size=8.5):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(str(text))
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = "Calibri"
    if color is not None:
        run.font.color.rgb = color


def docx_add_rule(document):
    paragraph = document.add_paragraph()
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
    doc.add_picture(path, width=Inches(6.1))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_paragraph = doc.add_paragraph()
    caption_run = caption_paragraph.add_run(caption)
    caption_run.italic = True
    caption_run.font.size = Pt(8)
    caption_run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


def docx_add_toc(document):
    paragraph = document.add_paragraph()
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

    note = document.add_paragraph()
    note_run = note.add_run(
        "If the page numbers are not visible, right-click the table of contents and select Update Field."
    )
    note_run.italic = True
    note_run.font.size = Pt(8)
    note_run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    settings_element = document.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings_element.append(update_fields)


def docx_add_page_number_footer(section):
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
    header = section.header
    paragraph = header.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Bike Sales India - Report for analysis.py")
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
main_title_run = main_title_paragraph.add_run("Data Analytics Report")
main_title_run.bold = True
main_title_run.font.size = Pt(26)
main_title_run.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)

subtitle_paragraph = doc.add_paragraph()
subtitle_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle_run = subtitle_paragraph.add_run(
    "Documentation and results of the end-to-end analysis performed by analysis.py: "
    "loading, cleaning, transformation, exploration and visualisation"
)
subtitle_run.font.size = Pt(12)
subtitle_run.font.color.rgb = RGBColor(0x2E, 0x86, 0xAB)

docx_add_rule(doc)

for line in [
    "Prepared by: Data Analyst",
    "Prepared for: Project Review and Stakeholders",
    f"Report date: {REPORT_DATE}",
    f"Dataset: bike_sales_india.csv | Records: {clean_rows:,} | Source script: analysis.py",
    "Version 1.0 | Data analytics project",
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

doc.core_properties.title = REPORT_TITLE
doc.core_properties.author = "Data Analyst"
doc.core_properties.subject = "Report for analysis.py"
doc.core_properties.comments = "Generated by report_analysis.py"

doc.save(DOCX_FILE)
print("Saved:", DOCX_FILE)


# ===========================================================================
# 5. VERIFICATION
# ===========================================================================
section("5. VERIFY OUTPUTS")

required_files = [
    PDF_FILE,
    DOCX_FILE,
    CHART_01, CHART_02, CHART_03, CHART_04, CHART_05, CHART_06, CHART_07,
]

for file_path in required_files:
    exists = os.path.exists(file_path)
    size_kb = os.path.getsize(file_path) / 1024 if exists else 0
    print(f"{'OK' if exists else 'MISSING':8s} {os.path.basename(file_path):45s} {size_kb:10,.1f} KB")
    assert exists, f"Missing output file: {file_path}"
    assert size_kb > 0.1, f"Output file is too small: {file_path}"

check_doc = Document(DOCX_FILE)
print("\nDOCX verification:")
print("Paragraphs:", len(check_doc.paragraphs))
print("Tables    :", len(check_doc.tables))
print("Images    :", len(check_doc.inline_shapes))

assert len(check_doc.tables) >= 10, "Expected at least ten tables in the DOCX report."
assert len(check_doc.inline_shapes) >= 7, "Expected seven chart images in the DOCX report."

print("\nReport generation completed successfully.")
print("PDF :", PDF_FILE)
print("DOCX:", DOCX_FILE)

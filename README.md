# 🏍️ Bike Sales India – End-to-End Data Analytics Project

## 📌 Project Overview

This project focuses on analyzing Indian bike market data using Python and advanced data analytics techniques. It transforms raw data into meaningful insights through data preprocessing, exploratory data analysis, statistical analysis, visualization, and professional business reporting.

The project aims to understand bike pricing, brand performance, geographical distribution, mileage, resale value, depreciation, and market segmentation.

## 🎯 Project Objectives

- Perform comprehensive data cleaning and preprocessing.
- Apply data standardization and transformation techniques.
- Identify patterns and relationships through exploratory data analysis.
- Analyze brand-wise and state-wise bike records.
- Evaluate pricing, mileage, resale value, and depreciation.
- Develop meaningful business insights and recommendations.
- Generate professional PDF and Word analytical reports.

## 🛠️ Technologies Used

- **Python** – Programming language
- **Pandas** – Data manipulation and analysis
- **NumPy** – Numerical computations
- **Matplotlib** – Data visualization
- **Seaborn** – Statistical visualization
- **Scikit-learn** – Data standardization
- **ReportLab** – PDF report generation
- **Python-docx** – Word report generation
- **VS Code** – Development environment
- **OpenCode AI** – AI-assisted development

## 📊 Dataset Overview

| Attribute | Details |
|---|---|
| Dataset | Bike Sales India |
| Total Records | 10,000 |
| Original Columns | 15 |
| Processed Columns | 23 |
| Missing Values | 0 |
| Duplicate Records | 0 |
| Dataset Format | CSV |

## 🔄 Data Analytics Workflow

### 1. Data Loading and Understanding

- Imported the dataset using Pandas.
- Examined dataset structure, column names, and data types.
- Generated descriptive statistical summaries.

### 2. Data Cleaning

- Checked missing values and duplicate records.
- Validated data types and numerical values.
- Standardized column names and categorical values.
- Assessed data quality and consistency.

### 3. Data Standardization and Transformation

- Applied numerical feature standardization.
- Created additional analytical features:
  - Bike Age
  - Depreciation
  - Depreciation Percentage
- Preserved original numerical values for business analysis.

### 4. Data Manipulation

- Column selection
- Conditional filtering
- Ascending and descending sorting
- GroupBy operations
- Data aggregation

### 5. Exploratory Data Analysis

- Univariate analysis
- Bivariate analysis
- Multivariate analysis
- Distribution analysis
- Outlier analysis
- Correlation analysis

### 6. Advanced Statistical Analysis

- Mean, median, and mode
- Standard deviation and variance
- Quartiles and interquartile range
- Skewness
- Pearson correlation
- Price-based market segmentation
- Key Performance Indicator analysis

## 📈 Data Visualizations

The project includes 11 analytical figures covering:

- Line Chart – Average price by manufacturing year
- Bar Chart – Brand-wise average bike price
- Histogram – Bike price distribution
- Pie Chart – Fuel type distribution
- Scatter Plot – Engine capacity vs mileage
- Heatmap – Numerical correlation analysis
- Box Plot – Brand-wise price distribution
- Market Segmentation Analysis
- State-wise Analysis
- Brand-wise Resale Value Retention
- Price, Resale Value, Age and Depreciation Analysis

## 📋 Key Performance Indicators

| KPI | Result |
|---|---:|
| Total Bike Records | 10,000 |
| Average Bike Price | ₹2,24,328.72 |
| Median Bike Price | ₹2,23,878.00 |
| Average Resale Price | ₹1,33,828.97 |
| Overall Resale Value Retention | 59.66% |
| Average Depreciation | 40.37% |
| Average Bike Age | 6.49 years |
| Highest Average-Price Brand | Bajaj |
| Lowest Average-Price Brand | Honda |
| Most Frequently Represented Brand | Kawasaki |
| Most Frequently Represented Fuel Type | Hybrid |
| State with Most Records | Punjab |

## 🔍 Key Business Insights

- Bajaj recorded the highest average bike price of ₹2,30,663.03.
- Honda recorded the lowest average bike price of ₹2,21,076.76.
- Punjab had the highest number of bike records, with 1,051 entries.
- Kawasaki was the most frequently represented brand, with 1,291 records.
- Hybrid was the most frequently represented fuel type, with 3,360 records.
- Bike price and resale price showed a strong positive correlation of 0.905.
- Engine capacity and mileage showed negligible linear correlation.
- Bike age and depreciation showed negligible linear correlation within this dataset.

## 📊 Market Segmentation

| Segment | Records | Percentage |
|---|---:|---:|
| Budget | 2,869 | 28.69% |
| Mid-range | 3,638 | 36.38% |
| Premium | 3,493 | 34.93% |
| **Total** | **10,000** | **100%** |

The mid-range segment represents the largest proportion of records in the dataset.

## 💡 Business Recommendations

- Evaluate brand-wise resale value retention to support pricing decisions.
- Use price-based segmentation to develop targeted marketing strategies.
- Investigate geographical patterns using verified market and sales data.
- Consider resale value and depreciation when evaluating bike ownership costs.
- Collect actual customer and transaction data to improve business decision-making.
- Validate fuel efficiency measurement units before comparing different fuel types.

## 📁 Project Structure

```text
Bike-Sales-India-Data-Analytics/
│
├── bike_sales_india.csv
├── cleaned_bike_sales_india.csv
├── analysis.py
├── advanced_analysis.py
├── kpi_summary.csv
├── business_insights.txt
│
├── chart_01_line_price_by_year.png
├── chart_02–07_*.png
├── chart_08_segment_analysis.png
├── chart_09_state_analysis.png
├── chart_10_brand_retention.png
├── chart_11_price_resale_age_depreciation.png
│
├── bike_sales_analysis_report.pdf
├── bike_sales_analysis_report.docx
└── README.md
```

## 🚀 Installation and Execution

### Step 1: Install Required Libraries

```bash
pip install pandas==2.2.3 numpy matplotlib seaborn==0.13.2 scikit-learn reportlab python-docx
```

### Step 2: Run Data Preprocessing and Visualization

```bash
python analysis.py
```

### Step 3: Run Advanced Analytics and Report Generation

```bash
python advanced_analysis.py
```

The scripts generate the cleaned dataset, analytical visualizations, KPI summaries, business insights, and professional reports.

## 📄 Project Deliverables

- Cleaned and transformed dataset
- Reproducible Python analysis scripts
- 11 analytical figures
- 12 headline KPIs
- 15 business insights, assumptions, and recommendations
- 20-page professional PDF report
- Editable Word report

## ⚠️ Dataset Limitations

- Dataset records should not be interpreted as actual sales transactions.
- Manufacturing year does not represent sales year.
- Electric and hybrid mileage measurement units require verification.
- Correlation does not imply causation.
- Uniform data patterns suggest that the dataset may be synthetic.
- Business recommendations require validation using real-world market data.

## 🔮 Future Enhancements

- Interactive Business Intelligence Dashboard using Streamlit or Power BI
- Machine Learning-based bike price prediction
- Resale value prediction
- Customer segmentation using actual customer data
- Sales forecasting using historical transaction data
- Automated analytical reporting

## 🎓 Skills Demonstrated

- Data Cleaning and Preprocessing
- Data Wrangling
- Exploratory Data Analysis
- Statistical Analysis
- Data Visualization
- KPI Development
- Business Analytics
- Analytical Report Generation
- Python Programming
- Data Storytelling

## 📝 Conclusion

This project demonstrates a complete data analytics workflow, from raw data processing to advanced statistical analysis and professional business reporting. It highlights how Python and data analytics techniques can transform structured datasets into actionable insights while maintaining transparency about data limitations.

## 👨‍💻 Author

**Balajimanikandhaan BM**

B.Tech – Artificial Intelligence and Data Science

Aspiring Data Analyst | Python | Machine Learning | Data Visualization | Business Analytics

---

⭐ If you find this project useful, consider starring this repository.

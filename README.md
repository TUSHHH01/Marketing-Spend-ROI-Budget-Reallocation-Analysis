# Marketing Spend ROI & Budget Reallocation Analysis

An end-to-end portfolio project that analyses marketing campaign performance using Python, Pandas, NumPy, SQL and Power BI.

## Business problem

A business invests in multiple marketing channels but needs to understand which channels and campaigns generate revenue efficiently. This project analyses campaign spend, impressions, clicks, conversions and revenue to compare channel performance and create an illustrative budget allocation.

## Tools

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- MySQL 8+
- Power BI

## Dataset

`dataset/marketing_data.csv` contains synthetic campaign-level data. It has 10,000 generated campaign records plus 15 intentionally duplicated rows and a small number of missing values for data-cleaning practice.

**Important:** This is simulated data, not actual company data. The `Customers` field is simulated as equal to `Conversions` in this dataset. Do not present the results as real business outcomes.

## Project structure

```text
Marketing-ROI-Analysis/
├── dataset/
│   └── marketing_data.csv
├── notebooks/
├── src/
│   └── analysis.py
├── sql/
│   └── marketing_queries.sql
├── powerbi/
│   └── DAX_measures.txt
├── reports/
├── outputs/
├── requirements.txt
└── README.md
```

## Run the project

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/marketing-spend-roi-budget-reallocation-analysis.git
cd marketing-spend-roi-budget-reallocation-analysis
```

### 2. Create and activate a virtual environment (optional but recommended)

Windows:

```bash
python -m venv .venv
.venv\\Scripts\\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the analysis

```bash
python src/analysis.py
```

The script cleans the raw data, calculates campaign KPIs, summarises performance by channel, creates a simple illustrative budget allocation, and saves output CSV files and charts in `outputs/`.

To use a different total budget:

```bash
python src/analysis.py --budget 500000
```

## KPIs

- **ROI:** `(Revenue - Spend) / Spend × 100`
- **ROAS:** `Revenue / Spend`
- **CTR:** `Clicks / Impressions × 100`
- **CPC:** `Spend / Clicks`
- **CPA:** `Spend / Conversions`
- **Conversion Rate:** `Conversions / Clicks × 100`

## SQL analysis

Import `outputs/cleaned_marketing_data.csv` into MySQL table `marketing_campaigns`, then run queries in `sql/marketing_queries.sql`.

## Power BI

Import these CSV files:
- `outputs/campaign_kpis.csv`
- `outputs/channel_performance.csv`
- `outputs/budget_recommendation.csv`

Use the measures and dashboard layout ideas in `powerbi/DAX_measures.txt`.

## Budget allocation methodology and limitation

The included allocation is a simple demonstration that distributes a fixed total budget in proportion to positive historical channel ROI. It is **not** a proven optimization model and does not establish that increasing spend will cause revenue to increase. A production recommendation should also consider channel capacity, diminishing returns, attribution quality, customer lifetime value, seasonality, and controlled experiments.

## Data-quality assumptions

- Duplicate campaign IDs are removed, keeping the first row.
- Missing campaign names are labelled `Unknown Campaign`.
- Missing revenue is filled with zero for this practice dataset only. In a real analysis, investigate why revenue is missing before deciding how to handle it.
- Invalid negative values are clipped to zero and event counts are constrained to logical relationships.

## Suggested interview explanation

"I analysed simulated campaign-level marketing data using Python, Pandas and NumPy. I cleaned duplicate and missing records, calculated KPIs such as ROI, ROAS, CTR, CPC and CPA, and compared performance across marketing channels. I used SQL for business queries and Power BI to present channel performance and an illustrative budget allocation. The analysis demonstrates how data can support marketing budget decisions."

## Author

Add your name, LinkedIn profile and GitHub profile here.

# Mutual Fund Analytics – Bluestock Fintech Capstone

## Project Overview

An end-to-end mutual fund analytics project developed as part of
the Bluestock Fintech internship.

The project covers data ingestion, cleaning, SQLite database
management, exploratory data analysis, financial performance
metrics, investor analytics and Power BI visualization.

## Dataset Coverage

| Dataset | Records |
|---|---:|
| Mutual fund schemes | 40 |
| NAV observations | 46,000 |
| Benchmark observations | 8,050 |
| Investor transactions | 32,778 |
| Unique sample investors | 5,000 |
| Fund houses | 10 |
| Cleaned datasets | 10 |

## Technologies Used

- Python
- Pandas and NumPy
- SciPy
- Matplotlib, Seaborn and Plotly
- SQLite and SQL
- Jupyter Notebook
- Microsoft Power BI
- ReportLab
- Git and GitHub

## Project Structure

| File or Folder | Description |
|---|---|
| data/ | Local source datasets, cleaned datasets and database |
| notebooks/ | Jupyter analytical notebooks |
| scripts/ | Cleaning, validation and database automation |
| sql/ | Database schema and analytical queries |
| reports/ | Analytical results and validation exports |
| reports/charts/ | Exported analytical visualizations |
| dashboard/ | Power BI dashboard and related resources |
| dashboard/screenshots/ | Four dashboard page screenshots |
| docs/ | Technical documentation |
| data_ingestion.py | Source data ingestion |
| live_nav_fetch.py | Live NAV collection |
| run_pipeline.py | Master ETL pipeline launcher |
| reports/recommender.py | Academic fund recommendation model |
| generate_final_report.py | PDF report generation |
| Final_Report.pdf | Comprehensive final project report |
| Bluestock_MF_Presentation.pptx | 12-slide final presentation |

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/buddaraju399-byte/Mutual_Fund_Analytics.git
cd Mutual_Fund_Analytics
```

Create a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install project dependencies:

```powershell
python -m pip install -r requirements.txt
python -m pip install reportlab
```

The original datasets and local databases are excluded from
GitHub. Obtain the authorized project datasets and place them
in the appropriate local data folders before running the pipeline.
Complete the initial local data and database setup if required.

## Run the ETL Pipeline

Validate the existing project configuration:

```powershell
python run_pipeline.py --check
```

Execute the automated processing pipeline:

```powershell
python run_pipeline.py
```

The pipeline regenerates processed datasets, database content
and validation reports.

## Exploratory and Performance Analytics

Launch Jupyter Notebook:

```powershell
python -m notebook
```

Main analytical notebooks:

- EDA_Analysis.ipynb
- EDA_Findings.ipynb
- Performance_Analytics.ipynb
- Advanced_Analytics.ipynb

## Performance and Risk Metrics

- Daily returns and CAGR
- Sharpe and Sortino ratios
- Alpha and Beta
- Maximum drawdown
- Composite fund scorecard
- Benchmark comparison and tracking error
- Historical VaR and CVaR
- Rolling Sharpe ratio
- Sector concentration using HHI

## Power BI Dashboard

Open the following file using Microsoft Power BI Desktop:

`dashboard/bluestock_mf_dashboard.pbix`

Dashboard pages:

1. Industry Overview
2. Fund Performance
3. Investor Analytics
4. SIP & Market Trends

The report also includes a fund NAV drill-through page.

If refreshing the dashboard on another computer, update the
data source paths to the local project directory.

## Fund Recommendation Model

Execute:

```powershell
python reports/recommender.py
```

The model ranks funds by historical Sharpe ratio within the
selected risk grade for academic analysis.

## Generate the Final Report

```powershell
python generate_final_report.py
```

The generated report is saved as `Final_Report.pdf`.

## Limitations

- The analysis covers the supplied sample datasets and is not
  a complete representation of the mutual fund industry.
- Five-year CAGR could not be independently calculated because
  the NAV history covers approximately 4.4 years.
- Historical fund performance does not guarantee future returns.
- The recommendation model is intended for academic purposes.

## Organization

Bluestock Fintech – Mutual Fund Analytics Internship Capstone

## Dashboard Distribution
The Power BI PBIX file is retained locally for private submission. Dashboard PDF and page screenshots are included in the repository.

# Mutual Fund Analytics

## Day 2 - Data Cleaning, SQL and Pipeline Automation

**Organization:** Bluestock Fintech

**Project Domain:** Financial Data Analytics

**Report Generated:** 21 December 2026

**SQLite Workflow Status:** COMPLETED

---

## 1. Executive Summary

The objective of Day 2 was to prepare clean and
structured mutual fund datasets, establish a relational
database, perform SQL analysis and develop reusable
Python automation scripts.

The database contains 87,533 records across
10 relational tables.

The automated pipeline recorded a status of
SUCCESS, with 16 out of
16 quality checks passing.

---

## 2. Objectives

- Clean and standardize financial datasets.
- Identify duplicate and missing values.
- Validate mutual fund scheme identifiers.
- Create a structured relational database.
- Establish primary and foreign key relationships.
- Develop analytical SQL queries.
- Prepare a comprehensive data dictionary.
- Automate data verification and database loading.
- Generate reproducible quality reports.

---

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and automation |
| Pandas | Data cleaning and transformation |
| SQLite | Relational database storage |
| SQL | Financial data analysis |
| Jupyter Notebook | Development and testing |
| VS Code | Development environment |
| Git and GitHub | Version control |
| JSON and CSV | Reporting and data exchange |

---

## 4. Data Cleaning Methodology

The data cleaning workflow included:

- Dataset structure inspection.
- Missing-value analysis.
- Duplicate-record detection.
- Date-format standardization.
- AMFI code validation.
- Financial-value consistency checks.
- Cross-dataset relationship validation.
- Export of processed CSV datasets.

The first twelve monthly SIP year-over-year growth
values were retained as missing because the previous
year's comparison data was unavailable.

---

## 5. Database Architecture

The project uses a relational SQLite database.

The fund_master table acts as a central reference
for scheme-related financial datasets.

Database constraints support data consistency
and referential integrity.

### Database Table Summary

| Table Name | Records | Columns | Primary Key | Foreign Keys |
| --- | --- | --- | --- | --- |
| aum_by_fund_house | 90 | 5 | YES | 0 |
| benchmark_indices | 8050 | 3 | YES | 0 |
| category_inflows | 144 | 3 | YES | 0 |
| fund_master | 40 | 15 | YES | 0 |
| industry_folio_count | 21 | 6 | YES | 0 |
| investor_transactions | 32778 | 14 | YES | 1 |
| monthly_sip_inflows | 48 | 6 | YES | 0 |
| nav_history | 46000 | 3 | YES | 1 |
| portfolio_holdings | 322 | 8 | YES | 1 |
| scheme_performance | 40 | 19 | YES | 1 |

---

## 6. Key Performance Indicators

| Metric | Value |
| --- | --- |
| Cleaned Datasets | 10 |
| Database Tables | 10 |
| Total Records | 87533 |
| SQL Columns | 82 |
| Mutual Fund Schemes | 40 |
| Fund Houses | 10 |
| Unique Investors | 5000 |
| Tables With Primary Keys | 10 |
| Foreign Key Relationships | 4 |
| SQL Result Files | 10 |
| Dictionary Coverage | 100.00% |
| Quality Checks | 16 |
| Passed Checks | 16 |
| Failed Checks | 0 |
| Quality Success Rate | 100.00% |
| Database Integrity | PASS |
| Foreign Key Violations | 0 |
| Pipeline Status | SUCCESS |
| Day 2 SQLite Workflow | COMPLETED |

---

## 7. SQL Analytics

The SQL analysis covers the following business questions:

1. Top-performing mutual fund schemes.
2. Average performance by fund house.
3. Latest AUM by fund house.
4. Monthly SIP investment growth.
5. State-wise gross transaction activity.
6. Risk-adjusted performance using Sharpe ratio.
7. Category-wise net investment inflows.
8. Schemes with high gross transaction values.
9. Risk and return comparison.
10. Cumulative NAV growth.

SQL scripts are maintained in the sql directory.

Exported SQL result files: 10.

---

## 8. Data Dictionary

The data dictionary documents database column names,
data types, constraints, relationships, descriptions
and cleaning notes.

- Total documented columns: 82
- Defined columns: 82
- Documentation coverage: 100.00%

---

## 9. Automated Pipeline

The following reusable Python modules support automation:

| Script | Purpose |
|---|---|
| config.py | Centralized project configuration |
| data_cleaning.py | Regenerate and compare cleaned data |
| data_validation.py | Automated data-quality validation |
| database_loader.py | Validated SQLite test database loading |
| run_pipeline.py | Pipeline orchestration and reporting |

### Pipeline Workflow

Raw datasets
→ Cleaning comparison
→ Data-quality validation
→ SQLite test database loading
→ Database verification
→ Execution reports

Pipeline execution status: SUCCESS

Pipeline execution time: 3.7 seconds.

---

## 10. Data Quality Assurance

| Quality Check | Status |
| --- | --- |
| Pipeline Execution | PASS |
| Pipeline Status | PASS |
| All Pipeline Steps | PASS |
| Pipeline Completion | PASS |
| Test Database Updated | PASS |
| Execution Report Updated | PASS |
| Original Database Unchanged | PASS |
| All 10 Tables Available | PASS |
| All Dataset Row Counts Match | PASS |
| Total Records Match | PASS |
| Total SQL Columns Match | PASS |
| Primary Key Verification | PASS |
| Foreign Key Count | PASS |
| Database Integrity | PASS |
| Foreign Key Integrity | PASS |
| Report Record Count Match | PASS |

### Final Project Verification

| Verification | Status |
| --- | --- |
| 10 Cleaned Datasets | PASS |
| 10 Database Tables | PASS |
| 87533 Database Records | PASS |
| 82 SQL Columns | PASS |
| 10 Primary Key Tables | PASS |
| 4 Foreign Key Relationships | PASS |
| Database Integrity | PASS |
| No Foreign Key Violations | PASS |
| Data Dictionary Coverage | PASS |
| 16 Pipeline Quality Checks | PASS |
| Pipeline Execution | PASS |
| 10 SQL Result Files | PASS |
| Dataset Row Comparison | PASS |

---

## 11. Deliverables

- 10 processed CSV datasets.
- SQLite database and schema.
- Analytical SQL scripts.
- SQL result exports.
- Data dictionary.
- Reusable Python scripts.
- Automated pipeline.
- Data-quality validation reports.
- Database verification reports.
- Pipeline execution logs.

---

## 12. Limitations and Pending Requirements

- PostgreSQL implementation remains pending.
- The current pipeline compares regenerated cleaning
  results against existing processed CSV files.
- Fresh-install raw-to-database automation remains
  to be implemented.
- Database comparison checks record counts and
  structure rather than every individual value.
- SQL execution results require business interpretation.
- Statistical analysis and Flask API development
  remain subsequent project activities.

---

## 13. Next Phase

- Exploratory data analysis.
- Descriptive statistical analysis.
- Mutual fund return analysis.
- Risk-adjusted performance analysis.
- Investor behaviour analysis.
- Financial visualizations.
- PostgreSQL migration.
- Flask API development.

---

## 14. Conclusion

The Day 2 SQLite workflow has a verification status
of COMPLETED.

The structured datasets, database schema, reusable
scripts and quality reports provide a foundation
for subsequent financial analytics and API development.
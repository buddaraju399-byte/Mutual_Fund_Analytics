# Mutual Fund Analytics - Data Dictionary

## 1. Documentation Summary

- Total Tables: 10
- Total SQL Columns: 82
- Defined Columns: 82
- Review Columns: 0
- Definition Coverage: 100.0%

## 2. Table and Column Definitions

### fund_master

| Column | Data Type | Primary Key | Foreign Key | Nullable | Description | Status |
|---|---|---|---|---|---|---|
| amfi_code | TEXT | YES | NO | NO | AMFI scheme identifier used to link scheme records. | DEFINED |
| fund_house | TEXT | NO | NO | NO | Asset management company managing the scheme. | DEFINED |
| scheme_name | TEXT | NO | NO | NO | Name of the mutual fund scheme. | DEFINED |
| category | TEXT | NO | NO | NO | Broad asset category of the scheme. | DEFINED |
| sub_category | TEXT | NO | NO | NO | More specific classification within the scheme category. | DEFINED |
| plan | TEXT | NO | NO | NO | Scheme plan, such as direct or regular. | DEFINED |
| launch_date | TEXT | NO | NO | NO | Date the scheme was launched. | DEFINED |
| benchmark | TEXT | NO | NO | NO | Reference index used to assess scheme performance. | DEFINED |
| expense_ratio_pct | REAL | NO | NO | NO | Annual operating expenses as a percentage of average net assets. | DEFINED |
| exit_load_pct | REAL | NO | NO | NO | Reported percentage charge on qualifying redemptions; conditions may vary. | DEFINED |
| min_sip_amount | INTEGER | NO | NO | NO | Minimum investment per systematic investment plan instalment. | DEFINED |
| min_lumpsum_amount | INTEGER | NO | NO | NO | Minimum one-time investment amount. | DEFINED |
| fund_manager | TEXT | NO | NO | NO | Person or team responsible for managing the scheme portfolio. | DEFINED |
| risk_category | TEXT | NO | NO | NO | Risk classification assigned to the scheme. | DEFINED |
| sebi_category_code | TEXT | NO | NO | NO | Code representing the scheme's SEBI category in the dataset. | DEFINED |

### nav_history

| Column | Data Type | Primary Key | Foreign Key | Nullable | Description | Status |
|---|---|---|---|---|---|---|
| amfi_code | TEXT | YES | YES | NO | AMFI scheme identifier used to link scheme records. | DEFINED |
| date | TEXT | YES | NO | NO | Valuation date for the scheme NAV. | DEFINED |
| nav | REAL | NO | NO | NO | Net asset value per scheme unit on the valuation date. | DEFINED |

### aum_by_fund_house

| Column | Data Type | Primary Key | Foreign Key | Nullable | Description | Status |
|---|---|---|---|---|---|---|
| date | TEXT | YES | NO | NO | Reporting date for fund house assets. | DEFINED |
| fund_house | TEXT | YES | NO | NO | Asset management company reporting these assets. | DEFINED |
| aum_lakh_crore | REAL | NO | NO | NO | Total assets under management in lakh crore rupees. | DEFINED |
| aum_crore | INTEGER | NO | NO | NO | Total assets under management in crore rupees. | DEFINED |
| num_schemes | INTEGER | NO | NO | NO | Number of schemes reported for the fund house. | DEFINED |

### monthly_sip_inflows

| Column | Data Type | Primary Key | Foreign Key | Nullable | Description | Status |
|---|---|---|---|---|---|---|
| month | TEXT | YES | NO | NO | Reporting month for systematic investment plan activity. | DEFINED |
| sip_inflow_crore | INTEGER | NO | NO | NO | Monthly SIP contributions in crore rupees. | DEFINED |
| active_sip_accounts_crore | REAL | NO | NO | NO | Active SIP account count in crores. | DEFINED |
| new_sip_accounts_lakh | REAL | NO | NO | NO | New SIP account count for the month in lakhs. | DEFINED |
| sip_aum_lakh_crore | REAL | NO | NO | NO | Assets attributed to SIP investments in lakh crore rupees. | DEFINED |
| yoy_growth_pct | REAL | NO | NO | YES | Percentage change in monthly SIP investment inflows compared with the same month of the previous year. | DEFINED |

### category_inflows

| Column | Data Type | Primary Key | Foreign Key | Nullable | Description | Status |
|---|---|---|---|---|---|---|
| month | TEXT | YES | NO | NO | Month in which category flows were recorded. | DEFINED |
| category | TEXT | YES | NO | NO | Fund category for which net flows are reported. | DEFINED |
| net_inflow_crore | REAL | NO | NO | NO | Net flow in crore rupees; a negative value indicates net outflow. | DEFINED |

### industry_folio_count

| Column | Data Type | Primary Key | Foreign Key | Nullable | Description | Status |
|---|---|---|---|---|---|---|
| month | TEXT | YES | NO | NO | Reporting month for industry folio counts. | DEFINED |
| total_folios_crore | REAL | NO | NO | NO | Number of folios in all categories, in crores; not a count of unique investors. | DEFINED |
| equity_folios_crore | REAL | NO | NO | NO | Number of folios in equity funds, in crores; not a count of unique investors. | DEFINED |
| debt_folios_crore | REAL | NO | NO | NO | Number of folios in debt funds, in crores; not a count of unique investors. | DEFINED |
| hybrid_folios_crore | REAL | NO | NO | NO | Number of folios in hybrid funds, in crores; not a count of unique investors. | DEFINED |
| others_folios_crore | REAL | NO | NO | NO | Number of folios in other categories, in crores; not a count of unique investors. | DEFINED |

### scheme_performance

| Column | Data Type | Primary Key | Foreign Key | Nullable | Description | Status |
|---|---|---|---|---|---|---|
| amfi_code | TEXT | YES | YES | NO | AMFI scheme identifier used to link scheme records. | DEFINED |
| scheme_name | TEXT | NO | NO | NO | Name of the mutual fund scheme. | DEFINED |
| fund_house | TEXT | NO | NO | NO | Asset management company managing the scheme. | DEFINED |
| category | TEXT | NO | NO | NO | Broad asset category of the scheme. | DEFINED |
| plan | TEXT | NO | NO | NO | Scheme plan, such as direct or regular. | DEFINED |
| return_1yr_pct | REAL | NO | NO | NO | Reported 1-year scheme return, in percent. | DEFINED |
| return_3yr_pct | REAL | NO | NO | NO | Reported 3-year scheme return, in percent. | DEFINED |
| return_5yr_pct | REAL | NO | NO | NO | Reported 5-year scheme return, in percent. | DEFINED |
| benchmark_3yr_pct | REAL | NO | NO | NO | Reported three-year benchmark return, in percent. | DEFINED |
| alpha | REAL | NO | NO | NO | Estimated excess performance relative to the chosen return model. | DEFINED |
| beta | REAL | NO | NO | NO | Sensitivity of scheme returns to changes in benchmark returns. | DEFINED |
| sharpe_ratio | REAL | NO | NO | NO | Excess return over a risk-free rate per unit of total return volatility. | DEFINED |
| sortino_ratio | REAL | NO | NO | NO | Return above a target per unit of downside deviation. | DEFINED |
| std_dev_ann_pct | REAL | NO | NO | NO | Annualised standard deviation of returns, in percent. | DEFINED |
| max_drawdown_pct | REAL | NO | NO | NO | Largest peak-to-trough decline over the measurement period, in percent. | DEFINED |
| aum_crore | INTEGER | NO | NO | NO | Scheme assets under management in crore rupees. | DEFINED |
| expense_ratio_pct | REAL | NO | NO | NO | Annual operating expenses as a percentage of average net assets. | DEFINED |
| morningstar_rating | INTEGER | NO | NO | NO | Morningstar rating recorded for the scheme. | DEFINED |
| risk_grade | TEXT | NO | NO | NO | Risk grade reported in the performance dataset. | DEFINED |

### investor_transactions

| Column | Data Type | Primary Key | Foreign Key | Nullable | Description | Status |
|---|---|---|---|---|---|---|
| transaction_id | INTEGER | YES | NO | NO | Database-generated identifier for the transaction row. | DEFINED |
| investor_id | TEXT | NO | NO | NO | Identifier linking transactions attributed to the same investor. | DEFINED |
| transaction_date | TEXT | NO | NO | NO | Date of the investor transaction. | DEFINED |
| amfi_code | TEXT | NO | YES | NO | AMFI scheme identifier used to link scheme records. | DEFINED |
| transaction_type | TEXT | NO | NO | NO | Recorded transaction class, such as purchase or redemption. | DEFINED |
| amount_inr | INTEGER | NO | NO | NO | Transaction amount in Indian rupees; interpret direction using transaction type. | DEFINED |
| state | TEXT | NO | NO | NO | State recorded for the investor transaction. | DEFINED |
| city | TEXT | NO | NO | NO | City recorded for the investor transaction. | DEFINED |
| city_tier | TEXT | NO | NO | NO | Classification of the recorded city by tier. | DEFINED |
| age_group | TEXT | NO | NO | NO | Age range assigned to the investor. | DEFINED |
| gender | TEXT | NO | NO | NO | Investor gender as recorded in the dataset. | DEFINED |
| annual_income_lakh | REAL | NO | NO | NO | Reported annual income in lakh rupees. | DEFINED |
| payment_mode | TEXT | NO | NO | NO | Payment method associated with the transaction. | DEFINED |
| kyc_status | TEXT | NO | NO | NO | Recorded Know Your Customer verification status. | DEFINED |

### portfolio_holdings

| Column | Data Type | Primary Key | Foreign Key | Nullable | Description | Status |
|---|---|---|---|---|---|---|
| amfi_code | TEXT | YES | YES | NO | AMFI scheme identifier used to link scheme records. | DEFINED |
| stock_symbol | TEXT | YES | NO | NO | Ticker symbol identifying the held security. | DEFINED |
| stock_name | TEXT | NO | NO | NO | Name of the stock held by the scheme. | DEFINED |
| sector | TEXT | NO | NO | NO | Industry sector assigned to the holding. | DEFINED |
| weight_pct | REAL | NO | NO | NO | Holding value as a percentage of the portfolio value. | DEFINED |
| market_value_cr | REAL | NO | NO | NO | Market value of the holding in crore rupees. | DEFINED |
| current_price_inr | REAL | NO | NO | NO | Reported price per security unit in Indian rupees. | DEFINED |
| portfolio_date | TEXT | NO | NO | NO | Reporting date of the portfolio snapshot. | DEFINED |

### benchmark_indices

| Column | Data Type | Primary Key | Foreign Key | Nullable | Description | Status |
|---|---|---|---|---|---|---|
| date | TEXT | YES | NO | NO | Trading date of the recorded index close. | DEFINED |
| index_name | TEXT | YES | NO | NO | Name of the benchmark index. | DEFINED |
| close_value | REAL | NO | NO | NO | Closing level of the index in points on the trading date. | DEFINED |

## 3. Financial Metric Validation

### Year-over-Year SIP Inflow Growth

Percentage change in monthly SIP investment inflows compared with the same month of the previous year.

Formula:

YoY Growth (%) = ((Current SIP Inflow - Previous Year SIP Inflow) / Previous Year SIP Inflow) x 100

Validation: Unique match against monthly SIP inflows among four tested financial metrics.

## 4. Definitions Requiring Review

No columns currently marked REVIEW.

-- MUTUAL FUND ANALYTICS PROJECT
-- SQL ANALYTICAL QUERIES
-- Database: SQLite

-- ============================================================
-- Q01_top_10_funds
-- ============================================================
SELECT
    amfi_code,
    scheme_name,
    fund_house,
    category,
    ROUND(return_1yr_pct, 2) AS return_1yr_pct,
    ROUND(return_3yr_pct, 2) AS return_3yr_pct,
    ROUND(return_5yr_pct, 2) AS return_5yr_pct
FROM scheme_performance
ORDER BY scheme_performance.return_3yr_pct DESC,
         amfi_code
LIMIT 10;


-- ============================================================
-- Q02_fund_house_returns
-- ============================================================
SELECT
    fund_house,
    COUNT(*) AS total_schemes,
    ROUND(AVG(return_1yr_pct), 2)
        AS avg_1yr_return_pct,
    ROUND(AVG(return_3yr_pct), 2)
        AS avg_3yr_return_pct,
    ROUND(AVG(return_5yr_pct), 2)
        AS avg_5yr_return_pct,
    ROUND(AVG(sharpe_ratio), 3)
        AS avg_sharpe_ratio
FROM scheme_performance
GROUP BY fund_house
ORDER BY avg_3yr_return_pct DESC;


-- ============================================================
-- Q03_latest_aum_fund_house
-- ============================================================
WITH ranked_aum AS (

    SELECT
        date,
        fund_house,
        aum_crore,
        aum_lakh_crore,
        num_schemes,

        ROW_NUMBER() OVER (
            PARTITION BY fund_house
            ORDER BY date DESC
        ) AS row_num

    FROM aum_by_fund_house
)

SELECT
    fund_house,
    date AS latest_date,
    ROUND(aum_crore, 2) AS aum_crore,
    ROUND(aum_lakh_crore, 3)
        AS aum_lakh_crore,
    num_schemes

FROM ranked_aum

WHERE row_num = 1

ORDER BY ranked_aum.aum_crore DESC;


-- ============================================================
-- Q04_monthly_sip_growth
-- ============================================================
WITH sip_analysis AS (

    SELECT
        month,
        sip_inflow_crore,
        yoy_growth_pct,

        LAG(sip_inflow_crore, 1)
        OVER (ORDER BY month)
        AS previous_month_inflow

    FROM monthly_sip_inflows
)

SELECT
    month,

    ROUND(sip_inflow_crore, 2)
        AS current_inflow_crore,

    ROUND(previous_month_inflow, 2)
        AS previous_inflow_crore,

    ROUND(
        (
            sip_inflow_crore - previous_month_inflow
        ) * 100.0
        / NULLIF(previous_month_inflow, 0),
        2
    ) AS monthly_growth_pct,

    ROUND(yoy_growth_pct, 2)
        AS yearly_growth_pct

FROM sip_analysis

ORDER BY month;


-- ============================================================
-- Q05_state_wise_transactions
-- ============================================================
SELECT
    state,

    COUNT(*) AS total_transactions,

    COUNT(DISTINCT investor_id)
        AS unique_investors,

    ROUND(SUM(amount_inr), 2)
        AS total_transaction_value_inr,

    ROUND(AVG(amount_inr), 2)
        AS avg_transaction_inr,

    ROUND(MAX(amount_inr), 2)
        AS highest_transaction_inr

FROM investor_transactions

GROUP BY state

ORDER BY total_transaction_value_inr DESC;


-- ============================================================
-- Q06_sharpe_ratio_ranking
-- ============================================================
WITH ranked_funds AS (

    SELECT
        amfi_code,
        scheme_name,
        fund_house,
        category,
        sharpe_ratio,
        return_3yr_pct,
        risk_grade,

        RANK() OVER (
            ORDER BY sharpe_ratio DESC
        ) AS fund_rank

    FROM scheme_performance
)

SELECT
    fund_rank,
    scheme_name,
    fund_house,
    category,

    ROUND(sharpe_ratio, 3)
        AS sharpe_ratio,

    ROUND(return_3yr_pct, 2)
        AS return_3yr_pct,

    risk_grade

FROM ranked_funds

WHERE fund_rank <= 10

ORDER BY fund_rank, amfi_code;


-- ============================================================
-- Q07_category_net_inflows
-- ============================================================
SELECT
    category,

    COUNT(*) AS total_months,

    ROUND(SUM(net_inflow_crore), 2)
        AS total_net_inflow_crore,

    ROUND(AVG(net_inflow_crore), 2)
        AS avg_monthly_inflow_crore,

    ROUND(MAX(net_inflow_crore), 2)
        AS highest_monthly_inflow,

    ROUND(MIN(net_inflow_crore), 2)
        AS lowest_monthly_inflow,

    SUM(
        CASE
            WHEN net_inflow_crore < 0 THEN 1
            ELSE 0
        END
    ) AS negative_inflow_months

FROM category_inflows

GROUP BY category

ORDER BY total_net_inflow_crore DESC;


-- ============================================================
-- Q08_top_transaction_schemes
-- ============================================================
SELECT

    f.amfi_code,

    f.scheme_name,

    f.fund_house,

    f.category,

    COUNT(*) AS total_transactions,

    COUNT(DISTINCT t.investor_id)
        AS unique_investors,

    ROUND(SUM(t.amount_inr), 2)
        AS total_transaction_value_inr,

    ROUND(AVG(t.amount_inr), 2)
        AS avg_transaction_inr

FROM investor_transactions AS t

INNER JOIN fund_master AS f

ON t.amfi_code = f.amfi_code

GROUP BY
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category

ORDER BY total_transaction_value_inr DESC

LIMIT 10;


-- ============================================================
-- Q09_risk_return_analysis
-- ============================================================
SELECT

    risk_grade,

    COUNT(*) AS total_schemes,

    ROUND(AVG(return_1yr_pct), 2)
        AS avg_1yr_return_pct,

    ROUND(AVG(return_3yr_pct), 2)
        AS avg_3yr_return_pct,

    ROUND(AVG(return_5yr_pct), 2)
        AS avg_5yr_return_pct,

    ROUND(AVG(sharpe_ratio), 3)
        AS avg_sharpe_ratio,

    ROUND(AVG(std_dev_ann_pct), 2)
        AS avg_volatility_pct,

    ROUND(AVG(max_drawdown_pct), 2)
        AS avg_max_drawdown_pct

FROM scheme_performance

GROUP BY risk_grade

ORDER BY avg_3yr_return_pct DESC;


-- ============================================================
-- Q10_historical_nav_growth
-- ============================================================
WITH nav_analysis AS (

    SELECT

        amfi_code,

        date,

        nav,

        ROW_NUMBER() OVER (
            PARTITION BY amfi_code
            ORDER BY date ASC
        ) AS first_record,

        ROW_NUMBER() OVER (
            PARTITION BY amfi_code
            ORDER BY date DESC
        ) AS last_record

    FROM nav_history

),

nav_summary AS (

    SELECT

        amfi_code,

        MIN(date) AS start_date,

        MAX(date) AS end_date,

        MAX(
            CASE
                WHEN first_record = 1 THEN nav
            END
        ) AS starting_nav,

        MAX(
            CASE
                WHEN last_record = 1 THEN nav
            END
        ) AS ending_nav,

        COUNT(*) AS total_nav_records

    FROM nav_analysis

    GROUP BY amfi_code

)

SELECT

    f.amfi_code,

    f.scheme_name,

    f.fund_house,

    f.category,

    n.start_date,

    n.end_date,

    ROUND(n.starting_nav, 4)
        AS starting_nav,

    ROUND(n.ending_nav, 4)
        AS ending_nav,

    ROUND(
        (
            n.ending_nav - n.starting_nav
        ) * 100.0
        / NULLIF(n.starting_nav, 0),
        2
    ) AS nav_growth_pct,

    n.total_nav_records

FROM nav_summary AS n

INNER JOIN fund_master AS f

ON n.amfi_code = f.amfi_code

ORDER BY nav_growth_pct DESC;



-- MUTUAL FUND ANALYTICS DATABASE
-- SQLite Database Schema
-- Day 2 - Database Implementation

PRAGMA foreign_keys = ON;

BEGIN TRANSACTION;

-- TABLE CREATION

CREATE TABLE "fund_master" (
    "amfi_code" TEXT NOT NULL,
    "fund_house" TEXT NOT NULL,
    "scheme_name" TEXT NOT NULL,
    "category" TEXT NOT NULL,
    "sub_category" TEXT NOT NULL,
    "plan" TEXT NOT NULL,
    "launch_date" TEXT NOT NULL,
    "benchmark" TEXT NOT NULL,
    "expense_ratio_pct" REAL NOT NULL CHECK ("expense_ratio_pct" >= 0),
    "exit_load_pct" REAL NOT NULL CHECK ("exit_load_pct" >= 0),
    "min_sip_amount" INTEGER NOT NULL CHECK ("min_sip_amount" >= 0),
    "min_lumpsum_amount" INTEGER NOT NULL CHECK ("min_lumpsum_amount" >= 0),
    "fund_manager" TEXT NOT NULL,
    "risk_category" TEXT NOT NULL,
    "sebi_category_code" TEXT NOT NULL,
    PRIMARY KEY ("amfi_code")
);

CREATE TABLE "nav_history" (
    "amfi_code" TEXT NOT NULL,
    "date" TEXT NOT NULL,
    "nav" REAL NOT NULL CHECK ("nav" > 0),
    PRIMARY KEY ("amfi_code", "date"),
    FOREIGN KEY ("amfi_code") REFERENCES "fund_master" ("amfi_code") ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE "aum_by_fund_house" (
    "date" TEXT NOT NULL,
    "fund_house" TEXT NOT NULL,
    "aum_lakh_crore" REAL NOT NULL CHECK ("aum_lakh_crore" >= 0),
    "aum_crore" INTEGER NOT NULL CHECK ("aum_crore" >= 0),
    "num_schemes" INTEGER NOT NULL CHECK ("num_schemes" >= 0),
    PRIMARY KEY ("date", "fund_house")
);

CREATE TABLE "monthly_sip_inflows" (
    "month" TEXT NOT NULL,
    "sip_inflow_crore" INTEGER NOT NULL CHECK ("sip_inflow_crore" >= 0),
    "active_sip_accounts_crore" REAL NOT NULL,
    "new_sip_accounts_lakh" REAL NOT NULL,
    "sip_aum_lakh_crore" REAL NOT NULL,
    "yoy_growth_pct" REAL,
    PRIMARY KEY ("month")
);

CREATE TABLE "category_inflows" (
    "month" TEXT NOT NULL,
    "category" TEXT NOT NULL,
    "net_inflow_crore" REAL NOT NULL,
    PRIMARY KEY ("month", "category")
);

CREATE TABLE "industry_folio_count" (
    "month" TEXT NOT NULL,
    "total_folios_crore" REAL NOT NULL CHECK ("total_folios_crore" >= 0),
    "equity_folios_crore" REAL NOT NULL,
    "debt_folios_crore" REAL NOT NULL,
    "hybrid_folios_crore" REAL NOT NULL,
    "others_folios_crore" REAL NOT NULL,
    PRIMARY KEY ("month")
);

CREATE TABLE "scheme_performance" (
    "amfi_code" TEXT NOT NULL,
    "scheme_name" TEXT NOT NULL,
    "fund_house" TEXT NOT NULL,
    "category" TEXT NOT NULL,
    "plan" TEXT NOT NULL,
    "return_1yr_pct" REAL NOT NULL,
    "return_3yr_pct" REAL NOT NULL,
    "return_5yr_pct" REAL NOT NULL,
    "benchmark_3yr_pct" REAL NOT NULL,
    "alpha" REAL NOT NULL,
    "beta" REAL NOT NULL,
    "sharpe_ratio" REAL NOT NULL,
    "sortino_ratio" REAL NOT NULL,
    "std_dev_ann_pct" REAL NOT NULL CHECK ("std_dev_ann_pct" >= 0),
    "max_drawdown_pct" REAL NOT NULL,
    "aum_crore" INTEGER NOT NULL CHECK ("aum_crore" >= 0),
    "expense_ratio_pct" REAL NOT NULL CHECK ("expense_ratio_pct" >= 0),
    "morningstar_rating" INTEGER NOT NULL CHECK ("morningstar_rating" BETWEEN 1 AND 5),
    "risk_grade" TEXT NOT NULL,
    PRIMARY KEY ("amfi_code"),
    FOREIGN KEY ("amfi_code") REFERENCES "fund_master" ("amfi_code") ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE "investor_transactions" (
    "transaction_id" INTEGER PRIMARY KEY,
    "investor_id" TEXT NOT NULL,
    "transaction_date" TEXT NOT NULL,
    "amfi_code" TEXT NOT NULL,
    "transaction_type" TEXT NOT NULL,
    "amount_inr" INTEGER NOT NULL CHECK ("amount_inr" > 0),
    "state" TEXT NOT NULL,
    "city" TEXT NOT NULL,
    "city_tier" TEXT NOT NULL,
    "age_group" TEXT NOT NULL,
    "gender" TEXT NOT NULL,
    "annual_income_lakh" REAL NOT NULL CHECK ("annual_income_lakh" >= 0),
    "payment_mode" TEXT NOT NULL,
    "kyc_status" TEXT NOT NULL,
    FOREIGN KEY ("amfi_code") REFERENCES "fund_master" ("amfi_code") ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE "portfolio_holdings" (
    "amfi_code" TEXT NOT NULL,
    "stock_symbol" TEXT NOT NULL,
    "stock_name" TEXT NOT NULL,
    "sector" TEXT NOT NULL,
    "weight_pct" REAL NOT NULL,
    "market_value_cr" REAL NOT NULL,
    "current_price_inr" REAL NOT NULL,
    "portfolio_date" TEXT NOT NULL,
    PRIMARY KEY ("amfi_code", "stock_symbol"),
    FOREIGN KEY ("amfi_code") REFERENCES "fund_master" ("amfi_code") ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE "benchmark_indices" (
    "date" TEXT NOT NULL,
    "index_name" TEXT NOT NULL,
    "close_value" REAL NOT NULL,
    PRIMARY KEY ("date", "index_name")
);

-- INDEX CREATION

CREATE INDEX "idx_fund_master_fund_house" ON "fund_master" ("fund_house");

CREATE INDEX "idx_fund_master_category" ON "fund_master" ("category");

CREATE INDEX "idx_nav_history_date" ON "nav_history" ("date");

CREATE INDEX "idx_aum_by_fund_house_fund_house" ON "aum_by_fund_house" ("fund_house");

CREATE INDEX "idx_category_inflows_category" ON "category_inflows" ("category");

CREATE INDEX "idx_scheme_performance_fund_house" ON "scheme_performance" ("fund_house");

CREATE INDEX "idx_scheme_performance_category" ON "scheme_performance" ("category");

CREATE INDEX "idx_investor_transactions_amfi_code" ON "investor_transactions" ("amfi_code");

CREATE INDEX "idx_investor_transactions_investor_id" ON "investor_transactions" ("investor_id");

CREATE INDEX "idx_investor_transactions_transaction_date" ON "investor_transactions" ("transaction_date");

CREATE INDEX "idx_portfolio_holdings_stock_symbol" ON "portfolio_holdings" ("stock_symbol");

CREATE INDEX "idx_benchmark_indices_index_name" ON "benchmark_indices" ("index_name");

COMMIT;

"""
Mutual Fund Analytics
Centralized Project Configuration
"""

from pathlib import Path

# ==================================================
# PROJECT DIRECTORY
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

# ==================================================
# DATA DIRECTORIES
# ==================================================

DATA_DIR = BASE_DIR / "data"

RAW_DIR = DATA_DIR / "raw"

PROCESSED_DIR = DATA_DIR / "processed"

DB_DIR = DATA_DIR / "db"

# ==================================================
# PROJECT DIRECTORIES
# ==================================================

SCRIPTS_DIR = BASE_DIR / "scripts"

NOTEBOOKS_DIR = BASE_DIR / "notebooks"

REPORTS_DIR = BASE_DIR / "reports"

DOCS_DIR = BASE_DIR / "docs"

SQL_DIR = BASE_DIR / "sql"

DASHBOARD_DIR = BASE_DIR / "dashboard"

BACKUP_DIR = BASE_DIR / "backups"

LOGS_DIR = BASE_DIR / "logs"

SQL_RESULTS_DIR = REPORTS_DIR / "sql_results"

# ==================================================
# DATABASE CONFIGURATION
# ==================================================

DATABASE_NAME = "mutual_fund_analytics.db"

DATABASE_PATH = DB_DIR / DATABASE_NAME

DATABASE_TIMEOUT = 30

# ==================================================
# SQL FILES
# ==================================================

SCHEMA_FILE = SQL_DIR / "schema.sql"

QUERIES_FILE = SQL_DIR / "queries.sql"

# ==================================================
# DOCUMENTATION FILES
# ==================================================

DATA_DICTIONARY_FILE = DOCS_DIR / "data_dictionary.csv"

MARKDOWN_FILE = DOCS_DIR / "data_dictionary.md"

TABLE_SUMMARY_FILE = DOCS_DIR / "table_summary.csv"

RELATIONSHIPS_FILE = DOCS_DIR / "database_relationships.csv"

# ==================================================
# DATASET CONFIGURATION
# ==================================================

RAW_FILE_PATTERN = "[0-9][0-9]_*.csv"

CLEAN_FILE_PATTERN = "clean_*.csv"

CSV_ENCODING = "utf-8-sig"

AMFI_DTYPE = {"amfi_code": "string"}

# ==================================================
# EXPECTED DATASET STRUCTURE
# ==================================================

EXPECTED_DATASETS = 10

EXPECTED_TABLES = 10

EXPECTED_SQL_COLUMNS = 82

# Reference count for the current dataset snapshot
REFERENCE_RECORD_COUNT = 87533

# ==================================================
# CLEANED DATASET TO DATABASE TABLE MAPPING
# ==================================================

TABLE_MAPPING = {

    "clean_fund_master.csv":
        "fund_master",

    "clean_nav.csv":
        "nav_history",

    "clean_aum_by_fund_house.csv":
        "aum_by_fund_house",

    "clean_monthly_sip_inflows.csv":
        "monthly_sip_inflows",

    "clean_category_inflows.csv":
        "category_inflows",

    "clean_industry_folio_count.csv":
        "industry_folio_count",

    "clean_performance.csv":
        "scheme_performance",

    "clean_transactions.csv":
        "investor_transactions",

    "clean_portfolio_holdings.csv":
        "portfolio_holdings",

    "clean_benchmark_indices.csv":
        "benchmark_indices"
}

# ==================================================
# REPORT FILES
# ==================================================

DATABASE_VALIDATION_REPORT = (
    REPORTS_DIR / "database_validation_report.csv"
)

DATABASE_INSERTION_REPORT = (
    REPORTS_DIR / "database_insertion_report.csv"
)

DATA_DICTIONARY_SUMMARY = (
    REPORTS_DIR / "data_dictionary_summary.txt"
)

# ==================================================
# DIRECTORY MANAGEMENT
# ==================================================

def create_directories():

    """Create required output directories."""

    directories = [

        PROCESSED_DIR,
        DB_DIR,
        REPORTS_DIR,
        DOCS_DIR,
        SQL_DIR,
        DASHBOARD_DIR,
        BACKUP_DIR,
        LOGS_DIR,
        SQL_RESULTS_DIR
    ]

    for directory in directories:

        directory.mkdir(
            parents=True,
            exist_ok=True
        )


def get_raw_files():

    """Return all numbered raw CSV datasets."""

    return sorted(
        RAW_DIR.glob(RAW_FILE_PATTERN)
    )


def get_clean_files():

    """Return all cleaned CSV datasets."""

    return sorted(
        PROCESSED_DIR.glob(CLEAN_FILE_PATTERN)
    )


def validate_configuration():

    """Validate required project components."""

    actual_files = {
        file.name for file in get_clean_files()
    }

    expected_files = set(TABLE_MAPPING)

    checks = {

        "Project Directory": BASE_DIR.is_dir(),

        "Raw Directory": RAW_DIR.is_dir(),

        "Processed Directory": PROCESSED_DIR.is_dir(),

        "Database File": DATABASE_PATH.is_file(),

        "Schema File": SCHEMA_FILE.is_file(),

        "Queries File": QUERIES_FILE.is_file(),

        "Data Dictionary": DATA_DICTIONARY_FILE.is_file(),

        "Raw Dataset Count":
            len(get_raw_files()) == EXPECTED_DATASETS,

        "Clean Dataset Count":
            len(get_clean_files()) == EXPECTED_DATASETS,

        "Dataset Filename Mapping":
            actual_files == expected_files,

        "Table Mapping":
            len(TABLE_MAPPING) == EXPECTED_TABLES,

        "Unique Table Names":
            len(set(TABLE_MAPPING.values())) == EXPECTED_TABLES
    }

    return checks


# ==================================================
# STANDALONE EXECUTION
# ==================================================

if __name__ == "__main__":

    create_directories()

    print("PROJECT CONFIGURATION")

    print("Project:", BASE_DIR)

    print("Database:", DATABASE_PATH)

    print("Raw Datasets:", len(get_raw_files()))

    print("Clean Datasets:", len(get_clean_files()))

    checks = validate_configuration()

    for name, status in checks.items():

        print(name, ":", status)

    if all(checks.values()):

        print("CONFIGURATION VERIFIED SUCCESSFULLY!")

    else:

        print("CONFIGURATION REQUIRES REVIEW!")

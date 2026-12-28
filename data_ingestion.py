
# DAY 1 - DATA INGESTION
# Bluestock Fintech Mutual Fund Analytics

"""Load and inspect mutual fund source datasets."""
import pandas as pd
from pathlib import Path

# Step 1: Define dataset folder
folder = Path(__file__).resolve().parent / "data" / "raw"

# Step 2: List all required datasets
datasets = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv"
]

successful = 0
failed = 0

# Step 3: Load each dataset
for filename in datasets:

    print("\n" + "=" * 60)
    print("Dataset:", filename)

    file_path = folder / filename

    try:
        df = pd.read_csv(file_path)

        # Step 4: Display shape
        print("\nDataset Shape:")
        print(df.shape)

        # Step 5: Display column names
        print("\nColumn Names:")
        print(df.columns.tolist())

        # Step 6: Display data types
        print("\nData Types:")
        print(df.dtypes)

        # Step 7: Display first five rows
        print("\nFirst Five Rows:")

        # Step 8: Check missing values
        print("\nMissing Values:")
        print(df.isnull().sum())

        # Step 9: Check duplicate rows
        print("\nDuplicate Rows:")
        print(df.duplicated().sum())

        successful += 1

    except Exception as e:
        print("Error:", e)
        failed += 1

# Step 10: Final summary
print("\n" + "=" * 60)
print("DATA INGESTION SUMMARY")
print("Required Datasets:", len(datasets))
print("Successfully Loaded:", successful)
print("Failed:", failed)

if failed == 0:
    print("Data ingestion completed successfully!")
else:
    print("Data ingestion incomplete. Check errors.")
# STEP 11 - FUND MASTER EXPLORATION

print("\n" + "=" * 60)
print("FUND MASTER EXPLORATION")
print("=" * 60)

fund_master = pd.read_csv(
    folder / "01_fund_master.csv"
)

print("\nTotal Schemes:", len(fund_master))

print("\nUnique Fund Houses:")
print(fund_master["fund_house"].unique())

print("\nUnique Categories:")
print(fund_master["category"].unique())

print("\nUnique Sub-Categories:")
print(fund_master["sub_category"].unique())

print("\nUnique Risk Categories:")
print(fund_master["risk_category"].unique())

print("\nFund Master Exploration Completed!")

# STEP 12 - AMFI CODE VALIDATION

print("\n" + "=" * 60)
print("AMFI CODE VALIDATION")
print("=" * 60)

# Load the two datasets
fund_master = pd.read_csv(
    folder / "01_fund_master.csv",
    dtype={"amfi_code": str}
)

nav_history = pd.read_csv(
    folder / "02_nav_history.csv",
    dtype={"amfi_code": str}
)

# Extract unique AMFI codes
master_codes = set(
    fund_master["amfi_code"].dropna().str.strip()
)

nav_codes = set(
    nav_history["amfi_code"].dropna().str.strip()
)

# Compare AMFI codes
matching_codes = master_codes & nav_codes
missing_codes = master_codes - nav_codes
extra_codes = nav_codes - master_codes

# Display results
print("Total Master Codes:", len(master_codes))
print("Total NAV Codes:", len(nav_codes))
print("Matching Codes:", len(matching_codes))
print("Missing Codes:", len(missing_codes))
print("Extra NAV Codes:", len(extra_codes))

print("\nMissing Scheme Codes:")
print(sorted(missing_codes))

print("\nExtra NAV Scheme Codes:")
print(sorted(extra_codes))

# Calculate validation percentage
validation = (
    len(matching_codes) / len(master_codes) * 100
    if master_codes else 0
)

print(f"\nValidation Percentage: {validation:.2f}%")

if not missing_codes and master_codes:
    print("All master AMFI codes are available in NAV history!")
else:
    print("Data quality issues detected!")

# Create data quality report
report = f"""
BLUESTOCK FINTECH
DAY 1 - DATA QUALITY REPORT

Total Fund Master Records: {len(fund_master)}
Total NAV History Records: {len(nav_history)}

Total Master Codes: {len(master_codes)}
Total NAV Codes: {len(nav_codes)}
Matching Codes: {len(matching_codes)}
Missing Codes: {len(missing_codes)}
Extra NAV Codes: {len(extra_codes)}

Missing Scheme Codes: {sorted(missing_codes)}
Extra NAV Codes: {sorted(extra_codes)}

Validation Percentage: {validation:.2f}%

Master Missing Values:
{fund_master.isnull().sum().to_string()}

NAV Missing Values:
{nav_history.isnull().sum().to_string()}

Master Duplicate Rows:
{fund_master.duplicated().sum()}

NAV Duplicate Rows:
{nav_history.duplicated().sum()}

API Verification Observation:
Scheme code 125497 is described as HDFC Top 100
in the project PDF, but the API returns
SBI Small Cap Fund - Direct Plan - Growth.

See api_scheme_verification.csv for details.
"""

# Save report
report_folder = folder.parent.parent / "reports"
report_folder.mkdir(parents=True, exist_ok=True)

report_path = report_folder / "data_quality_summary.txt"

report_path.write_text(report, encoding="utf-8")

print("\nData Quality Report Saved Successfully!")
print("Report Location:", report_path)

print("\nAMFI Code Validation Completed!")

# STEP 12 - AMFI CODE VALIDATION

print("\n" + "=" * 60)
print("AMFI CODE VALIDATION")
print("=" * 60)

# Load datasets
fund_master = pd.read_csv(
    folder / "01_fund_master.csv",
    dtype={"amfi_code": str}
)

nav_history = pd.read_csv(
    folder / "02_nav_history.csv",
    dtype={"amfi_code": str}
)

# Extract unique AMFI codes
master_codes = set(
    fund_master["amfi_code"].dropna().str.strip()
)

nav_codes = set(
    nav_history["amfi_code"].dropna().str.strip()
)

# Compare AMFI codes
matching_codes = master_codes & nav_codes
missing_codes = master_codes - nav_codes
extra_codes = nav_codes - master_codes

# Display validation results
print("Total Master Codes:", len(master_codes))
print("Total NAV Codes:", len(nav_codes))
print("Matching Codes:", len(matching_codes))
print("Missing Codes:", len(missing_codes))
print("Extra NAV Codes:", len(extra_codes))

print("\nMissing Scheme Codes:")
print(sorted(missing_codes))

print("\nExtra NAV Scheme Codes:")
print(sorted(extra_codes))

# Calculate validation percentage
validation = (
    len(matching_codes) / len(master_codes) * 100
    if master_codes else 0
)

print(f"\nValidation Percentage: {validation:.2f}%")

if not missing_codes and master_codes:
    print("All master AMFI codes are available in NAV history!")
else:
    print("Data quality issues detected!")

# Generate data quality report
report = f"""
BLUESTOCK FINTECH
DAY 1 - DATA QUALITY REPORT

Total Fund Master Records: {len(fund_master)}
Total NAV History Records: {len(nav_history)}

Total Master Codes: {len(master_codes)}
Total NAV Codes: {len(nav_codes)}
Matching Codes: {len(matching_codes)}
Missing Codes: {len(missing_codes)}
Extra NAV Codes: {len(extra_codes)}

Missing Scheme Codes: {sorted(missing_codes)}
Extra NAV Scheme Codes: {sorted(extra_codes)}

Validation Percentage: {validation:.2f}%

Master Missing Values:
{fund_master.isnull().sum().to_string()}

NAV Missing Values:
{nav_history.isnull().sum().to_string()}

Master Duplicate Rows:
{fund_master.duplicated().sum()}

NAV Duplicate Rows:
{nav_history.duplicated().sum()}

API Verification Observation:
Scheme code 125497 is described as HDFC Top 100
in the project PDF, but the actual API returns
SBI Small Cap Fund - Direct Plan - Growth.

See api_scheme_verification.csv for details.
"""

# Create reports folder
report_folder = folder.parent.parent / "reports"
report_folder.mkdir(parents=True, exist_ok=True)

# Save data quality report
report_path = report_folder / "data_quality_summary.txt"

report_path.write_text(report, encoding="utf-8")

print("\nData Quality Report Saved Successfully!")
print("Report Location:", report_path)

print("\nAMFI Code Validation Completed!")

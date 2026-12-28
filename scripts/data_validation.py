
"""
Mutual Fund Analytics
Reusable Data Validation Script
"""

import pandas as pd
import numpy as np
from datetime import datetime

if __package__:
    from . import config
else:
    import config


def validate_data():

    """Validate processed dataset quality."""
    print("=" * 65)
    print("AUTOMATED DATA QUALITY VALIDATION")
    print("=" * 65)

    config.create_directories()

    datasets = {}
    results = []

    expected_files = set(config.TABLE_MAPPING)

    actual_files = {
        file.name
        for file in config.get_clean_files()
    }

    if expected_files != actual_files:

        print("Missing Files:", expected_files - actual_files)
        print("Extra Files:", actual_files - expected_files)

        raise ValueError("Dataset filename mismatch.")

    # Load all cleaned datasets

    for filename, table in config.TABLE_MAPPING.items():

        path = config.PROCESSED_DIR / filename

        df = pd.read_csv(
            path,
            dtype={"amfi_code": "string"},
            encoding=config.CSV_ENCODING
        )

        datasets[table] = df

    print("Datasets Loaded:", len(datasets))

    # Load expected column definitions

    dictionary = pd.read_csv(
        config.DATA_DICTIONARY_FILE,
        encoding=config.CSV_ENCODING,
        keep_default_na=False
    )

    master = datasets["fund_master"]

    master_codes = set(
        master["amfi_code"].dropna().str.strip()
    )

    # Validate each dataset

    for table, df in datasets.items():

        print("\nValidating:", table)

        rows = len(df)
        columns = len(df.columns)

        duplicates = int(df.duplicated().sum())

        # Check expected column names

        expected_columns = set(
            dictionary.loc[
                dictionary["Table Name"] == table,
                "Column Name"
            ]
        )

        actual_columns = set(df.columns)

        # Database-generated transaction ID may be absent
        # from the processed CSV

        if table == "investor_transactions":

            if "transaction_id" not in actual_columns:
                expected_columns.discard("transaction_id")

        schema_errors = len(
            expected_columns.symmetric_difference(
                actual_columns
            )
        )

        # Check missing values and empty strings

        missing_mask = df.isna().copy()

        for col in df.select_dtypes(
            include=["object", "string"]
        ).columns:

            blank = (
                df[col].astype("string")
                .str.strip()
                .eq("")
                .fillna(False)
            )

            missing_mask[col] = (
                missing_mask[col] | blank
            )

        missing = int(missing_mask.sum().sum())

        allowed_missing = 0
        sip_errors = 0

        # Expected SIP YoY missing values

        if table == "monthly_sip_inflows":

            months = pd.to_datetime(
                df["month"],
                errors="coerce"
            )

            periods = months.dt.to_period("M")

            expected_missing = (
                periods.dt.year == 2022
            )

            actual_missing = missing_mask[
                "yoy_growth_pct"
            ]

            allowed_missing = int(
                (expected_missing & actual_missing).sum()
            )

            sip_errors = int(
                (expected_missing != actual_missing).sum()
            )

            sip_errors += int(periods.duplicated().sum())

            if allowed_missing != 12:
                sip_errors += 1

        unexpected_missing = missing - allowed_missing

        # AMFI code validation

        missing_amfi = 0
        invalid_amfi = 0
        duplicate_master_codes = 0

        if "amfi_code" in df.columns:

            codes = df["amfi_code"].str.strip()

            missing_amfi = int(
                missing_mask["amfi_code"].sum()
            )

            invalid_amfi = int(
                (
                    codes.notna()
                    & ~codes.isin(master_codes)
                ).sum()
            )

            if table == "fund_master":

                duplicate_master_codes = int(
                    codes.duplicated().sum()
                )

        # NAV validation

        invalid_nav = 0

        if table == "nav_history":

            nav = pd.to_numeric(
                df["nav"],
                errors="coerce"
            )

            invalid_nav = int(
                (
                    nav.isna()
                    | (nav <= 0)
                    | ~np.isfinite(nav)
                ).sum()
            )

        # Transaction ID validation

        duplicate_transactions = 0

        if table == "investor_transactions":

            if "transaction_id" in df.columns:

                duplicate_transactions = int(
                    df["transaction_id"].duplicated().sum()
                )

        # Date validation

        invalid_dates = 0

        date_columns = [
            "date",
            "month",
            "launch_date",
            "transaction_date",
            "portfolio_date"
        ]

        for col in date_columns:

            if col in df.columns:

                dates = pd.to_datetime(
                    df[col],
                    errors="coerce"
                )

                invalid_dates += int(
                    dates.isna().sum()
                )

        # Final dataset status

        passed = (
            rows > 0
            and schema_errors == 0
            and duplicates == 0
            and unexpected_missing == 0
            and missing_amfi == 0
            and invalid_amfi == 0
            and duplicate_master_codes == 0
            and invalid_nav == 0
            and duplicate_transactions == 0
            and invalid_dates == 0
            and sip_errors == 0
        )

        status = "PASS" if passed else "FAIL"

        results.append({

            "Table": table,
            "Rows": rows,
            "Columns": columns,
            "Schema Errors": schema_errors,
            "Duplicates": duplicates,
            "Total Missing": missing,
            "Allowed Missing": allowed_missing,
            "Unexpected Missing": unexpected_missing,
            "Missing AMFI": missing_amfi,
            "Invalid AMFI": invalid_amfi,
            "Duplicate Master Codes": duplicate_master_codes,
            "Invalid NAV": invalid_nav,
            "Duplicate Transaction IDs": duplicate_transactions,
            "Invalid Dates": invalid_dates,
            "SIP Errors": sip_errors,
            "Status": status
        })

        print("Records:", rows)
        print("Duplicates:", duplicates)
        print("Unexpected Missing:", unexpected_missing)
        print("Status:", status)

    # Generate validation report

    report = pd.DataFrame(results)

    report_path = (
        config.REPORTS_DIR /
        "automated_data_validation.csv"
    )

    report.to_csv(
        report_path,
        index=False,
        encoding="utf-8-sig"
    )

    # Calculate summary

    total_records = int(report["Rows"].sum())

    passed_tables = int(
        (report["Status"] == "PASS").sum()
    )

    failed_tables = int(
        (report["Status"] == "FAIL").sum()
    )

    coverage = round(
        passed_tables / config.EXPECTED_TABLES * 100,
        2
    )

    baseline_match = (
        total_records == config.REFERENCE_RECORD_COUNT
    )

    validation_passed = (
        passed_tables == config.EXPECTED_TABLES
        and failed_tables == 0
        and len(report) == config.EXPECTED_TABLES
    )

    summary = f"""
=================================================================
AUTOMATED DATA VALIDATION SUMMARY
=================================================================

Execution Date: {datetime.now():%Y-%m-%d %H:%M:%S}

Total Datasets: {len(report)}
Total Records: {total_records}
Reference Record Match: {baseline_match}

Total Duplicates: {report["Duplicates"].sum()}
Schema Errors: {report["Schema Errors"].sum()}
Total Missing Values: {report["Total Missing"].sum()}
Allowed Missing Values: {report["Allowed Missing"].sum()}
Unexpected Missing Values: {report["Unexpected Missing"].sum()}

Missing AMFI Codes: {report["Missing AMFI"].sum()}
Invalid AMFI References: {report["Invalid AMFI"].sum()}
Invalid NAV Values: {report["Invalid NAV"].sum()}
Invalid Dates: {report["Invalid Dates"].sum()}
Duplicate Transaction IDs: {report["Duplicate Transaction IDs"].sum()}
SIP Validation Errors: {report["SIP Errors"].sum()}

Passed Datasets: {passed_tables}
Failed Datasets: {failed_tables}
Validation Coverage: {coverage:.2f}%

=================================================================
"""

    print(summary)

    summary_path = (
        config.REPORTS_DIR /
        "automated_data_validation_summary.txt"
    )

    summary_path.write_text(
        summary,
        encoding="utf-8"
    )

    print("Validation CSV Report Saved!")
    print("Validation Summary Saved!")

    if not baseline_match:
        print("WARNING: Record count differs from baseline.")

    if validation_passed:

        print("ALL DATA QUALITY CHECKS PASSED!")

    else:

        print("DATA QUALITY VALIDATION FAILED!")

        print(
            report.loc[
                report["Status"] == "FAIL"
            ].to_string(index=False)
        )

    return validation_passed


if __name__ == "__main__":

    success = validate_data()

    raise SystemExit(0 if success else 1)

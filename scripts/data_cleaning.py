"""Replay notebook cleaning into a fresh comparison folder only."""
import pandas as pd
import numpy as np
import runpy, tempfile, traceback
from pathlib import Path
from contextlib import redirect_stdout

def clean(raw, processed, reports):
    display = print
    # CELL 2 - LOAD ALL DATASETS

    datasets = {}

    files = sorted(raw.glob("[0-9][0-9]_*.csv"))

    for file in files:

        df = pd.read_csv(
            file,
            dtype={"amfi_code": "string"}
        )

        datasets[file.name] = df

        print(f"{file.name}")
        print(f"Rows: {df.shape[0]}")
        print(f"Columns: {df.shape[1]}")
        print("-" * 50)

    print("\nTotal datasets loaded:", len(datasets))

    if len(datasets) == 10:
        print("All 10 datasets loaded successfully!")
    else:
        print("Please check missing datasets.")

    # CELL 3 - DATA QUALITY INSPECTION

    quality_report = []

    for name, df in datasets.items():

        quality_report.append({
            "Dataset": name,
            "Total Rows": len(df),
            "Total Columns": len(df.columns),
            "Missing Values": int(df.isnull().sum().sum()),
            "Duplicate Rows": int(df.duplicated().sum()),
            "Numeric Columns": len(
                df.select_dtypes(include="number").columns
            )
        })

    quality_df = pd.DataFrame(quality_report)

    display(quality_df)

    quality_df.to_csv(
        reports / "day2_before_cleaning.csv",
        index=False
    )

    print("Data quality report saved successfully!")

    # CELL 4 - NAV HISTORY INSPECTION

    nav = datasets["02_nav_history.csv"].copy()

    print("=" * 60)
    print("NAV HISTORY BEFORE CLEANING")
    print("=" * 60)

    print("\nDataset Shape:")
    print(nav.shape)

    print("\nColumn Names:")
    print(nav.columns.tolist())

    print("\nData Types:")
    print(nav.dtypes)

    print("\nMissing Values:")
    print(nav.isnull().sum())

    print("\nDuplicate Rows:")
    print(nav.duplicated().sum())

    print("\nDuplicate AMFI Code and Date:")
    print(nav.duplicated(
        subset=["amfi_code", "date"]
    ).sum())

    print("\nUnique AMFI Codes:")
    print(nav["amfi_code"].nunique())

    print("\nInvalid NAV Values:")

    nav_numeric = pd.to_numeric(
        nav["nav"], errors="coerce"
    )

    print((nav_numeric <= 0).sum())

    print("\nNon-numeric NAV Values:")
    print((nav_numeric.isna() & nav["nav"].notna()).sum())

    print("\nFirst 5 Records:")
    display(nav.head())

    print("\nNAV Inspection Completed!")

    # CELL 5 - NAV DATA CLEANING

    print("=" * 60)
    print("NAV DATA CLEANING STARTED")
    print("=" * 60)

    # Create a working copy
    nav_clean = nav.copy()

    original_rows = len(nav_clean)

    print("Original Rows:", original_rows)

    # Step 1 - Clean AMFI codes
    nav_clean["amfi_code"] = (
        nav_clean["amfi_code"]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

    # Step 2 - Convert date into datetime
    nav_clean["date"] = pd.to_datetime(
        nav_clean["date"],
        errors="coerce"
    )

    # Step 3 - Convert NAV into numeric format
    nav_clean["nav"] = pd.to_numeric(
        nav_clean["nav"],
        errors="coerce"
    )

    # Step 4 - Identify missing or invalid records
    print("\nMissing AMFI Codes:",
          nav_clean["amfi_code"].isna().sum())

    print("Missing or Invalid Dates:",
          nav_clean["date"].isna().sum())

    print("Missing or Invalid NAV:",
          nav_clean["nav"].isna().sum())

    # Step 5 - Remove exact duplicate rows
    before = len(nav_clean)

    nav_clean = nav_clean.drop_duplicates().copy()

    print("\nExact Duplicates Removed:",
          before - len(nav_clean))

    # Step 6 - Sort by AMFI code and date
    nav_clean = nav_clean.sort_values(
        by=["amfi_code", "date"]
    ).reset_index(drop=True)

    # Step 7 - Check remaining duplicate keys
    duplicate_keys = nav_clean.duplicated(
        subset=["amfi_code", "date"],
        keep=False
    )

    print("\nRows with Duplicate Scheme-Date Keys:",
          duplicate_keys.sum())

    # Step 8 - Check invalid NAV values
    invalid_nav = (
        (nav_clean["nav"] <= 0) |
        np.isinf(nav_clean["nav"])
    )

    print("Invalid NAV Values:", invalid_nav.sum())

    # Step 9 - Display cleaning summary
    print("\n" + "=" * 60)
    print("NAV INITIAL CLEANING SUMMARY")
    print("=" * 60)

    print("Original Rows:", original_rows)
    print("Current Rows:", len(nav_clean))
    print("Unique Schemes:",
          nav_clean["amfi_code"].nunique())

    print("Starting Date:", nav_clean["date"].min())
    print("Ending Date:", nav_clean["date"].max())

    print("\nRemaining Missing Values:")
    print(nav_clean.isnull().sum())

    print("\nCleaned Data Preview:")
    display(nav_clean.head())

    print("\nNAV Initial Cleaning Completed!")

    # CELL 6 - HANDLE MISSING AND INVALID NAV VALUES

    print("=" * 60)
    print("NAV ADVANCED CLEANING STARTED")
    print("=" * 60)

    nav_final = nav_clean.copy()

    # Step 1 - Identify invalid AMFI codes and dates
    invalid_keys = (
        nav_final["amfi_code"].isna() |
        nav_final["date"].isna()
    )

    print("Invalid AMFI Codes or Dates:",
          invalid_keys.sum())

    # Save invalid records separately
    nav_final.loc[invalid_keys].to_csv(
        reports / "nav_invalid_keys.csv",
        index=False
    )

    nav_final = nav_final.loc[~invalid_keys].copy()

    # Step 2 - Identify duplicate scheme-date records
    duplicates = nav_final.duplicated(
        subset=["amfi_code", "date"],
        keep=False
    )

    print("Duplicate Scheme-Date Rows:",
          duplicates.sum())

    # Save conflicting duplicates for review
    nav_final.loc[duplicates].to_csv(
        reports / "nav_duplicate_review.csv",
        index=False
    )

    # Step 3 - Identify invalid NAV values
    invalid_nav = (
        (nav_final["nav"] <= 0) |
        np.isinf(nav_final["nav"])
    )

    print("Invalid NAV Values:", invalid_nav.sum())

    # Save invalid NAV records
    nav_final.loc[invalid_nav].to_csv(
        reports / "nav_invalid_values.csv",
        index=False
    )

    # Step 4 - Sort records
    nav_final = nav_final.sort_values(
        by=["amfi_code", "date"]
    ).reset_index(drop=True)

    # Step 5 - Check missing NAV values
    print("\nMissing NAV Before Filling:",
          nav_final["nav"].isna().sum())

    # Step 6 - Forward-fill missing weekend NAV values
    # Only proceed if there are no conflicting records
    if not duplicates.any() and not invalid_nav.any():

        weekend = nav_final["date"].dt.dayofweek >= 5

        previous_nav = nav_final.groupby(
            "amfi_code"
        )["nav"].ffill()

        fill_mask = nav_final["nav"].isna() & weekend

        nav_final.loc[fill_mask, "nav"] = (
            previous_nav.loc[fill_mask]
        )

        print("Weekend forward-fill completed!")

    else:
        print("Review duplicate or invalid records first.")

    # Step 7 - Final validation
    print("\n" + "=" * 60)
    print("NAV VALIDATION REPORT")
    print("=" * 60)

    print("Total Rows:", len(nav_final))

    print("Unique AMFI Codes:",
          nav_final["amfi_code"].nunique())

    print("Missing NAV Values:",
          nav_final["nav"].isna().sum())

    print("Duplicate Records:",
          nav_final.duplicated(
              subset=["amfi_code", "date"]
          ).sum())

    print("Zero or Negative NAV:",
          (nav_final["nav"] <= 0).sum())

    print("Minimum NAV:", nav_final["nav"].min())
    print("Maximum NAV:", nav_final["nav"].max())

    print("\nFirst 5 Records:")
    display(nav_final.head())

    print("\nNAV Advanced Cleaning Check Completed!")

    # CELL 7 - FINAL NAV VALIDATION AND SAVING

    print("=" * 60)
    print("FINAL NAV VALIDATION")
    print("=" * 60)

    # Step 1 - Validation checks
    missing_nav = nav_final["nav"].isna().sum()

    missing_dates = nav_final["date"].isna().sum()

    missing_codes = nav_final["amfi_code"].isna().sum()

    duplicate_count = nav_final.duplicated(
        subset=["amfi_code", "date"]
    ).sum()

    invalid_nav_count = (
        (nav_final["nav"] <= 0) |
        np.isinf(nav_final["nav"])
    ).sum()

    # Step 2 - Display validation results
    print("Original Rows:", len(nav))
    print("Cleaned Rows:", len(nav_final))
    print("Removed Rows:", len(nav) - len(nav_final))
    print("Unique AMFI Codes:",
          nav_final["amfi_code"].nunique())

    print("Missing NAV:", missing_nav)
    print("Missing Dates:", missing_dates)
    print("Missing AMFI Codes:", missing_codes)
    print("Duplicate Records:", duplicate_count)
    print("Invalid NAV Values:", invalid_nav_count)

    # Step 3 - Save validation report
    validation_report = pd.DataFrame({
        "Metric": [
            "Original Rows",
            "Cleaned Rows",
            "Removed Rows",
            "Unique AMFI Codes",
            "Missing NAV",
            "Missing Dates",
            "Missing AMFI Codes",
            "Duplicate Records",
            "Invalid NAV Values"
        ],
        "Value": [
            len(nav),
            len(nav_final),
            len(nav) - len(nav_final),
            nav_final["amfi_code"].nunique(),
            missing_nav,
            missing_dates,
            missing_codes,
            duplicate_count,
            invalid_nav_count
        ]
    })

    validation_report.to_csv(
        reports / "nav_validation_report.csv",
        index=False
    )

    print("\nValidation Report Saved Successfully!")

    # Step 4 - Save cleaned NAV dataset
    if (
        not nav_final.empty
        and missing_nav == 0
        and missing_dates == 0
        and missing_codes == 0
        and duplicate_count == 0
        and invalid_nav_count == 0
        and not invalid_keys.any()
    ):

        nav_final.to_csv(
            processed / "clean_nav.csv",
            index=False
        )

        print("\n" + "=" * 60)
        print("NAV VALIDATION PASSED!")
        print("Clean NAV Dataset Saved Successfully!")
        print("File Location:", processed / "clean_nav.csv")
        print("=" * 60)

    else:
        print("\nNAV VALIDATION FAILED!")
        print("Some records require further review.")
        print("Clean NAV file was not written by this cell.")

    # Step 5 - Preview cleaned dataset
    display(nav_final.head())

    # CELL 8 - VERIFY CLEANED NAV FILE

    nav_path = processed / "clean_nav.csv"

    if nav_path.exists():

        saved_nav = pd.read_csv(
            nav_path,
            dtype={"amfi_code": "string"},
            parse_dates=["date"]
        )

        print("Clean NAV File Found!")
        print("File Location:", nav_path)
        print("Total Rows:", len(saved_nav))
        print("Total Columns:", len(saved_nav.columns))
        print("Unique Schemes:",
              saved_nav["amfi_code"].nunique())

        print("Starting Date:", saved_nav["date"].min())
        print("Ending Date:", saved_nav["date"].max())

        pd.testing.assert_frame_equal(
            saved_nav.reset_index(drop=True),
            nav_final.reset_index(drop=True),
            check_dtype=False
        )

        print("\nSaved data matches cleaned data!")
        print("NAV File Verification Successful!")

    else:
        print("Clean NAV File Not Found!")
        print("Please check Cell 7 output.")

    # CELL 9 - INVESTOR TRANSACTIONS INSPECTION

    print("=" * 60)
    print("INVESTOR TRANSACTIONS INSPECTION")
    print("=" * 60)

    # Find transaction dataset automatically
    transaction_files = [
        name for name in datasets
        if "transaction" in name.lower()
    ]

    print("Transaction Files:", transaction_files)

    if len(transaction_files) == 1:

        transactions = datasets[
            transaction_files[0]
        ].copy()

        print("\nDataset Shape:")
        print(transactions.shape)

        print("\nColumn Names:")
        print(transactions.columns.tolist())

        print("\nData Types:")
        print(transactions.dtypes)

        print("\nMissing Values:")
        print(transactions.isnull().sum())

        print("\nDuplicate Records:")
        print(transactions.duplicated().sum())

        print("\nUnique Values Per Column:")
        print(transactions.nunique())

        print("\nStatistical Summary:")
        display(transactions.describe())

        print("\nFirst 5 Records:")
        display(transactions.head())

        print("\nInvestor Transaction Inspection Completed!")

    else:
        print("Please verify the transaction filename.")
        print(list(datasets.keys()))

    # CELL 10 - INITIAL INVESTOR TRANSACTION CLEANING

    print("=" * 60)
    print("INVESTOR TRANSACTION CLEANING STARTED")
    print("=" * 60)

    # Step 1 - Create working copy
    txn_clean = transactions.copy()

    original_txn_rows = len(txn_clean)

    print("Original Rows:", original_txn_rows)

    # Step 2 - Standardize column names
    txn_clean.columns = (
        txn_clean.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    if not txn_clean.columns.is_unique:
        raise ValueError("Duplicate column names after standardization")

    print("\nColumn Names:")
    print(txn_clean.columns.tolist())

    # Step 3 - Remove unnecessary spaces
    text_columns = txn_clean.select_dtypes(
        include=["object", "string"]
    ).columns

    for col in text_columns:
        txn_clean[col] = (
            txn_clean[col]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    print("\nText Cleaning Completed!")

    # Step 4 - Check duplicate records
    duplicate_count = txn_clean.duplicated().sum()

    print("\nDuplicate Records:", duplicate_count)

    # Save potential duplicates for review
    duplicate_records = txn_clean[
        txn_clean.duplicated(keep=False)
    ]

    duplicate_records.to_csv(
        reports / "transaction_duplicate_review.csv",
        index=False
    )

    # Step 5 - Check missing values
    print("\nMissing Values:")
    print(txn_clean.isnull().sum())

    # Step 6 - Identify date columns
    date_columns = [
        col for col in txn_clean.columns
        if "date" in col
    ]

    print("\nDate Columns:", date_columns)

    # Step 7 - Identify numeric columns
    numeric_columns = txn_clean.select_dtypes(
        include="number"
    ).columns.tolist()

    print("\nNumeric Columns:", numeric_columns)

    # Step 8 - Check transaction types
    for col in txn_clean.columns:
        if "type" in col:
            print(f"\nUnique Values in {col}:")
            print(txn_clean[col].value_counts(dropna=False))

    # Step 9 - Generate quality report
    txn_report = pd.DataFrame({
        "Column": txn_clean.columns,
        "Data Type": txn_clean.dtypes.astype(str).values,
        "Missing Values": txn_clean.isnull().sum().values,
        "Unique Values": txn_clean.nunique().values
    })

    display(txn_report)

    txn_report.to_csv(
        reports / "transaction_quality_report.csv",
        index=False
    )

    print("\nTransaction Quality Report Saved!")

    # Step 10 - Display preview
    print("\nFirst 5 Records:")
    display(txn_clean.head())

    print("\n" + "=" * 60)
    print("INITIAL TRANSACTION CLEANING COMPLETED!")
    print("=" * 60)

    # CELL 11 - ADVANCED TRANSACTION CLEANING AND VALIDATION

    print("=" * 60)
    print("ADVANCED TRANSACTION CLEANING STARTED")
    print("=" * 60)

    # Step 1 - Create working copy
    txn_final = txn_clean.copy()

    print("Original Rows:", len(txn_final))
    print("Column Names:", txn_final.columns.tolist())

    # Step 2 - Convert date columns
    for col in date_columns:

        converted = pd.to_datetime(
            txn_final[col],
            errors="coerce"
        )

        invalid_dates = (
            converted.isna() & txn_final[col].notna()
        )

        print(f"\nInvalid Dates in {col}:",
              invalid_dates.sum())

        if not invalid_dates.any():
            txn_final[col] = converted
            print(f"{col} converted successfully!")
        else:
            print(f"{col} requires manual review.")

    # Step 3 - Standardize AMFI codes
    if "amfi_code" in txn_final.columns:

        txn_final["amfi_code"] = (
            txn_final["amfi_code"]
            .astype("string")
            .str.strip()
        )

        valid_codes = nav_final["amfi_code"].dropna().unique()

        unmatched_codes = txn_final[
            ~txn_final["amfi_code"].isin(valid_codes)
        ]

        print("\nUnique AMFI Codes:",
              txn_final["amfi_code"].nunique())

        print("Unmatched AMFI Records:",
              len(unmatched_codes))

        unmatched_codes.to_csv(
            reports / "transaction_unmatched_amfi.csv",
            index=False
        )

    # Step 4 - Validate financial columns
    financial_columns = [
        "amount",
        "transaction_amount",
        "investment_amount",
        "units",
        "nav",
        "nav_at_transaction",
        "purchase_nav"
    ]

    for col in financial_columns:

        if col in txn_final.columns:

            numeric_values = pd.to_numeric(
                txn_final[col],
                errors="coerce"
            )

            invalid_numeric = (
                numeric_values.isna() &
                txn_final[col].notna()
            )

            print(f"\nColumn: {col}")
            print("Missing Values:", numeric_values.isna().sum())
            print("Invalid Numeric Values:", invalid_numeric.sum())
            print("Negative Values:", (numeric_values < 0).sum())
            print("Zero Values:", (numeric_values == 0).sum())
            print("Infinite Values:", np.isinf(numeric_values).sum())
            print("Minimum Value:", numeric_values.min())
            print("Maximum Value:", numeric_values.max())

            if not invalid_numeric.any():
                txn_final[col] = numeric_values

    # Step 5 - Standardize transaction types
    for col in ["transaction_type", "txn_type"]:

        if col in txn_final.columns:

            txn_final[col] = (
                txn_final[col]
                .astype("string")
                .str.strip()
                .str.upper()
            )

            print("\nTransaction Types:")
            print(txn_final[col].value_counts(dropna=False))

    # Step 6 - Check duplicate transaction IDs
    for col in ["transaction_id", "txn_id"]:

        if col in txn_final.columns:

            duplicate_ids = txn_final[
                txn_final[col].notna() &
                txn_final.duplicated(subset=[col], keep=False)
            ]

            print("\nRows with Duplicate Transaction IDs:",
                  len(duplicate_ids))

            duplicate_ids.to_csv(
                reports / f"duplicate_{col}_review.csv",
                index=False
            )

    # Step 7 - Check missing values
    print("\nRemaining Missing Values:")
    print(txn_final.isnull().sum())

    # Step 8 - Generate validation report
    txn_validation = pd.DataFrame({
        "Column": txn_final.columns,
        "Data Type": txn_final.dtypes.astype(str).values,
        "Missing Values": txn_final.isnull().sum().values,
        "Unique Values": txn_final.nunique().values
    })

    txn_validation.to_csv(
        reports / "transaction_validation_report.csv",
        index=False
    )

    # Step 9 - Display final summary
    print("\n" + "=" * 60)
    print("TRANSACTION CLEANING SUMMARY")
    print("=" * 60)

    print("Original Rows:", len(transactions))
    print("Current Rows:", len(txn_final))
    print("Total Columns:", len(txn_final.columns))
    print("Duplicate Rows:", txn_final.duplicated().sum())
    print("Total Missing Values:",
          txn_final.isnull().sum().sum())

    display(txn_validation)

    print("\nFirst 5 Records:")
    display(txn_final.head())

    print("\nTransaction Validation Report Saved!")
    print("ADVANCED TRANSACTION CHECK COMPLETED!")

    # CELL 12B - CORRECTED TRANSACTION VALIDATION

    print("=" * 60)
    print("FINAL INVESTOR TRANSACTION VALIDATION")
    print("=" * 60)

    # Step 1 - Create working copy
    txn_corrected = txn_final.copy()

    issues = []

    # Step 2 - Validate required columns
    required_columns = [
        "investor_id",
        "transaction_date",
        "amfi_code",
        "transaction_type",
        "amount_inr",
        "state",
        "city",
        "city_tier",
        "age_group",
        "gender",
        "annual_income_lakh",
        "payment_mode",
        "kyc_status"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in txn_corrected.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    print("All 13 Required Columns Found!")

    # Step 3 - Convert transaction dates
    txn_corrected["transaction_date"] = pd.to_datetime(
        txn_corrected["transaction_date"],
        errors="coerce"
    )

    # Step 4 - Convert financial columns
    txn_corrected["amount_inr"] = pd.to_numeric(
        txn_corrected["amount_inr"],
        errors="coerce"
    )

    txn_corrected["annual_income_lakh"] = pd.to_numeric(
        txn_corrected["annual_income_lakh"],
        errors="coerce"
    )

    # Step 5 - Standardize AMFI codes
    txn_corrected["amfi_code"] = (
        txn_corrected["amfi_code"]
        .astype("string")
        .str.strip()
    )

    # Step 6 - Standardize categorical columns
    category_columns = [
        "transaction_type",
        "payment_mode",
        "kyc_status"
    ]

    for col in category_columns:

        txn_corrected[col] = (
            txn_corrected[col]
            .astype("string")
            .str.strip()
            .str.upper()
        )

    # Step 7 - Check missing values
    missing_values = int(
        txn_corrected.isnull().sum().sum()
    )

    # Step 8 - Check duplicate rows
    duplicate_rows = int(
        txn_corrected.duplicated().sum()
    )

    # Step 9 - Validate AMFI codes
    valid_codes = nav_final["amfi_code"].dropna().unique()

    unmatched = int(
        (~txn_corrected["amfi_code"].isin(valid_codes)).sum()
    )

    # Step 10 - Validate transaction amounts
    negative_amounts = int(
        (txn_corrected["amount_inr"] < 0).sum()
    )

    zero_amounts = int(
        (txn_corrected["amount_inr"] == 0).sum()
    )

    infinite_amounts = int(
        np.isinf(txn_corrected["amount_inr"]).sum()
    )

    # Step 11 - Validate annual income
    invalid_income = int(
        (
            (txn_corrected["annual_income_lakh"] < 0) |
            np.isinf(txn_corrected["annual_income_lakh"])
        ).sum()
    )

    # Step 12 - Sort transactions
    txn_corrected = txn_corrected.sort_values(
        by=["investor_id", "transaction_date"]
    ).reset_index(drop=True)

    # Step 13 - Display validation summary
    print("\n" + "=" * 60)
    print("TRANSACTION VALIDATION SUMMARY")
    print("=" * 60)

    print("Original Rows:", len(transactions))
    print("Cleaned Rows:", len(txn_corrected))
    print("Total Columns:", len(txn_corrected.columns))

    print("Unique Investors:",
          txn_corrected["investor_id"].nunique())

    print("Unique AMFI Codes:",
          txn_corrected["amfi_code"].nunique())

    print("Missing Values:", missing_values)
    print("Duplicate Rows:", duplicate_rows)
    print("Unmatched AMFI Codes:", unmatched)
    print("Negative Amounts:", negative_amounts)
    print("Zero Amounts:", zero_amounts)
    print("Infinite Amounts:", infinite_amounts)
    print("Invalid Annual Income:", invalid_income)

    print("\nStarting Date:",
          txn_corrected["transaction_date"].min())

    print("Ending Date:",
          txn_corrected["transaction_date"].max())

    # Step 14 - Transaction type analysis
    print("\nTRANSACTION TYPES:")
    print(txn_corrected["transaction_type"].value_counts(
        dropna=False
    ))

    print("\nPAYMENT MODES:")
    print(txn_corrected["payment_mode"].value_counts(
        dropna=False
    ))

    print("\nKYC STATUS:")
    print(txn_corrected["kyc_status"].value_counts(
        dropna=False
    ))

    # Step 15 - Identify validation issues
    if txn_corrected.empty:
        issues.append("Dataset is empty")

    if len(txn_corrected) != len(transactions):
        issues.append("Row count changed")

    if missing_values > 0:
        issues.append("Missing values require review")

    if duplicate_rows > 0:
        issues.append("Duplicate transactions require review")

    if unmatched > 0:
        issues.append("Unmatched AMFI codes")

    if negative_amounts > 0:
        issues.append("Negative transaction amounts require review")

    if zero_amounts > 0:
        issues.append("Zero transaction amounts require review")

    if infinite_amounts > 0:
        issues.append("Infinite transaction amounts")

    if invalid_income > 0:
        issues.append("Invalid annual income")

    # Step 16 - Save validation report
    final_txn_report = pd.DataFrame({
        "Metric": [
            "Original Rows",
            "Cleaned Rows",
            "Total Columns",
            "Unique Investors",
            "Unique AMFI Codes",
            "Missing Values",
            "Duplicate Rows",
            "Unmatched AMFI Codes",
            "Negative Amounts",
            "Zero Amounts",
            "Infinite Amounts",
            "Invalid Annual Income",
            "Validation Issues"
        ],
        "Value": [
            len(transactions),
            len(txn_corrected),
            len(txn_corrected.columns),
            txn_corrected["investor_id"].nunique(),
            txn_corrected["amfi_code"].nunique(),
            missing_values,
            duplicate_rows,
            unmatched,
            negative_amounts,
            zero_amounts,
            infinite_amounts,
            invalid_income,
            len(issues)
        ]
    })

    final_txn_report.to_csv(
        reports / "final_transaction_validation.csv",
        index=False
    )

    print("\nValidation Report Saved Successfully!")

    # Step 17 - Save cleaned transaction dataset
    print("\n" + "=" * 60)

    if len(issues) == 0:

        txn_path = processed / "clean_transactions.csv"

        txn_corrected.to_csv(
            txn_path,
            index=False
        )

        txn_final = txn_corrected.copy()

        print("TRANSACTION VALIDATION PASSED!")
        print("Clean Transactions Saved Successfully!")
        print("File Location:", txn_path)
        print("Total Records Saved:", len(txn_final))

    else:

        print("TRANSACTION VALIDATION REQUIRES REVIEW!")

        for number, issue in enumerate(issues, start=1):
            print(f"{number}. {issue}")

        print("Clean transaction file was not written.")

    print("=" * 60)

    # Step 18 - Display preview
    display(txn_corrected.head())

    # CELL 13 - SCHEME PERFORMANCE INSPECTION

    print("=" * 60)
    print("SCHEME PERFORMANCE DATASET INSPECTION")
    print("=" * 60)

    # Step 1 - Display available datasets
    print("\nAVAILABLE DATASETS:")

    for name in datasets.keys():
        print(name)

    # Step 2 - Find performance dataset
    performance_files = [
        name for name in datasets
        if "performance" in name.lower()
    ]

    print("\nPerformance Files:", performance_files)

    # Step 3 - Load performance dataset
    if len(performance_files) == 1:

        performance = datasets[
            performance_files[0]
        ].copy()

        print("\nDataset Loaded Successfully!")

        # Step 4 - Dataset structure
        print("\nTotal Rows:", len(performance))
        print("Total Columns:", len(performance.columns))

        print("\nALL COLUMN NAMES:")

        for i, col in enumerate(performance.columns, 1):
            print(f"{i}. {col}")

        # Step 5 - Data types
        print("\nDATA TYPES:")
        print(performance.dtypes)

        # Step 6 - Missing values
        print("\nMISSING VALUES:")
        print(performance.isnull().sum())

        print("\nTotal Missing Values:",
              performance.isnull().sum().sum())

        # Step 7 - Duplicate records
        print("\nDuplicate Records:",
              performance.duplicated().sum())

        # Step 8 - AMFI code validation
        if "amfi_code" in performance.columns:

            print("\nUnique AMFI Codes:",
                  performance["amfi_code"].nunique())

            unmatched = performance[
                ~performance["amfi_code"].isin(
                    nav_final["amfi_code"]
                )
            ]

            print("Unmatched AMFI Records:",
                  len(unmatched))

        # Step 9 - Statistical summary
        print("\nSTATISTICAL SUMMARY:")
        display(performance.describe(include="all"))

        # Step 10 - Generate inspection report
        performance_report = pd.DataFrame({
            "Column": performance.columns,
            "Data Type": performance.dtypes.astype(str).values,
            "Missing Values": performance.isnull().sum().values,
            "Unique Values": performance.nunique().values
        })

        display(performance_report)

        performance_report.to_csv(
            reports / "performance_quality_report.csv",
            index=False
        )

        print("\nPerformance Quality Report Saved!")

        # Step 11 - Preview records
        print("\nFIRST 5 RECORDS:")
        display(performance.head())

        # Step 12 - Display important results
        print("\n" + "=" * 60)
        print("PERFORMANCE INSPECTION SUMMARY")
        print("=" * 60)

        print("File Name:", performance_files[0])
        print("Total Rows:", len(performance))
        print("Total Columns:", len(performance.columns))
        print("Missing Values:",
              performance.isnull().sum().sum())
        print("Duplicate Rows:",
              performance.duplicated().sum())

        print("\nCOLUMN LIST:")
        print(performance.columns.tolist())

        print("\nSCHEME PERFORMANCE INSPECTION COMPLETED!")

    else:

        print("Please verify the performance dataset filename.")

    # CELL 13A - QUICK PERFORMANCE DATASET CHECK

    print("File Name:", performance_files[0])

    print("Total Rows:", len(performance))

    print("Total Columns:", len(performance.columns))

    print("\nCOLUMN LIST:")
    print(performance.columns.tolist())

    print("\nMISSING VALUES:")
    print(performance.isnull().sum())

    print("\nDuplicate Rows:",
          performance.duplicated().sum())

    print("\nDATA TYPES:")
    print(performance.dtypes)

    print("\nFIRST 3 RECORDS:")
    display(performance.head(3))


    # CELL 14 - SCHEME PERFORMANCE DATA CLEANING

    print("=" * 60)
    print("SCHEME PERFORMANCE CLEANING STARTED")
    print("=" * 60)

    # Step 1 - Create working copy
    performance_clean = performance.copy()

    original_performance_rows = len(performance_clean)

    print("Original Rows:", original_performance_rows)
    print("Original Columns:", len(performance_clean.columns))

    # Step 2 - Standardize column names
    performance_clean.columns = (
        performance_clean.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    # Step 3 - Clean text columns
    text_columns = [
        "amfi_code",
        "scheme_name",
        "fund_house",
        "category",
        "plan",
        "risk_grade"
    ]

    for col in text_columns:

        performance_clean[col] = (
            performance_clean[col]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    print("\nText Columns Cleaned Successfully!")

    # Step 4 - Convert financial columns into numeric
    numeric_columns = [
        "return_1yr_pct",
        "return_3yr_pct",
        "return_5yr_pct",
        "benchmark_3yr_pct",
        "alpha",
        "beta",
        "sharpe_ratio",
        "sortino_ratio",
        "std_dev_ann_pct",
        "max_drawdown_pct",
        "aum_crore",
        "expense_ratio_pct",
        "morningstar_rating"
    ]

    conversion_errors = {}

    for col in numeric_columns:

        original_values = performance_clean[col].copy()

        converted_values = pd.to_numeric(
            original_values,
            errors="coerce"
        )

        conversion_errors[col] = int(
            (converted_values.isna() &
             original_values.notna()).sum()
        )

        performance_clean[col] = converted_values

    print("Numeric Conversion Completed!")

    print("Total Conversion Errors:",
          sum(conversion_errors.values()))

    # Step 5 - Check missing values
    print("\nMISSING VALUES:")

    print(performance_clean.isnull().sum().to_string())

    total_missing = int(
        performance_clean.isnull().sum().sum()
    )

    print("\nTotal Missing Values:", total_missing)

    # Step 6 - Check duplicate records
    duplicate_rows = int(
        performance_clean.duplicated().sum()
    )

    duplicate_amfi = int(
        performance_clean.duplicated(
            subset=["amfi_code"]
        ).sum()
    )

    print("\nDuplicate Rows:", duplicate_rows)
    print("Duplicate AMFI Codes:", duplicate_amfi)

    # Step 7 - Validate AMFI codes against NAV dataset
    valid_amfi_codes = set(
        nav_final["amfi_code"].dropna()
    )

    performance_codes = set(
        performance_clean["amfi_code"].dropna()
    )

    unmatched_codes = performance_codes - valid_amfi_codes
    missing_schemes = valid_amfi_codes - performance_codes

    print("\nUnique AMFI Codes:",
          len(performance_codes))

    print("Unmatched AMFI Codes:",
          len(unmatched_codes))

    print("Missing NAV Schemes:",
          len(missing_schemes))

    # Step 8 - Check infinite values
    infinite_values = int(
        np.isinf(
            performance_clean[numeric_columns]
        ).sum().sum()
    )

    print("Infinite Values:", infinite_values)

    # Step 9 - Sort by AMFI code
    performance_clean = performance_clean.sort_values(
        by="amfi_code"
    ).reset_index(drop=True)

    # Step 10 - Generate cleaning report
    performance_cleaning_report = pd.DataFrame({
        "Column": performance_clean.columns,
        "Data Type": performance_clean.dtypes.astype(str).values,
        "Missing Values": performance_clean.isnull().sum().values,
        "Unique Values": performance_clean.nunique().values,
        "Conversion Errors": [
            conversion_errors.get(col, 0)
            for col in performance_clean.columns
        ]
    })

    performance_cleaning_report.to_csv(
        reports / "performance_cleaning_report.csv",
        index=False
    )

    print("\nPerformance Cleaning Report Saved!")

    # Step 11 - Display cleaned dataset
    print("\nCLEANED DATA PREVIEW:")
    display(performance_clean.head())

    # Step 12 - Final summary
    print("\n" + "=" * 60)
    print("SCHEME PERFORMANCE CLEANING SUMMARY")
    print("=" * 60)

    print("Original Rows:", original_performance_rows)
    print("Cleaned Rows:", len(performance_clean))
    print("Total Columns:", len(performance_clean.columns))
    print("Unique AMFI Codes:", len(performance_codes))
    print("Missing Values:", total_missing)
    print("Duplicate Rows:", duplicate_rows)
    print("Duplicate AMFI Codes:", duplicate_amfi)
    print("Unmatched AMFI Codes:", len(unmatched_codes))
    print("Missing NAV Schemes:", len(missing_schemes))
    print("Infinite Values:", infinite_values)
    print("Conversion Errors:", sum(conversion_errors.values()))

    print("\nSCHEME PERFORMANCE CLEANING COMPLETED!")

    # CELL 15 - FINANCIAL METRICS VALIDATION

    print("=" * 60)
    print("FINANCIAL METRICS VALIDATION STARTED")
    print("=" * 60)

    # Step 1 - Create a working copy
    performance_final = performance_clean.copy()

    # Step 2 - Validate AUM
    invalid_aum = int(
        (performance_final["aum_crore"] <= 0).sum()
    )

    # Step 3 - Validate expense ratio
    invalid_expense = int(
        (performance_final["expense_ratio_pct"] < 0).sum()
    )

    # Step 4 - Validate Morningstar ratings
    invalid_ratings = int(
        (~performance_final["morningstar_rating"]
         .isin([1, 2, 3, 4, 5])).sum()
    )

    # Step 5 - Validate standard deviation
    invalid_std = int(
        (performance_final["std_dev_ann_pct"] < 0).sum()
    )

    # Step 6 - Check maximum drawdown
    invalid_drawdown = int(
        (performance_final["max_drawdown_pct"].abs() > 100).sum()
    )

    # Step 7 - Check missing values
    missing_count = int(
        performance_final.isnull().sum().sum()
    )

    # Step 8 - Check duplicate records
    duplicate_count = int(
        performance_final.duplicated().sum()
    )

    duplicate_codes = int(
        performance_final.duplicated(
            subset=["amfi_code"]
        ).sum()
    )

    # Step 9 - Check infinite values
    infinite_count = int(
        np.isinf(
            performance_final[numeric_columns]
        ).sum().sum()
    )

    # Step 10 - Validate AMFI codes
    nav_codes = set(
        nav_final["amfi_code"].dropna()
    )

    scheme_codes = set(
        performance_final["amfi_code"].dropna()
    )

    unmatched_count = len(scheme_codes - nav_codes)
    missing_scheme_count = len(nav_codes - scheme_codes)

    # Step 11 - Display financial statistics
    print("\nFINANCIAL STATISTICS")
    print("=" * 60)

    print("Total Schemes:", len(performance_final))

    print("Total Fund Houses:",
          performance_final["fund_house"].nunique())

    print("Total Categories:",
          performance_final["category"].nunique())

    print("Total AUM (Crores):",
          round(performance_final["aum_crore"].sum(), 2))

    print("Average Expense Ratio:",
          round(performance_final["expense_ratio_pct"].mean(), 2))

    print("Average 1 Year Return:",
          round(performance_final["return_1yr_pct"].mean(), 2))

    print("Average 3 Year Return:",
          round(performance_final["return_3yr_pct"].mean(), 2))

    print("Average 5 Year Return:",
          round(performance_final["return_5yr_pct"].mean(), 2))

    print("Average Sharpe Ratio:",
          round(performance_final["sharpe_ratio"].mean(), 2))

    # Step 12 - Display rating distribution
    print("\nMORNINGSTAR RATING DISTRIBUTION:")

    print(
        performance_final["morningstar_rating"]
        .value_counts(dropna=False)
        .sort_index()
    )

    # Step 13 - Display risk distribution
    print("\nRISK GRADE DISTRIBUTION:")

    print(
        performance_final["risk_grade"]
        .value_counts(dropna=False)
    )

    # Step 14 - Create validation report
    performance_checks = {
        "Missing Values": missing_count,
        "Duplicate Rows": duplicate_count,
        "Duplicate AMFI Codes": duplicate_codes,
        "Unmatched AMFI Codes": unmatched_count,
        "Missing NAV Schemes": missing_scheme_count,
        "Invalid AUM": invalid_aum,
        "Invalid Expense Ratio": invalid_expense,
        "Invalid Morningstar Ratings": invalid_ratings,
        "Invalid Standard Deviation": invalid_std,
        "Invalid Maximum Drawdown": invalid_drawdown,
        "Infinite Values": infinite_count,
        "Conversion Errors": sum(conversion_errors.values()),
        "Row Count Mismatch": int(
            len(performance_final) != len(performance)
        )
    }

    financial_validation_report = pd.DataFrame({
        "Validation Metric": list(performance_checks.keys()),
        "Issue Count": list(performance_checks.values())
    })

    financial_validation_report["Status"] = (
        financial_validation_report["Issue Count"]
        .apply(lambda x: "PASS" if x == 0 else "REVIEW")
    )

    # Step 15 - Save report
    financial_validation_report.to_csv(
        reports / "performance_validation_report.csv",
        index=False
    )

    print("\nFinancial Validation Report Saved!")

    # Step 16 - Display validation summary
    print("\n" + "=" * 60)
    print("FINANCIAL VALIDATION SUMMARY")
    print("=" * 60)

    for metric, count in performance_checks.items():
        print(f"{metric}: {count}")

    print("\nTotal Rows:", len(performance_final))
    print("Total Columns:", len(performance_final.columns))
    print("Unique AMFI Codes:", len(scheme_codes))

    # Step 17 - Final validation decision
    performance_passed = (
        all(count == 0 for count in performance_checks.values())
        and not performance_final.empty
    )

    print("\n" + "=" * 60)

    if performance_passed:
        print("FINANCIAL VALIDATION PASSED!")
        print("Dataset is ready for saving.")
    else:
        print("FINANCIAL VALIDATION REQUIRES REVIEW!")

    print("=" * 60)

    # CELL 16 - SAVE AND VERIFY CLEANED SCHEME PERFORMANCE

    print("=" * 60)
    print("SAVING CLEANED SCHEME PERFORMANCE DATASET")
    print("=" * 60)

    # Step 1 - Check previous validation status
    if not performance_passed:
        raise ValueError("Complete financial validation first.")

    # Step 2 - Define output file location
    performance_path = processed / "clean_performance.csv"

    # Step 3 - Save cleaned dataset
    performance_final.to_csv(
        performance_path,
        index=False
    )

    print("\nClean Performance Dataset Saved Successfully!")
    print("File Location:", performance_path)

    # Step 4 - Reload saved dataset
    saved_performance = pd.read_csv(
        performance_path,
        dtype={"amfi_code": "string"}
    )

    print("\nDataset Reloaded Successfully!")

    # Step 5 - Verify saved data matches cleaned data
    pd.testing.assert_frame_equal(
        saved_performance.reset_index(drop=True),
        performance_final.reset_index(drop=True),
        check_dtype=False,
        check_exact=False,
        rtol=1e-10,
        atol=1e-10
    )

    print("Saved Data Matches Cleaned Data!")

    # Step 6 - Display dataset summary
    print("\n" + "=" * 60)
    print("SCHEME PERFORMANCE FINAL SUMMARY")
    print("=" * 60)

    print("Original Rows:", len(performance))
    print("Saved Rows:", len(saved_performance))
    print("Total Columns:", len(saved_performance.columns))

    print("Unique AMFI Codes:",
          saved_performance["amfi_code"].nunique())

    print("Total Fund Houses:",
          saved_performance["fund_house"].nunique())

    print("Total Categories:",
          saved_performance["category"].nunique())

    print("Missing Values:",
          saved_performance.isnull().sum().sum())

    print("Duplicate Rows:",
          saved_performance.duplicated().sum())

    print("File Size (KB):",
          round(performance_path.stat().st_size / 1024, 2))

    # Step 7 - Display cleaned records
    print("\nFIRST 5 RECORDS:")
    display(saved_performance.head())

    # Step 8 - Verify all three processed datasets
    print("\n" + "=" * 60)
    print("PROCESSED DATASETS VERIFICATION")
    print("=" * 60)

    cleaned_files = [
        "clean_nav.csv",
        "clean_transactions.csv",
        "clean_performance.csv"
    ]

    dataset_summary = []

    for filename in cleaned_files:

        file_path = processed / filename

        if file_path.exists():

            temp_df = pd.read_csv(
                file_path,
                dtype={"amfi_code": "string"}
            )

            dataset_summary.append({
                "Dataset": filename,
                "Rows": len(temp_df),
                "Columns": len(temp_df.columns),
                "Missing Values": int(
                    temp_df.isnull().sum().sum()
                ),
                "Duplicate Rows": int(
                    temp_df.duplicated().sum()
                ),
                "Status": "File Found"
            })

        else:

            dataset_summary.append({
                "Dataset": filename,
                "Rows": 0,
                "Columns": 0,
                "Missing Values": None,
                "Duplicate Rows": None,
                "Status": "File Missing"
            })

    # Step 9 - Create combined summary report
    cleaning_summary = pd.DataFrame(dataset_summary)

    display(cleaning_summary)

    cleaning_summary.to_csv(
        reports / "day2_cleaning_summary.csv",
        index=False
    )

    # Step 10 - Final verification
    print("\n" + "=" * 60)

    print("Total Datasets Found:",
          (cleaning_summary["Status"] == "File Found").sum())

    print("Total Records:",
          cleaning_summary["Rows"].sum())

    print("Total Missing Values:",
          cleaning_summary["Missing Values"].sum())

    print("Total Duplicate Rows:",
          cleaning_summary["Duplicate Rows"].sum())

    print("\nDay 2 Cleaning Summary Report Saved!")

    expected_rows = [46000, 32778, 40]

    if (
        (cleaning_summary["Status"] == "File Found").all()
        and cleaning_summary["Rows"].tolist() == expected_rows
        and cleaning_summary["Missing Values"].sum() == 0
        and cleaning_summary["Duplicate Rows"].sum() == 0
    ):

        print("ALL THREE DATASET CHECKS PASSED!")
        print("SCHEME PERFORMANCE CLEANING COMPLETED!")

    else:
        print("DATASET VERIFICATION REQUIRES REVIEW!")

    print("=" * 60)

    # CELL 17 - REMAINING DATASETS INSPECTION

    print("=" * 65)
    print("REMAINING DATASETS INSPECTION")
    print("=" * 65)

    # Step 1 - Identify completed datasets
    completed_datasets = [
        "02_nav_history.csv",
        "07_scheme_performance.csv",
        "08_investor_transactions.csv"
    ]

    # Step 2 - Identify remaining datasets
    remaining_datasets = {
        name: df.copy()
        for name, df in datasets.items()
        if name not in completed_datasets
    }

    print("\nTotal Original Datasets:", len(datasets))
    print("Completed Datasets:", len(completed_datasets))
    print("Remaining Datasets:", len(remaining_datasets))

    # Step 3 - Create inspection report
    remaining_report = []

    for name, df in remaining_datasets.items():

        print("\n" + "=" * 65)
        print("DATASET:", name)
        print("=" * 65)

        print("Total Rows:", len(df))
        print("Total Columns:", len(df.columns))

        print("\nColumn Names:")
        print(df.columns.tolist())

        print("\nData Types:")
        print(df.dtypes.to_string())

        print("\nMissing Values:")
        print(df.isnull().sum().to_string())

        missing = int(df.isnull().sum().sum())
        duplicates = int(df.duplicated().sum())

        print("\nTotal Missing Values:", missing)
        print("Duplicate Rows:", duplicates)

        # Step 4 - Validate AMFI codes where available
        unique_codes = None
        unmatched_codes = None

        if "amfi_code" in df.columns:

            codes = (
                df["amfi_code"]
                .astype("string")
                .str.strip()
            )

            unique_codes = codes.nunique()

            unmatched_codes = int(
                (~codes.isin(nav_final["amfi_code"])).sum()
            )

            print("Unique AMFI Codes:", unique_codes)
            print("Unmatched AMFI Records:", unmatched_codes)

        # Step 5 - Check numerical infinite values
        numeric_df = df.select_dtypes(include="number")

        infinite_values = int(
            np.isinf(numeric_df).sum().sum()
        )

        print("Infinite Values:", infinite_values)

        # Step 6 - Determine preliminary status
        if (
            missing == 0
            and duplicates == 0
            and infinite_values == 0
            and unmatched_codes in [0, None]
            and not df.empty
        ):
            status = "PASS"
        else:
            status = "REVIEW"

        # Step 7 - Store inspection results
        remaining_report.append({
            "Dataset": name,
            "Rows": len(df),
            "Columns": len(df.columns),
            "Missing Values": missing,
            "Duplicate Rows": duplicates,
            "Infinite Values": infinite_values,
            "Unique AMFI Codes": unique_codes,
            "Unmatched AMFI Records": unmatched_codes,
            "Status": status
        })

    # Step 8 - Create summary DataFrame
    remaining_summary = pd.DataFrame(remaining_report)

    # Step 9 - Save inspection report
    remaining_summary.to_csv(
        reports / "remaining_datasets_inspection.csv",
        index=False
    )

    print("\nRemaining Dataset Inspection Report Saved!")

    # Step 10 - Display final summary
    print("\n" + "=" * 65)
    print("REMAINING DATASETS FINAL SUMMARY")
    print("=" * 65)

    display(remaining_summary)

    print("\nTotal Datasets Inspected:",
          len(remaining_summary))

    print("Total Records:",
          remaining_summary["Rows"].sum())

    print("Total Missing Values:",
          remaining_summary["Missing Values"].sum())

    print("Total Duplicate Rows:",
          remaining_summary["Duplicate Rows"].sum())

    print("Total Infinite Values:",
          remaining_summary["Infinite Values"].sum())

    print("Datasets Passed:",
          (remaining_summary["Status"] == "PASS").sum())

    print("Datasets Requiring Review:",
          (remaining_summary["Status"] == "REVIEW").sum())

    # Step 11 - Print compact dataset structure
    print("\n" + "=" * 65)
    print("DATASET NAMES AND COLUMN LISTS")
    print("=" * 65)

    for name, df in remaining_datasets.items():

        print(f"\n{name}")
        print(df.columns.tolist())

    print("\nREMAINING DATASETS INSPECTION COMPLETED!")

    # CELL 17A - QUICK DATASET SUMMARY

    print("=" * 60)
    print("REMAINING DATASETS SUMMARY")
    print("=" * 60)

    for name, df in remaining_datasets.items():

        print("\nFile:", name)
        print("Rows:", len(df))
        print("Columns:", df.columns.tolist())
        print("Missing Values:", df.isnull().sum().sum())
        print("Duplicates:", df.duplicated().sum())

    print("\n" + "=" * 60)
    print("FINAL VALIDATION SUMMARY")
    print("=" * 60)

    print("Total Datasets:", len(remaining_summary))

    print("Total Records:",
          remaining_summary["Rows"].sum())

    print("Missing Values:",
          remaining_summary["Missing Values"].sum())

    print("Duplicate Rows:",
          remaining_summary["Duplicate Rows"].sum())

    print("Datasets Passed:",
          (remaining_summary["Status"] == "PASS").sum())

    print("Datasets Requiring Review:",
          (remaining_summary["Status"] == "REVIEW").sum())

    display(remaining_summary)

    # CELL 18 - MONTHLY SIP INFLOWS ANALYSIS

    print("=" * 60)
    print("MONTHLY SIP INFLOWS ANALYSIS")
    print("=" * 60)

    # Step 1 - Load SIP dataset
    sip = remaining_datasets[
        "04_monthly_sip_inflows.csv"
    ].copy()

    print("Total Rows:", len(sip))
    print("Total Columns:", len(sip.columns))

    # Step 2 - Check missing values
    print("\nMISSING VALUES BY COLUMN:")

    print(sip.isnull().sum().to_string())

    # Step 3 - Identify columns with missing values
    missing_columns = sip.columns[
        sip.isnull().any()
    ].tolist()

    print("\nColumns With Missing Values:")
    print(missing_columns)

    # Step 4 - Display missing records
    missing_records = sip[
        sip.isnull().any(axis=1)
    ]

    print("\nRECORDS WITH MISSING VALUES:")

    display(missing_records)

    # Step 5 - Inspect monthly data
    print("\nFIRST 15 MONTHS:")

    display(
        sip[
            ["month", "sip_inflow_crore", "yoy_growth_pct"]
        ].head(15)
    )

    # Step 6 - Save missing value report
    missing_records.to_csv(
        reports / "sip_missing_values_report.csv",
        index=False
    )

    # Step 7 - Check remaining dataset names
    print("\nALL REMAINING DATASET NAMES:")

    for name in remaining_datasets.keys():
        print(name)

    # Step 8 - Final summary
    print("\n" + "=" * 60)
    print("SIP MISSING VALUE SUMMARY")
    print("=" * 60)

    print("Total Records:", len(sip))

    print("Missing Columns:", missing_columns)

    print("Total Missing Values:",
          sip.isnull().sum().sum())

    print("Missing YoY Values:",
          sip["yoy_growth_pct"].isnull().sum())

    print("Months With Missing YoY:",
          sip.loc[
              sip["yoy_growth_pct"].isnull(),
              "month"
          ].tolist())

    print("Month Data Type:", sip["month"].dtype)

    print("\nSIP ANALYSIS COMPLETED!")

    # CELL 19 - CLEAN AND SAVE REMAINING 7 DATASETS

    print("=" * 65)
    print("REMAINING DATASETS CLEANING STARTED")
    print("=" * 65)

    # Step 1 - Define output filenames
    output_names = {
        "01_fund_master.csv":
            "clean_fund_master.csv",

        "03_aum_by_fund_house.csv":
            "clean_aum_by_fund_house.csv",

        "04_monthly_sip_inflows.csv":
            "clean_monthly_sip_inflows.csv",

        "05_category_inflows.csv":
            "clean_category_inflows.csv",

        "06_industry_folio_count.csv":
            "clean_industry_folio_count.csv",

        "09_portfolio_holdings.csv":
            "clean_portfolio_holdings.csv",

        "10_benchmark_indices.csv":
            "clean_benchmark_indices.csv"
    }

    # Step 2 - Create storage containers
    cleaned_remaining = {}
    remaining_cleaning_report = []

    processed.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)

    # Step 3 - Process each dataset
    for filename, original_df in remaining_datasets.items():

        print("\n" + "=" * 65)
        print("Processing:", filename)
        print("=" * 65)

        df = original_df.copy()

        original_rows = len(df)
        issues = []
        expected_missing = 0

        # Step 4 - Standardize column names
        df.columns = (
            df.columns
            .str.strip()
            .str.lower()
            .str.replace(" ", "_", regex=False)
        )

        if not df.columns.is_unique:
            raise ValueError(
                f"Duplicate column names in {filename}"
            )

        # Step 5 - Clean text columns
        text_cols = df.select_dtypes(
            include=["object", "string"]
        ).columns

        for col in text_cols:

            df[col] = (
                df[col]
                .astype("string")
                .str.strip()
                .replace("", pd.NA)
            )

        # Step 6 - Standardize AMFI codes
        if "amfi_code" in df.columns:

            df["amfi_code"] = (
                df["amfi_code"]
                .astype("string")
                .str.strip()
            )

            unmatched = int(
                (~df["amfi_code"].isin(
                    nav_final["amfi_code"]
                )).sum()
            )

            print("Unmatched AMFI Codes:", unmatched)

            if unmatched > 0:
                issues.append("Unmatched AMFI codes")

        # Step 7 - Convert date columns
        for col in ["date", "launch_date"]:

            if col in df.columns:

                converted = pd.to_datetime(
                    df[col],
                    errors="coerce"
                )

                if converted.isna().any():
                    issues.append(
                        f"Invalid or missing dates in {col}"
                    )
                else:
                    df[col] = converted.dt.strftime(
                        "%Y-%m-%d"
                    )

        # Step 8 - Standardize month columns
        if "month" in df.columns:

            month_values = pd.to_datetime(
                df["month"],
                format="%Y-%m",
                errors="coerce"
            )

            if month_values.isna().any():
                issues.append("Invalid month format")
            else:
                df["month"] = month_values.dt.strftime(
                    "%Y-%m"
                )

        # Step 9 - Special handling for SIP dataset
        if filename == "04_monthly_sip_inflows.csv":

            df = df.sort_values(
                "month"
            ).reset_index(drop=True)

            expected_months = pd.period_range(
                start="2022-01",
                periods=48,
                freq="M"
            ).astype(str).tolist()

            expected_missing_months = [
                f"2022-{month:02d}"
                for month in range(1, 13)
            ]

            actual_missing_months = df.loc[
                df["yoy_growth_pct"].isna(),
                "month"
            ].tolist()

            if df["month"].tolist() != expected_months:
                issues.append(
                    "Monthly coverage requires review"
                )

            elif actual_missing_months == expected_missing_months:

                expected_missing = 12

                print("Expected YoY missing values: 12")
                print("First-year YoY values preserved as NULL.")

            else:
                issues.append(
                    "Unexpected YoY missing pattern"
                )

        # Step 10 - Check duplicate rows
        duplicates = int(df.duplicated().sum())

        if duplicates > 0:
            issues.append("Duplicate rows detected")

        # Step 11 - Check missing values
        total_missing = int(df.isnull().sum().sum())

        unexpected_missing = total_missing - expected_missing

        if unexpected_missing != 0:
            issues.append("Unexpected missing values")

        # Step 12 - Check infinite values
        numeric_df = df.select_dtypes(include="number")

        infinite_count = int(
            np.isinf(numeric_df).sum().sum()
        )

        if infinite_count > 0:
            issues.append("Infinite values detected")

        # Step 13 - Validate record count
        if df.empty:
            issues.append("Empty dataset")

        if len(df) != original_rows:
            issues.append("Row count changed")

        # Step 14 - Validate fund master
        if filename == "01_fund_master.csv":

            if df["amfi_code"].duplicated().any():
                issues.append("Duplicate fund master codes")

            if set(df["amfi_code"]) != set(
                nav_final["amfi_code"].dropna()
            ):
                issues.append("Fund master coverage mismatch")

        # Step 15 - Save cleaned dataset
        output_file = output_names[filename]

        if len(issues) == 0:

            output_path = processed / output_file

            df.to_csv(
                output_path,
                index=False
            )

            cleaned_remaining[output_file] = df

            status = "SAVED"

            print("Original Rows:", original_rows)
            print("Cleaned Rows:", len(df))
            print("Total Columns:", len(df.columns))
            print("Missing Values:", total_missing)
            print("Expected Missing:", expected_missing)
            print("Duplicate Rows:", duplicates)
            print("File Saved:", output_file)

        else:

            status = "REVIEW"

            print("Dataset Requires Review!")

            for issue in issues:
                print("-", issue)

        # Step 16 - Store report
        remaining_cleaning_report.append({
            "Original Dataset": filename,
            "Cleaned Dataset": output_file,
            "Original Rows": original_rows,
            "Cleaned Rows": len(df),
            "Columns": len(df.columns),
            "Missing Values": total_missing,
            "Expected Missing": expected_missing,
            "Unexpected Missing": unexpected_missing,
            "Duplicate Rows": duplicates,
            "Infinite Values": infinite_count,
            "Status": status,
            "Issues": "; ".join(issues)
        })

    # Step 17 - Generate cleaning report
    remaining_final_report = pd.DataFrame(
        remaining_cleaning_report
    )

    remaining_final_report.to_csv(
        reports / "remaining_datasets_cleaning_report.csv",
        index=False
    )

    # Step 18 - Display final report
    print("\n" + "=" * 65)
    print("REMAINING DATASETS CLEANING SUMMARY")
    print("=" * 65)

    display(remaining_final_report)

    saved_count = int(
        (remaining_final_report["Status"] == "SAVED").sum()
    )

    review_count = int(
        (remaining_final_report["Status"] == "REVIEW").sum()
    )

    print("\nTotal Datasets:", len(remaining_final_report))

    print("Successfully Saved:", saved_count)

    print("Datasets Requiring Review:", review_count)

    print("Total Records Processed:",
          remaining_final_report["Cleaned Rows"].sum())

    print("Expected Missing Values:",
          remaining_final_report["Expected Missing"].sum())

    print("Unexpected Missing Values:",
          remaining_final_report["Unexpected Missing"].sum())

    print("Total Duplicate Rows:",
          remaining_final_report["Duplicate Rows"].sum())

    print("\nCleaning Report Saved Successfully!")

    print("\n" + "=" * 65)

    if (
        saved_count == 7
        and review_count == 0
        and set(remaining_datasets) == set(output_names)
    ):

        print("ALL 7 DATASETS CLEANED AND SAVED!")
        print("READY FOR FINAL DATASET VERIFICATION!")

    else:

        print("SOME DATASETS REQUIRE REVIEW!")

        display(
            remaining_final_report[
                remaining_final_report["Status"] == "REVIEW"
            ][["Original Dataset", "Issues"]]
        )

    print("=" * 65)
    if saved_count != 7 or review_count:
        raise ValueError("Remaining datasets require review")

def main():
    cfg = runpy.run_path(str(Path(__file__).with_name("config.py")))
    folder = Path(tempfile.mkdtemp(prefix="check_", dir=cfg["REPORTS_DIR"]))
    stage = folder / "processed"
    stage.mkdir()
    print("Check folder:", folder)
    with (folder / "cleaning.log").open("w", encoding="utf8") as log, redirect_stdout(log):
        try:
            clean(cfg["RAW_DIR"], stage, folder)
        except Exception:
            traceback.print_exc(file=log)
            raise
    for name in cfg["TABLE_MAPPING"]:
        def read(path):
            return pd.read_csv(path / name, dtype=str, keep_default_na=False)
        pd.testing.assert_frame_equal(read(stage), read(cfg["PROCESSED_DIR"]))
        print("MATCH:", name)
    print("ALL 10 CLEANED FILES MATCH")

if __name__ == "__main__":
    main()

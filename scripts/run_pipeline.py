
"""
Mutual Fund Analytics
Automated Data Processing Pipeline
"""

import subprocess
import sys
import os
import time
import json
import sqlite3
import logging
import argparse

from datetime import datetime
from contextlib import closing

if __package__:
    from . import config
else:
    import config


def execute_script(filename):

    """Execute a configured pipeline script."""
    script_path = config.SCRIPTS_DIR / filename

    if not script_path.is_file():
        raise FileNotFoundError(filename)

    environment = os.environ.copy()

    environment["PYTHONIOENCODING"] = "utf-8"

    result = subprocess.run(

        [sys.executable, str(script_path)],

        cwd=config.BASE_DIR,

        capture_output=True,

        text=True,

        encoding="utf-8",

        errors="replace",

        env=environment
    )

    logging.info(result.stdout)

    if result.stderr:
        logging.warning(result.stderr)

    if result.returncode != 0:

        raise RuntimeError(
            f"{filename} execution failed."
        )

    return result.stdout


def run_pipeline():

    """Execute the project pipeline and track its results."""
    start_time = time.perf_counter()

    config.create_directories()

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    log_file = (
        config.LOGS_DIR /
        f"pipeline_{timestamp}.log"
    )

    logging.basicConfig(

        level=logging.INFO,

        format="%(asctime)s | %(levelname)s | %(message)s",

        handlers=[
            logging.FileHandler(
                log_file,
                encoding="utf-8"
            ),
            logging.StreamHandler(sys.stdout)
        ],

        force=True
    )

    passed_steps = 0
    total_steps = 5
    total_records = 0
    total_tables = 0
    error_message = None
    success = False
    step_results = []

    try:

        print("=" * 65)

        print("MUTUAL FUND ANALYTICS PIPELINE")

        print("=" * 65)

        # STEP 1 - CONFIGURATION

        logging.info("STEP 1 - CONFIGURATION VERIFICATION")

        checks = config.validate_configuration()

        for name, status in checks.items():

            logging.info(
                "%s: %s",
                name,
                "PASS" if status else "FAIL"
            )

        if not all(checks.values()):

            raise ValueError(
                "Configuration validation failed."
            )

        passed_steps += 1

        step_results.append(
            "Configuration Verification: PASS"
        )

        # STEP 2 - DATA CLEANING

        logging.info("STEP 2 - DATA CLEANING")

        output = execute_script(
            "data_cleaning.py"
        )

        matched_files = [

            line.split("MATCH:", 1)[1].strip()

            for line in output.splitlines()

            if line.startswith("MATCH:")
        ]

        expected_files = set(
            config.TABLE_MAPPING.keys()
        )

        if (
            len(matched_files) != 10
            or set(matched_files) != expected_files
            or "ALL 10 CLEANED FILES MATCH" not in output
        ):

            raise ValueError(
                "Cleaned dataset comparison failed."
            )

        passed_steps += 1

        step_results.append(
            "Data Cleaning Comparison: PASS"
        )

        logging.info(
            "ALL 10 CLEANED DATASETS MATCHED!"
        )

        # STEP 3 - VALIDATION AND DATABASE LOADING

        logging.info(
            "STEP 3 - DATA VALIDATION AND DATABASE LOADING"
        )

        output = execute_script(
            "database_loader.py"
        )

        # Database loader already executes data validation

        if "ALL DATA QUALITY CHECKS PASSED!" not in output:

            raise ValueError(
                "Data validation failed."
            )

        if "ALL DATABASE CHECKS PASSED!" not in output:

            raise ValueError(
                "Database loading failed."
            )

        passed_steps += 1

        step_results.append(
            "Validation and Database Loading: PASS"
        )

        # STEP 4 - DATABASE VERIFICATION

        logging.info(
            "STEP 4 - DATABASE VERIFICATION"
        )

        database_path = (
            config.DB_DIR /
            "mutual_fund_analytics_test.db"
        )

        if not database_path.is_file():

            raise FileNotFoundError(
                "Test database missing."
            )

        uri = (
            database_path.resolve().as_uri()
            + "?mode=ro"
        )

        with closing(
            sqlite3.connect(uri, uri=True)
        ) as conn:

            tables = {

                row[0]

                for row in conn.execute(
                    "SELECT name FROM sqlite_master "
                    "WHERE type='table' "
                    "AND name NOT LIKE 'sqlite_%'"
                ).fetchall()
            }

            total_tables = len(tables)

            if tables != set(
                config.TABLE_MAPPING.values()
            ):

                raise ValueError(
                    "Database table verification failed."
                )

            for table in sorted(tables):

                safe_table = (
                    '"' + table.replace('"', '""') + '"'
                )

                count = conn.execute(
                    f"SELECT COUNT(*) FROM {safe_table}"
                ).fetchone()[0]

                total_records += count

                logging.info(
                    "%s: %s records",
                    table,
                    count
                )

            integrity = conn.execute(
                "PRAGMA integrity_check"
            ).fetchall()

            foreign_key_errors = conn.execute(
                "PRAGMA foreign_key_check"
            ).fetchall()

            if integrity != [("ok",)]:

                raise ValueError(
                    "Database integrity check failed."
                )

            if foreign_key_errors:

                raise ValueError(
                    "Foreign key violations detected."
                )

            if total_records == 0:

                raise ValueError(
                    "Database contains zero records."
                )

        passed_steps += 1

        step_results.append(
            "Database Verification: PASS"
        )

        # STEP 5 - REPORT VERIFICATION

        logging.info(
            "STEP 5 - REPORT VERIFICATION"
        )

        required_reports = [

            "automated_data_validation.csv",

            "automated_data_validation_summary.txt",

            "automated_database_insertion.csv",

            "automated_database_loader_summary.txt"
        ]

        for filename in required_reports:

            report = config.REPORTS_DIR / filename

            if (
                not report.is_file()
                or report.stat().st_size == 0
            ):

                raise FileNotFoundError(
                    f"Missing or empty report: {filename}"
                )

            logging.info(
                "Report Verified: %s",
                filename
            )

        passed_steps += 1

        step_results.append(
            "Report Verification: PASS"
        )

        success = True

    except Exception as error:

        error_message = str(error)

        logging.exception(
            "Pipeline execution failed."
        )

    # FINAL EXECUTION SUMMARY

    execution_time = round(
        time.perf_counter() - start_time,
        2
    )

    coverage = round(
        passed_steps / total_steps * 100,
        2
    )

    status = "SUCCESS" if success else "FAILED"

    baseline_match = (
        total_records ==
        config.REFERENCE_RECORD_COUNT
    )

    summary = {

        "Project": "Mutual Fund Analytics",

        "Execution Date": datetime.now().isoformat(),

        "Pipeline Status": status,

        "Total Steps": total_steps,

        "Passed Steps": passed_steps,

        "Completion Percentage": coverage,

        "Total Tables": total_tables,

        "Total Records": total_records,

        "Reference Record Match": baseline_match,

        "Execution Time Seconds": execution_time,

        "Steps": step_results,

        "Error": error_message
    }

    json_path = (
        config.REPORTS_DIR /
        "pipeline_execution_report.json"
    )

    json_path.write_text(
        json.dumps(summary, indent=4),
        encoding="utf-8"
    )

    summary_text = f"""
=================================================================
AUTOMATED PIPELINE EXECUTION SUMMARY
=================================================================

Project: Mutual Fund Analytics

Pipeline Status: {status}

Total Pipeline Steps: {total_steps}
Passed Steps: {passed_steps}
Completion Percentage: {coverage:.2f}%

Total Database Tables: {total_tables}
Total Database Records: {total_records}
Reference Record Match: {baseline_match}

Execution Time: {execution_time} seconds

Error: {error_message}

=================================================================
"""

    summary_path = (
        config.REPORTS_DIR /
        "pipeline_execution_summary.txt"
    )

    summary_path.write_text(
        summary_text,
        encoding="utf-8"
    )

    print(summary_text)

    if success:

        print("AUTOMATED PIPELINE COMPLETED SUCCESSFULLY!")

    else:

        print("AUTOMATED PIPELINE FAILED!")

    return success


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--check",
        action="store_true"
    )

    args = parser.parse_args()

    if args.check:

        checks = config.validate_configuration()

        for name, status in checks.items():

            print(
                name,
                ":",
                "PASS" if status else "FAIL"
            )

        if all(checks.values()):

            print("PIPELINE CONFIGURATION VERIFIED!")

            raise SystemExit(0)

        else:

            raise SystemExit(1)

    success = run_pipeline()

    raise SystemExit(0 if success else 1)

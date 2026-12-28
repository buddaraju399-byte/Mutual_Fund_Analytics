
"""
Mutual Fund Analytics
Reusable SQLite Database Loader
"""

import sqlite3
import pandas as pd
import os
import tempfile

from pathlib import Path
from datetime import datetime

if __package__:
    from . import config
    from .data_validation import validate_data
else:
    import config
    from data_validation import validate_data


def quote_name(name):

    """Safely quote an SQLite identifier."""
    return '"' + name.replace('"', '""') + '"'


def load_database():

    """Load processed datasets into SQLite."""
    print("=" * 65)
    print("AUTOMATED DATABASE LOADING")
    print("=" * 65)

    config.create_directories()

    # Validate data before insertion

    print("\nRunning Pre-Insertion Validation...")

    if not validate_data():

        raise ValueError(
            "Data validation failed. Insertion stopped."
        )

    print("Pre-Insertion Validation Passed!")

    # Separate test database

    test_db = (
        config.DB_DIR /
        "mutual_fund_analytics_test.db"
    )

    if test_db.resolve() == config.DATABASE_PATH.resolve():
        raise ValueError("Original database protection failed.")

    # Create temporary database

    fd, temp_name = tempfile.mkstemp(
        prefix="loader_",
        suffix=".db",
        dir=config.DB_DIR
    )

    os.close(fd)

    temp_db = Path(temp_name)

    conn = None

    try:

        conn = sqlite3.connect(
            temp_db,
            timeout=config.DATABASE_TIMEOUT
        )

        conn.execute("PRAGMA foreign_keys = ON")

        # Read existing SQL schema

        schema = config.SCHEMA_FILE.read_text(
            encoding="utf-8-sig"
        )

        conn.executescript(schema)

        conn.execute("PRAGMA foreign_keys = ON")

        fk_enabled = conn.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0]

        if fk_enabled != 1:
            raise RuntimeError(
                "Foreign key enforcement not enabled."
            )

        print("\nDatabase Schema Created Successfully!")

        # Verify database tables

        tables = {

            row[0]

            for row in conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        }

        expected_tables = set(
            config.TABLE_MAPPING.values()
        )

        if tables != expected_tables:

            raise ValueError(
                f"Unexpected SQL tables: {tables}"
            )

        print("Total Tables Created:", len(tables))

        results = []

        total_source = 0
        total_inserted = 0

        primary_key_tables = 0
        foreign_key_count = 0
        total_sql_columns = 0

        # Ensure parent table is inserted first

        mapping = sorted(
            config.TABLE_MAPPING.items(),
            key=lambda item: item[1] != "fund_master"
        )

        conn.execute("BEGIN")

        # Load all datasets

        for filename, table in mapping:

            print("\n" + "-" * 60)

            print("Loading Table:", table)

            path = config.PROCESSED_DIR / filename

            df = pd.read_csv(
                path,
                dtype={"amfi_code": "string"},
                encoding=config.CSV_ENCODING
            )

            source_rows = len(df)

            table_name = quote_name(table)

            # Read SQL column information

            schema_info = conn.execute(
                f"PRAGMA table_info({table_name})"
            ).fetchall()

            sql_columns = [
                row[1] for row in schema_info
            ]

            total_sql_columns += len(sql_columns)

            primary_keys = [
                row[1]
                for row in schema_info
                if row[5] > 0
            ]

            if primary_keys:
                primary_key_tables += 1

            foreign_keys = conn.execute(
                f"PRAGMA foreign_key_list({table_name})"
            ).fetchall()

            foreign_key_count += len(
                {row[0] for row in foreign_keys}
            )

            # Verify column compatibility

            source_columns = list(df.columns)

            missing_columns = (
                set(sql_columns) - set(source_columns)
            )

            if table == "investor_transactions":

                missing_columns.discard(
                    "transaction_id"
                )

            extra_columns = (
                set(source_columns) - set(sql_columns)
            )

            if missing_columns or extra_columns:

                raise ValueError(
                    f"{table}: Missing={missing_columns}, "
                    f"Extra={extra_columns}"
                )

            # Convert pandas missing values to SQL NULL

            df = df.astype(object).where(
                pd.notna(df),
                None
            )

            # Create parameterized SQL insertion query

            column_sql = ", ".join(
                quote_name(col)
                for col in source_columns
            )

            placeholders = ", ".join(
                ["?"] * len(source_columns)
            )

            insert_sql = (
                f"INSERT INTO {table_name} "
                f"({column_sql}) "
                f"VALUES ({placeholders})"
            )

            # Insert records

            conn.executemany(
                insert_sql,
                df.itertuples(
                    index=False,
                    name=None
                )
            )

            # Verify inserted row count

            inserted_rows = conn.execute(
                f"SELECT COUNT(*) FROM {table_name}"
            ).fetchone()[0]

            difference = source_rows - inserted_rows

            if difference != 0:

                raise ValueError(
                    f"Row count mismatch: {table}"
                )

            total_source += source_rows
            total_inserted += inserted_rows

            results.append({

                "Table": table,
                "Source Records": source_rows,
                "Inserted Records": inserted_rows,
                "Difference": difference,
                "SQL Columns": len(sql_columns),
                "Primary Key": bool(primary_keys),
                "Foreign Keys": len(
                    {row[0] for row in foreign_keys}
                ),
                "Status": "PASS"
            })

            print("Source Records:", source_rows)

            print("Inserted Records:", inserted_rows)

            print("Difference:", difference)

            print("Status: PASS")

        # Database integrity verification

        integrity_results = conn.execute(
            "PRAGMA integrity_check"
        ).fetchall()

        integrity_passed = (
            integrity_results == [("ok",)]
        )

        fk_errors = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        # Final database verification

        database_verified = (

            len(tables) == config.EXPECTED_TABLES

            and total_source == total_inserted

            and total_inserted > 0

            and total_sql_columns ==
                config.EXPECTED_SQL_COLUMNS

            and primary_key_tables == 10

            and foreign_key_count == 4

            and integrity_passed

            and len(fk_errors) == 0
        )

        if not database_verified:

            raise ValueError(
                "Database verification failed. "
                f"Columns={total_sql_columns}, "
                f"PK Tables={primary_key_tables}, "
                f"FK Count={foreign_key_count}, "
                f"Integrity={integrity_passed}, "
                f"FK Errors={len(fk_errors)}"
            )

        conn.commit()

        conn.close()

        conn = None

        # Replace test database only after verification

        os.replace(temp_db, test_db)

        # Generate CSV insertion report

        report = pd.DataFrame(results)

        report_path = (
            config.REPORTS_DIR /
            "automated_database_insertion.csv"
        )

        report.to_csv(
            report_path,
            index=False,
            encoding="utf-8-sig"
        )

        # Compare against current project baseline

        baseline_match = (
            total_inserted ==
            config.REFERENCE_RECORD_COUNT
        )

        # Generate summary report

        summary = f"""
=================================================================
AUTOMATED DATABASE LOADER SUMMARY
=================================================================

Execution Date: {datetime.now():%Y-%m-%d %H:%M:%S}

Database Type: SQLite
Database Name: {test_db.name}

Total Tables: {len(tables)}
Total SQL Columns: {total_sql_columns}

Total Source Records: {total_source}
Total Inserted Records: {total_inserted}
Record Difference: {total_source - total_inserted}

Reference Record Match: {baseline_match}

Primary Key Tables: {primary_key_tables}
Foreign Key Relationships: {foreign_key_count}
Foreign Key Violations: {len(fk_errors)}

Database Integrity: PASS
Insertion Coverage: 100.00%

Database Verification: PASS

=================================================================
"""

        summary_path = (
            config.REPORTS_DIR /
            "automated_database_loader_summary.txt"
        )

        summary_path.write_text(
            summary,
            encoding="utf-8"
        )

        print(summary)

        print("Insertion Report Saved!")
        print("Database Summary Saved!")

        if not baseline_match:

            print(
                "WARNING: Record count differs "
                "from the current baseline."
            )

        print("DATABASE LOADED SUCCESSFULLY!")

        print("ALL DATABASE CHECKS PASSED!")

        return True

    except Exception:

        if conn is not None:

            conn.rollback()

        raise

    finally:

        if conn is not None:

            conn.close()

        if temp_db.exists():

            temp_db.unlink()


if __name__ == "__main__":

    success = load_database()

    raise SystemExit(0 if success else 1)


"""Fetch live mutual fund NAV data."""
import requests
import pandas as pd
from pathlib import Path

# Day 1 - Live NAV Data Collection

schemes = {
    125497: "HDFC Top 100",
    119551: "SBI Bluechip",
    120503: "ICICI Bluechip",
    118632: "Nippon Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip"
}

# Define project folders
base = Path(__file__).resolve().parent
folder = base / "data" / "raw"
reports = base / "reports"

folder.mkdir(parents=True, exist_ok=True)
reports.mkdir(parents=True, exist_ok=True)

successful = 0
failed = 0
summary = []

for code, expected_name in schemes.items():

    print("\n" + "=" * 60)
    print("AMFI Code:", code)
    print("PDF Fund Name:", expected_name)

    url = f"https://api.mfapi.in/mf/{code}"

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        result = response.json()

        if not result.get("data"):
            raise ValueError("No NAV records found")

        meta = result["meta"]
        actual_name = meta["scheme_name"]

        # Convert JSON into DataFrame
        df = pd.DataFrame(result["data"])

        # Add fund information
        df["amfi_code"] = code
        df["scheme_name"] = actual_name
        df["fund_house"] = meta["fund_house"]
        df["scheme_category"] = meta["scheme_category"]

        # Save raw CSV using scheme code
        file_path = folder / f"live_nav_{code}.csv"

        df.to_csv(file_path, index=False)

        print("Actual Fund Name:", actual_name)
        print("Total Records:", len(df))
        print("\nFirst 5 Records:")
        print("\nCSV Saved:", file_path.name)

        summary.append({
            "amfi_code": code,
            "pdf_fund_name": expected_name,
            "actual_api_name": actual_name,
            "records": len(df),
            "status": "Success"
        })

        successful += 1

    except Exception as e:

        print("Error:", e)

        summary.append({
            "amfi_code": code,
            "pdf_fund_name": expected_name,
            "status": "Failed",
            "error": str(e)
        })

        failed += 1

# Save scheme verification report
pd.DataFrame(summary).to_csv(
    reports / "api_scheme_verification.csv",
    index=False
)

print("\n" + "=" * 60)
print("LIVE NAV FETCH SUMMARY")
print("Total Schemes:", len(schemes))
print("Successfully Fetched:", successful)
print("Failed:", failed)
print("Verification report saved.")


"""Historical Sharpe-based fund recommendation model for academic analysis."""
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED = PROJECT_ROOT / "data" / "processed"
REPORTS = PROJECT_ROOT / "reports"


def load_data():

    """Load datasets required for historical fund ranking."""
    master = pd.read_csv(
        PROCESSED / "clean_fund_master.csv",
        dtype={"amfi_code": str}
    )

    performance = pd.read_csv(
        PROCESSED / "clean_performance.csv",
        dtype={"amfi_code": str}
    )

    sharpe = pd.read_csv(
        REPORTS / "sharpe_values.csv",
        dtype={"amfi_code": str}
    )

    data = master[
        ["amfi_code", "scheme_name", "category"]
    ].merge(
        performance[["amfi_code", "risk_grade"]],
        on="amfi_code",
        validate="one_to_one"
    )

    data = data.merge(
        sharpe[["amfi_code", "sharpe_ratio"]],
        on="amfi_code",
        validate="one_to_one"
    )

    data["risk_grade"] = (
        data["risk_grade"].str.strip().str.title()
    )

    return data


def recommend_funds(risk_appetite):

    """Rank matching funds by historical Sharpe ratio."""
    risk_appetite = risk_appetite.strip().title()

    if risk_appetite not in ["Low", "Moderate", "High"]:
        raise ValueError(
            "Risk appetite must be Low, Moderate or High."
        )

    data = load_data()

    result = (
        data[data["risk_grade"] == risk_appetite]
        .sort_values(
            ["sharpe_ratio", "amfi_code"],
            ascending=[False, True]
        )
        .head(3)
        .reset_index(drop=True)
    )

    result.insert(0, "rank", range(1, len(result) + 1))

    return result


if __name__ == "__main__":

    print("MUTUAL FUND RECOMMENDATION MODEL")
    print("=" * 60)

    risk = input("Enter risk appetite (Low/Moderate/High): ")

    try:
        recommendations = recommend_funds(risk)

        print("\nTop 3 matching funds:")
        print(recommendations.round(4).to_string(index=False))

        print("\nAcademic model based on historical data.")

    except ValueError as error:
        print(error)

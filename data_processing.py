"""Simple data preparation functions"""

import pandas as pd

REQUIRED_COLUMNS = ["selling_price", "year", "km_driven", "fuel", "transmission"]
NUMERIC_COLUMNS = ["selling_price", "year", "km_driven"]


def load_dataset(path):
    """Read the local CSV and check that it is not missing or empty."""
    df = pd.read_csv(path)
    # if the file is not there, pandas will raise a FileNotFoundError, no need to check that.
    if df.empty:
        raise ValueError("The CSV is empty.")
    return df


def validate_dataset(df):
    """Check that the fields needed by our research are present and usable."""
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if len(missing) > 0:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if df.empty:
        raise ValueError("No rows to analyze. Check the file.")

    numbers = {}
    for column in NUMERIC_COLUMNS:
        values = pd.to_numeric(df[column], errors="coerce")
        if values.isna().any():
            raise ValueError(f"Check {column}: it has missing numbers.")
        numbers[column] = values

    if (numbers["selling_price"] <= 0).any():
        raise ValueError("Selling prices must be greater than zero.")
    if (numbers["km_driven"] < 0).any():
        raise ValueError("Kilometers driven cannot be negative.")
    if (numbers["year"] % 1 != 0).any():
        raise ValueError("Model years must be whole numbers.")
    # The years column was checked and these are the observed years, those are not random numbers.
    if not numbers["year"].between(1983, 2020).all():
        raise ValueError("A model year is outside 1983–2020. Inspect this dataset version.")

    expected_categories = {
        "fuel": {"Diesel", "Petrol", "CNG", "LPG"},
        "transmission": {"Manual", "Automatic"},
    }
    for column, expected in expected_categories.items():
        values = df[column].astype("string").str.strip()
        if values.isna().any() or values.eq("").any():
            raise ValueError(f"Missing or blank values in {column}.")
        unexpected = set(values.dropna()) - expected
        if unexpected:
            raise ValueError(f"Review new {column} categories: {sorted(unexpected)}")


def clean_dataset(df):
    """Remove exact repeated records and fix the missing max power placeholder."""
    validate_dataset(df)
    cleaned = df.drop_duplicates().copy()
    for column in NUMERIC_COLUMNS:
        cleaned[column] = pd.to_numeric(cleaned[column])
    if "max_power" in cleaned.columns:
        cleaned["max_power"] = cleaned["max_power"].replace(
            r"^\s*bhp\s*$", pd.NA, regex=True
        )
    return cleaned.reset_index(drop=True)


def create_features(df):
    """Add the model-year groups selected after inspecting this dataset."""
    prepared = df.copy()
    prepared["model_year_group"] = pd.cut(
        prepared["year"],
        bins=[1982, 2009, 2014, 2020],
        labels=["1983-2009", "2010-2014", "2015-2020"],
    )
    if prepared["model_year_group"].isna().any():
        raise ValueError("Some model years fall outside the defined groups.")
    return prepared

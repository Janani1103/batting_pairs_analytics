import pandas as pd
import numpy as np


def validate_dataset(df: pd.DataFrame, required_cols: list[str]) -> dict:
    missing_cols = [c for c in required_cols if c not in df.columns]
    missing_vals = int(df[required_cols].isna().sum().sum()) if not missing_cols else -1
    duplicate_rows = int(df.duplicated().sum())
    duplicate_pairs = int(df["Pair"].duplicated().sum()) if "Pair" in df.columns else 0
    return {
        "valid_schema": len(missing_cols) == 0,
        "missing_columns": missing_cols,
        "missing_values": missing_vals,
        "duplicate_rows": duplicate_rows,
        "duplicate_pairs": duplicate_pairs,
        "row_count": len(df),
    }


def prepare_input_vector(input_dict: dict, criteria: list[str]) -> pd.DataFrame:
    row = {c: float(input_dict.get(c, 0.0)) for c in criteria}
    return pd.DataFrame([row], columns=criteria)

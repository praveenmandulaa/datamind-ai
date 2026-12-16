import math

import numpy as np
import pandas as pd


def detect_column_type(series: pd.Series) -> str:
    if pd.api.types.is_bool_dtype(series):
        return "boolean"

    if pd.api.types.is_integer_dtype(series):
        return "integer"

    if pd.api.types.is_numeric_dtype(series):
        return "numeric"

    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"

    values = series.dropna()

    if values.empty:
        return "unknown"

    sample = values.astype(str).head(100)

    date_pattern = (
        r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}"
    )

    if sample.str.match(date_pattern).mean() >= 0.9:
        parsed = pd.to_datetime(
            sample,
            errors="coerce",
        )

        if parsed.notna().mean() >= 0.9:
            return "datetime"

    unique_ratio = (
        values.nunique() / len(values)
    )

    if values.nunique() <= 20 or unique_ratio <= 0.1:
        return "categorical"

    return "text"


def safe_number(value):
    if value is None:
        return None

    number = float(value)

    if not math.isfinite(number):
        return None

    return number


def profile_dataset(dataframe: pd.DataFrame) -> dict:
    rows, columns = dataframe.shape

    total_cells = rows * columns

    missing_cells = int(
        dataframe.isna().sum().sum()
    )

    duplicate_rows = int(
        dataframe.duplicated().sum()
    )

    completeness = (
        100 * (1 - missing_cells / total_cells)
        if total_cells
        else 0
    )

    column_profiles = []

    for name in dataframe.columns:
        series = dataframe[name]
        values = series.dropna()

        column_type = detect_column_type(series)

        profile = {
            "name": str(name),
            "data_type": column_type,
            "missing_count": int(series.isna().sum()),
            "missing_percentage": round(
                100 * series.isna().mean(), 2
            ),
            "unique_count": int(series.nunique()),
            "statistics": {},
        }

        if column_type in {"integer", "numeric"}:
            numeric = pd.to_numeric(
                values,
                errors="coerce",
            ).to_numpy(dtype=float)

            numeric = numeric[np.isfinite(numeric)]

            if numeric.size:
                profile["statistics"] = {
                    "minimum": safe_number(np.min(numeric)),
                    "maximum": safe_number(np.max(numeric)),
                    "mean": safe_number(np.mean(numeric)),
                    "median": safe_number(np.median(numeric)),
                    "std_dev": safe_number(np.std(numeric)),
                    "q1": safe_number(
                        np.percentile(numeric, 25)
                    ),
                    "q3": safe_number(
                        np.percentile(numeric, 75)
                    ),
                }

        elif column_type in {
            "categorical",
            "text",
            "boolean",
        }:
            counts = values.value_counts().head(5)

            profile["statistics"] = {
                "top_values": [
                    {
                        "value": str(value),
                        "count": int(count),
                    }
                    for value, count in counts.items()
                ]
            }

        column_profiles.append(profile)

    return {
        "row_count": int(rows),
        "column_count": int(columns),
        "total_cells": int(total_cells),
        "missing_cells": missing_cells,
        "duplicate_rows": duplicate_rows,
        "completeness_score": round(completeness, 2),
        "columns": column_profiles,
    }
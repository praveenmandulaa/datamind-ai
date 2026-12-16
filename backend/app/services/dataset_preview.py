import json
import math

import pandas as pd


def preview_dataset(
    dataframe: pd.DataFrame,
    page: int = 1,
    page_size: int = 20,
) -> dict:

    if page < 1:
        raise ValueError(
            "Page must be greater than zero."
        )

    if not 1 <= page_size <= 100:
        raise ValueError(
            "Page size must be between 1 and 100."
        )

    total = len(dataframe)

    start = (page - 1) * page_size
    end = start + page_size

    records = json.loads(
        dataframe.iloc[start:end].to_json(
            orient="records",
            date_format="iso",
        )
    )

    return {
        "columns": dataframe.columns.tolist(),
        "records": records,
        "page": page,
        "page_size": page_size,
        "total_records": total,
        "total_pages": math.ceil(
            total / page_size
        ),
    }
import json

import pandas as pd
import pytest

from app.services.dataset_reader import (
    read_dataset,
    DatasetValidationError,
)

from app.services.dataset_profiler import (
    profile_dataset,
    detect_column_type,
)

from app.services.dataset_preview import (
    preview_dataset,
)


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "product": ["Laptop", "Mobile", "Laptop"],
        "revenue": [50000, 20000, None],
        "quantity": [2, 4, 2],
    })


def test_csv_ingestion(tmp_path):
    path = tmp_path / "sales.csv"

    path.write_text(
        "product,revenue\nLaptop,50000\nMobile,20000\n",
        encoding="utf-8",
    )

    dataframe = read_dataset(path)

    assert dataframe.shape == (2, 2)


def test_excel_ingestion(tmp_path, sample_dataframe):
    path = tmp_path / "sales.xlsx"

    sample_dataframe.to_excel(
        path,
        index=False,
    )

    dataframe = read_dataset(path)

    assert dataframe.shape == (3, 3)


def test_unsupported_format(tmp_path):
    path = tmp_path / "invalid.txt"
    path.write_text("invalid")

    with pytest.raises(DatasetValidationError):
        read_dataset(path)


def test_empty_dataset(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("name,revenue\n")

    with pytest.raises(DatasetValidationError):
        read_dataset(path)


def test_invalid_excel(tmp_path):
    path = tmp_path / "invalid.xlsx"
    path.write_text("not an excel workbook")

    with pytest.raises(DatasetValidationError):
        read_dataset(path)


def test_inconsistent_csv(tmp_path):
    path = tmp_path / "invalid.csv"

    path.write_text(
        "a,b\n1,2,3\n",
        encoding="utf-8",
    )

    with pytest.raises(DatasetValidationError):
        read_dataset(path)


def test_integer_detection():
    series = pd.Series([1, 2, 3])

    assert detect_column_type(series) == "integer"


def test_numeric_detection():
    series = pd.Series([1.5, 2.5, 3.5])

    assert detect_column_type(series) == "numeric"


def test_boolean_detection():
    series = pd.Series([True, False])

    assert detect_column_type(series) == "boolean"


def test_dataset_profile(sample_dataframe):
    result = profile_dataset(sample_dataframe)

    assert result["row_count"] == 3
    assert result["column_count"] == 3
    assert result["missing_cells"] == 1


def test_completeness_score(sample_dataframe):
    result = profile_dataset(sample_dataframe)

    assert result["completeness_score"] == 88.89


def test_duplicate_detection():
    dataframe = pd.DataFrame({
        "value": [1, 1, 2],
    })

    result = profile_dataset(dataframe)

    assert result["duplicate_rows"] == 1


def test_numeric_statistics(sample_dataframe):
    result = profile_dataset(sample_dataframe)

    revenue = next(
        column
        for column in result["columns"]
        if column["name"] == "revenue"
    )

    assert revenue["statistics"]["mean"] == 35000


def test_profile_json_serialization(sample_dataframe):
    result = profile_dataset(sample_dataframe)

    json.dumps(result, allow_nan=False)


def test_dataset_preview(sample_dataframe):
    result = preview_dataset(
        sample_dataframe,
        page=1,
        page_size=2,
    )

    assert len(result["records"]) == 2
    assert result["total_pages"] == 2


def test_dataset_preview_second_page(sample_dataframe):
    result = preview_dataset(
        sample_dataframe,
        page=2,
        page_size=2,
    )

    assert len(result["records"]) == 1


def test_invalid_page(sample_dataframe):
    with pytest.raises(ValueError):
        preview_dataset(
            sample_dataframe,
            page=0,
        )


def test_invalid_page_size(sample_dataframe):
    with pytest.raises(ValueError):
        preview_dataset(
            sample_dataframe,
            page_size=101,
        )
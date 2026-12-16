import csv
from pathlib import Path
from zipfile import BadZipFile, ZipFile

import pandas as pd


MAX_ROWS = 50_000
MAX_COLUMNS = 100
MAX_CELLS = 1_000_000
MAX_EXCEL_UNCOMPRESSED_SIZE = 100 * 1024 * 1024


class DatasetValidationError(ValueError):
    pass


def validate_excel_archive(path: Path) -> None:
    try:
        with ZipFile(path) as archive:
            entries = archive.infolist()

            if len(entries) > 2_000:
                raise DatasetValidationError(
                    "Excel archive contains too many entries."
                )

            expanded_size = sum(
                entry.file_size for entry in entries
            )

            if expanded_size > MAX_EXCEL_UNCOMPRESSED_SIZE:
                raise DatasetValidationError(
                    "Excel archive exceeds the expansion limit."
                )

            names = set(archive.namelist())

            if "xl/workbook.xml" not in names:
                raise DatasetValidationError(
                    "Invalid Excel workbook."
                )

    except BadZipFile as exc:
        raise DatasetValidationError(
            "Invalid XLSX file."
        ) from exc


def read_csv_dataset(path: Path) -> pd.DataFrame:
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            with path.open(
                encoding=encoding,
                newline="",
            ) as source:
                reader = csv.reader(source)
                header = next(reader, None)

                if not header:
                    raise DatasetValidationError(
                        "CSV file has no header."
                    )

                if len(header) > MAX_COLUMNS:
                    raise DatasetValidationError(
                        "Too many columns."
                    )

                for index, row in enumerate(reader, start=1):
                    if index > MAX_ROWS:
                        raise DatasetValidationError(
                            "Too many rows."
                        )

                    if row and len(row) != len(header):
                        raise DatasetValidationError(
                            f"Inconsistent columns at row {index + 1}."
                        )

            return pd.read_csv(
                path,
                encoding=encoding,
                nrows=MAX_ROWS + 1,
                on_bad_lines="error",
            )

        except UnicodeDecodeError:
            continue

    raise DatasetValidationError(
        "Unsupported CSV encoding."
    )


def read_excel_dataset(path: Path) -> pd.DataFrame:
    validate_excel_archive(path)

    return pd.read_excel(
        path,
        engine="openpyxl",
        sheet_name=0,
        nrows=MAX_ROWS + 1,
    )


def read_dataset(path: Path) -> pd.DataFrame:
    extension = path.suffix.lower()

    try:
        if extension == ".csv":
            dataframe = read_csv_dataset(path)

        elif extension == ".xlsx":
            dataframe = read_excel_dataset(path)

        else:
            raise DatasetValidationError(
                "Unsupported dataset format."
            )

    except DatasetValidationError:
        raise

    except Exception as exc:
        raise DatasetValidationError(
            "Unable to parse the uploaded dataset."
        ) from exc

    if dataframe.empty:
        raise DatasetValidationError(
            "Dataset contains no records."
        )

    rows, columns = dataframe.shape

    if rows > MAX_ROWS:
        raise DatasetValidationError(
            f"Maximum {MAX_ROWS} rows allowed."
        )

    if columns > MAX_COLUMNS:
        raise DatasetValidationError(
            f"Maximum {MAX_COLUMNS} columns allowed."
        )

    if rows * columns > MAX_CELLS:
        raise DatasetValidationError(
            "Dataset exceeds the maximum cell count."
        )

    dataframe.columns = [
        str(column).strip()
        for column in dataframe.columns
    ]

    if any(not column for column in dataframe.columns):
        raise DatasetValidationError(
            "Column names cannot be empty."
        )

    if dataframe.columns.duplicated().any():
        raise DatasetValidationError(
            "Duplicate column names are not allowed."
        )

    return dataframe
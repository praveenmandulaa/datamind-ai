from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile


MAX_FILE_SIZE = 20 * 1024 * 1024
ALLOWED_EXTENSIONS = {".csv", ".xlsx"}

STORAGE_ROOT = (
    Path(__file__).resolve().parents[2]
    / "storage"
    / "datasets"
)


class DatasetStorageError(ValueError):
    pass


def resolve_storage_path(storage_key: str) -> Path:
    root = STORAGE_ROOT.resolve()
    path = (root / storage_key).resolve()

    if not path.is_relative_to(root):
        raise DatasetStorageError("Invalid storage path.")

    return path


async def save_dataset_file(
    upload: UploadFile,
) -> dict:
    filename = (upload.filename or "").replace("\\", "/")
    original_name = Path(filename).name
    extension = Path(original_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise DatasetStorageError(
            "Only CSV and XLSX files are supported."
        )

    STORAGE_ROOT.mkdir(parents=True, exist_ok=True)

    storage_key = f"{uuid4().hex}{extension}"
    destination = resolve_storage_path(storage_key)

    total_size = 0

    try:
        with destination.open("xb") as output:
            while chunk := await upload.read(1024 * 1024):
                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise DatasetStorageError(
                        "File exceeds the 20 MB limit."
                    )

                output.write(chunk)

        if total_size == 0:
            raise DatasetStorageError(
                "The uploaded file is empty."
            )

    except BaseException:
        destination.unlink(missing_ok=True)
        raise

    return {
        "original_filename": original_name,
        "storage_key": storage_key,
        "file_size": total_size,
        "file_type": extension.lstrip("."),
    }


def delete_dataset_file(storage_key: str) -> None:
    path = resolve_storage_path(storage_key)
    path.unlink(missing_ok=True)
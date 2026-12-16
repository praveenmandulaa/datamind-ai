from fastapi import UploadFile
from starlette.concurrency import run_in_threadpool

from app.services.dataset_storage import (
    save_dataset_file,
    resolve_storage_path,
    delete_dataset_file,
)
from app.services.dataset_reader import read_dataset
from app.services.dataset_profiler import profile_dataset


def process_dataset(storage_key: str) -> dict:
    path = resolve_storage_path(storage_key)

    dataframe = read_dataset(path)

    return profile_dataset(dataframe)


async def ingest_dataset(upload: UploadFile) -> dict:
    metadata = await save_dataset_file(upload)

    try:
        profile = await run_in_threadpool(
            process_dataset,
            metadata["storage_key"],
        )

        return {
            **metadata,
            "row_count": profile["row_count"],
            "column_count": profile["column_count"],
            "profile": profile,
        }

    except BaseException:
        delete_dataset_file(
            metadata["storage_key"]
        )
        raise
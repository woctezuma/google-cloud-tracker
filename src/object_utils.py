from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from src.constants import DATA_FOLDER, HASH_FIELD, TIME_FIELD

if TYPE_CHECKING:
    from collections.abc import Container

DATA_FNAME: str = f"{DATA_FOLDER}bucket_data.json"
INDENT_LENGTH: int = 2


def sort_objects(objects: list, sort_field: str = TIME_FIELD) -> list:
    return sorted(objects, key=lambda x: x[sort_field])


def save_objects(objects: list) -> None:
    Path(DATA_FOLDER).mkdir(parents=True, exist_ok=True)
    with Path(DATA_FNAME).open("w") as f:
        json.dump(objects, f, indent=INDENT_LENGTH)


def load_objects(*, sort_by_date: bool = True) -> list:
    with Path(DATA_FNAME).open() as f:
        objects = json.load(f)
    if sort_by_date:
        objects = sort_objects(objects)
    return objects


def find_new_objects(objects: list, hashes: Container[str]) -> list:
    return [obj for obj in objects if obj[HASH_FIELD] not in hashes]

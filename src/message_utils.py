from src.constants import HASH_FIELD, LINE_SEP, TIME_FIELD
from src.env_utils import GOOGLE_BUCKET_NAME

BULLET_POINT_SEP = "- "
ITEM_SEP = f"{LINE_SEP}{BULLET_POINT_SEP}"
DATE_LENGTH = len("2001-01-01T00:00")

NAME_FIELD = "name"
CONTENT_FIELD = "contentType"
SIZE_FIELD = "size"


def get_display_url() -> str:
    return f"https://storage.googleapis.com/{GOOGLE_BUCKET_NAME}/"


def concatenate_lines(lines: list[str]) -> str:
    return ITEM_SEP + ITEM_SEP.join(lines)


def object_to_sentences(obj: dict[str, str]) -> list[str]:
    return [
        f"URL: {get_display_url()}{obj[NAME_FIELD]}",
        f"Created at: {obj[TIME_FIELD][:DATE_LENGTH]}",
        f"Content-Type: {obj[CONTENT_FIELD]}",
        f"Size: {obj[SIZE_FIELD]} bytes",
        f"Hash: {obj[HASH_FIELD]}",
    ]


def object_to_message(obj: dict[str, str]) -> str:
    return concatenate_lines(object_to_sentences(obj))


def object_batch_to_message(objs: list[dict[str, str]]) -> str:
    messages = [object_to_message(obj) for obj in objs]
    return f"{LINE_SEP}".join(messages)


def split_objects_by_message_length(
    objs: list[dict[str, str]],
    max_length: int,
) -> list[list[dict[str, str]]]:
    batches: list[list[dict[str, str]]] = []
    current_batch: list[dict[str, str]] = []
    for obj in objs:
        candidate = [*current_batch, obj]
        if current_batch and len(object_batch_to_message(candidate)) > max_length:
            batches.append(current_batch)
            current_batch = [obj]
        else:
            current_batch = candidate
    if current_batch:
        batches.append(current_batch)
    return batches

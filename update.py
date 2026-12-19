from src.constants import HASH_FIELD
from src.discord_utils import notify_discord
from src.env_utils import validate_env
from src.fetch_utils import fetch_all_pages
from src.hash_utils import load_hashes, save_hashes
from src.object_utils import find_new_objects, save_objects


def check_for_updates(*, debug: bool = False) -> None:
    validate_env()

    print("Fetching objects")
    objects = fetch_all_pages(sort_by_date=True)

    print("Loading hashes from disk")
    try:
        hashes = load_hashes()
    except FileNotFoundError:
        hashes = {}

    if debug:
        print("Saving objects to disk")
        save_objects(objects)

    new_objects = []
    if hashes:
        print("Finding new objects based on previously loaded hashes")
        new_objects = find_new_objects(objects, hashes)
    else:
        print(f"First run: baselining {len(objects)} objects without notifications.")

    failed_objects = notify_discord(new_objects) if new_objects else []

    print("Saving hashes to disk")
    failed_hashes = {obj[HASH_FIELD] for obj in failed_objects}
    objects_to_save = [obj for obj in objects if obj[HASH_FIELD] not in failed_hashes]
    save_hashes(objects_to_save)

    if failed_objects:
        print(
            f"Warning: {len(failed_objects)} objects could not be sent to Discord; "
            "they will be retried on the next run.",
        )
        raise SystemExit(1)


if __name__ == "__main__":
    check_for_updates()

import time

import requests

from src.env_utils import DISCORD_WEBHOOK
from src.http_utils import request_with_retries
from src.message_utils import object_batch_to_message, split_objects_by_message_length

DISCORD_API_URL: str = "https://discord.com/api/webhooks/"
DISCORD_MESSAGE_MAX_LENGTH: int = 2000
SLEEP_DURATION_IN_SECONDS: int = 1


def get_webhook_url(webhook_id: str) -> str:
    return f"{DISCORD_API_URL}{webhook_id}"


def post_message_to_discord(
    message: str,
    webhook_id: str | None,
) -> requests.Response | None:
    if webhook_id is None or not message:
        return None
    return request_with_retries(
        "POST",
        url=get_webhook_url(webhook_id),
        json={"content": message},
    )


def notify_discord_for_a_single_batch(objs: list) -> bool:
    message = object_batch_to_message(objs)
    if len(message) > DISCORD_MESSAGE_MAX_LENGTH:
        print(f"Warning: truncating message of {len(message)} characters.")
        message = message[:DISCORD_MESSAGE_MAX_LENGTH]
    response = post_message_to_discord(message, webhook_id=DISCORD_WEBHOOK)
    return response is not None


def notify_discord(new_objects: list) -> list:
    failed_objects = []
    batches = split_objects_by_message_length(
        new_objects,
        DISCORD_MESSAGE_MAX_LENGTH,
    )
    num_batches = len(batches)

    for counter, objs in enumerate(batches, start=1):
        try:
            posted = notify_discord_for_a_single_batch(objs)
        except requests.RequestException as error:
            print(f"Failed to post batch {counter}/{num_batches}: {error}")
            posted = False
        if posted:
            print(f"Posted batch {counter}/{num_batches} with {len(objs)} objects.")
        else:
            failed_objects.extend(objs)
        time.sleep(SLEEP_DURATION_IN_SECONDS)

    return failed_objects

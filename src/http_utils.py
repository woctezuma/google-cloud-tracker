import time

import requests

from src.constants import TIMEOUT_IN_SECONDS

MAX_NUM_ATTEMPTS: int = 5
INITIAL_BACKOFF_IN_SECONDS: float = 2.0
RETRYABLE_STATUS_CODES: set[int] = {429, 500, 502, 503, 504}


def get_backoff_delay(attempt: int) -> float:
    return INITIAL_BACKOFF_IN_SECONDS * 2 ** (attempt - 1)


def get_retry_delay(response: requests.Response, attempt: int) -> float:
    try:
        return float(response.headers.get("Retry-After", ""))
    except ValueError:
        return get_backoff_delay(attempt)


def request_with_retries(
    method: str,
    url: str,
    *,
    json: dict | None = None,
) -> requests.Response:
    for attempt in range(1, MAX_NUM_ATTEMPTS + 1):
        try:
            response = requests.request(
                method,
                url=url,
                json=json,
                timeout=TIMEOUT_IN_SECONDS,
            )
        except (requests.ConnectionError, requests.Timeout) as error:
            if attempt == MAX_NUM_ATTEMPTS:
                raise
            delay = get_backoff_delay(attempt)
            print(f"Attempt {attempt} failed ({error}); retrying in {delay}s.")
            time.sleep(delay)
        else:
            if (
                response.status_code not in RETRYABLE_STATUS_CODES
                or attempt == MAX_NUM_ATTEMPTS
            ):
                response.raise_for_status()
                return response
            delay = get_retry_delay(response, attempt)
            print(
                f"Attempt {attempt} returned HTTP {response.status_code}; "
                f"retrying in {delay}s.",
            )
            time.sleep(delay)
    message = "Exhausted all request attempts"
    raise RuntimeError(message)

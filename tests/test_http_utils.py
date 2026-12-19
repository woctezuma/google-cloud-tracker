import unittest
from unittest import mock

import requests

from src.http_utils import MAX_NUM_ATTEMPTS, request_with_retries


def make_response(status_code: int) -> mock.Mock:
    response = mock.Mock()
    response.status_code = status_code
    response.headers = {}
    return response


class TestRequestWithRetries(unittest.TestCase):
    def test_returns_response_on_success(self) -> None:
        response = make_response(200)
        with mock.patch(
            "src.http_utils.requests.request",
            return_value=response,
        ) as request:
            result = request_with_retries("GET", url="https://example.com")

        self.assertIs(result, response)
        request.assert_called_once()
        response.raise_for_status.assert_called_once_with()

    def test_does_not_retry_on_client_error(self) -> None:
        response = make_response(404)
        response.raise_for_status.side_effect = requests.HTTPError("404")
        with (
            mock.patch(
                "src.http_utils.requests.request",
                return_value=response,
            ) as request,
            self.assertRaises(requests.HTTPError),
        ):
            request_with_retries("GET", url="https://example.com")

        request.assert_called_once()

    def test_retries_on_server_error_then_succeeds(self) -> None:
        failure = make_response(500)
        success = make_response(200)
        with (
            mock.patch(
                "src.http_utils.requests.request",
                side_effect=[failure, success],
            ) as request,
            mock.patch("src.http_utils.time.sleep") as sleep,
        ):
            result = request_with_retries("GET", url="https://example.com")

        self.assertIs(result, success)
        self.assertEqual(request.call_count, 2)
        sleep.assert_called_once()

    def test_raises_after_max_attempts(self) -> None:
        failure = make_response(503)
        failure.raise_for_status.side_effect = requests.HTTPError("503")
        with (
            mock.patch(
                "src.http_utils.requests.request",
                return_value=failure,
            ) as request,
            mock.patch("src.http_utils.time.sleep"),
            self.assertRaises(requests.HTTPError),
        ):
            request_with_retries("GET", url="https://example.com")

        self.assertEqual(request.call_count, MAX_NUM_ATTEMPTS)

    def test_retries_on_connection_error(self) -> None:
        success = make_response(200)
        with (
            mock.patch(
                "src.http_utils.requests.request",
                side_effect=[requests.ConnectionError("down"), success],
            ) as request,
            mock.patch("src.http_utils.time.sleep"),
        ):
            result = request_with_retries("GET", url="https://example.com")

        self.assertIs(result, success)
        self.assertEqual(request.call_count, 2)

    def test_honors_retry_after_header(self) -> None:
        failure = make_response(429)
        failure.headers = {"Retry-After": "7"}
        success = make_response(200)
        with (
            mock.patch(
                "src.http_utils.requests.request",
                side_effect=[failure, success],
            ),
            mock.patch("src.http_utils.time.sleep") as sleep,
        ):
            request_with_retries("GET", url="https://example.com")

        sleep.assert_called_once_with(7.0)


if __name__ == "__main__":
    unittest.main()

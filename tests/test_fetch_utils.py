import unittest
from unittest import mock

import requests

from src.fetch_utils import fetch_all_pages, fetch_page, get_url


def make_response(status_code: int, payload: dict) -> mock.Mock:
    response = mock.Mock()
    response.status_code = status_code
    response.headers = {}
    response.json.return_value = payload
    return response


class TestGetUrl(unittest.TestCase):
    def test_without_token(self) -> None:
        self.assertNotIn("pageToken", get_url())

    def test_with_token(self) -> None:
        self.assertIn("pageToken=abc", get_url("abc"))


class TestFetchPage(unittest.TestCase):
    def test_returns_items_and_next_page_token(self) -> None:
        response = make_response(
            200,
            {"items": [{"name": "a"}], "nextPageToken": "tok"},
        )
        with mock.patch(
            "src.http_utils.requests.request",
            return_value=response,
        ) as request:
            page_objects, token = fetch_page()

        self.assertEqual(page_objects, [{"name": "a"}])
        self.assertEqual(token, "tok")
        request.assert_called_once()
        response.raise_for_status.assert_called_once_with()

    def test_raises_on_http_error(self) -> None:
        response = make_response(400, {})
        response.raise_for_status.side_effect = requests.HTTPError("400")
        with (
            mock.patch("src.http_utils.requests.request", return_value=response),
            self.assertRaises(requests.HTTPError),
        ):
            fetch_page()


class TestFetchAllPages(unittest.TestCase):
    def test_concatenates_pages_and_sorts(self) -> None:
        pages = [
            ([{"name": "b", "timeCreated": "2024-01-02"}], "tok"),
            ([{"name": "a", "timeCreated": "2024-01-01"}], None),
        ]
        with mock.patch(
            "src.fetch_utils.fetch_page",
            side_effect=pages,
        ) as fetch:
            objects = fetch_all_pages()

        self.assertEqual([obj["name"] for obj in objects], ["a", "b"])
        self.assertEqual(fetch.call_count, 2)

    def test_empty_bucket(self) -> None:
        with mock.patch(
            "src.fetch_utils.fetch_page",
            return_value=([], None),
        ):
            objects = fetch_all_pages()

        self.assertEqual(objects, [])


if __name__ == "__main__":
    unittest.main()

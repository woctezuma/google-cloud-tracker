import unittest
from unittest import mock

import requests

from src.discord_utils import (
    DISCORD_MESSAGE_MAX_LENGTH,
    notify_discord,
    post_message_to_discord,
)


def make_response(status_code: int) -> mock.Mock:
    response = mock.Mock()
    response.status_code = status_code
    response.headers = {}
    return response


def make_object(name: str) -> dict[str, str]:
    return {
        "name": name,
        "timeCreated": "2024-01-02T03:04:05.000Z",
        "contentType": "text/plain",
        "size": "123",
        "crc32c": f"hash-{name}",
    }


class TestPostMessageToDiscord(unittest.TestCase):
    def test_returns_none_without_webhook(self) -> None:
        self.assertIsNone(post_message_to_discord("hello", None))

    def test_returns_none_with_empty_message(self) -> None:
        self.assertIsNone(post_message_to_discord("", "123/abc"))

    def test_posts_message_and_checks_status(self) -> None:
        response = make_response(200)
        with mock.patch(
            "src.http_utils.requests.request",
            return_value=response,
        ) as request:
            result = post_message_to_discord("hello", "123/abc")

        self.assertIs(result, response)
        request.assert_called_once()
        response.raise_for_status.assert_called_once_with()

    def test_raises_on_http_error(self) -> None:
        response = make_response(400)
        response.raise_for_status.side_effect = requests.HTTPError("400")
        with (
            mock.patch("src.http_utils.requests.request", return_value=response),
            self.assertRaises(requests.HTTPError),
        ):
            post_message_to_discord("hello", "123/abc")


class TestNotifyDiscord(unittest.TestCase):
    def test_returns_no_failures_when_all_batches_post(self) -> None:
        objects = [make_object("a"), make_object("b")]
        with (
            mock.patch(
                "src.discord_utils.post_message_to_discord",
                return_value=make_response(200),
            ) as post,
            mock.patch("src.discord_utils.time.sleep"),
        ):
            failed = notify_discord(objects)

        self.assertEqual(failed, [])
        self.assertEqual(post.call_count, 1)

    def test_collects_failed_objects_and_continues(self) -> None:
        objects = [make_object("a"), make_object("b"), make_object("c")]
        batches = [[objects[0]], [objects[1]], [objects[2]]]
        with (
            mock.patch(
                "src.discord_utils.split_objects_by_message_length",
                return_value=batches,
            ),
            mock.patch(
                "src.discord_utils.notify_discord_for_a_single_batch",
                side_effect=[True, requests.HTTPError("500"), True],
            ),
            mock.patch("src.discord_utils.time.sleep"),
        ):
            failed = notify_discord(objects)

        self.assertEqual(failed, [objects[1]])

    def test_marks_batches_as_failed_without_webhook(self) -> None:
        objects = [make_object("a")]
        with (
            mock.patch("src.discord_utils.DISCORD_WEBHOOK", None),
            mock.patch("src.discord_utils.time.sleep"),
        ):
            failed = notify_discord(objects)

        self.assertEqual(failed, objects)

    def test_truncates_oversized_messages(self) -> None:
        obj = make_object("x" * DISCORD_MESSAGE_MAX_LENGTH)
        with (
            mock.patch(
                "src.discord_utils.post_message_to_discord",
                return_value=make_response(200),
            ) as post,
            mock.patch("src.discord_utils.time.sleep"),
        ):
            failed = notify_discord([obj])

        self.assertEqual(failed, [])
        message = post.call_args.args[0]
        self.assertLessEqual(len(message), DISCORD_MESSAGE_MAX_LENGTH)


if __name__ == "__main__":
    unittest.main()

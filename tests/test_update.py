import unittest
from unittest import mock

import update


def make_object(name: str, crc: str) -> dict[str, str]:
    return {
        "name": name,
        "timeCreated": "2024-01-02T03:04:05.000Z",
        "contentType": "text/plain",
        "size": "123",
        "crc32c": crc,
    }


class TestCheckForUpdates(unittest.TestCase):
    def test_first_run_baselines_without_notifications(self) -> None:
        objects = [make_object("a", "hash-a")]
        with (
            mock.patch("update.validate_env"),
            mock.patch("update.fetch_all_pages", return_value=objects),
            mock.patch("update.load_hashes", side_effect=FileNotFoundError),
            mock.patch("update.save_hashes") as save_hashes,
            mock.patch("update.notify_discord") as notify,
        ):
            update.check_for_updates()

        notify.assert_not_called()
        save_hashes.assert_called_once_with(objects)

    def test_notifies_new_objects_and_saves_all_hashes(self) -> None:
        objects = [make_object("a", "hash-a"), make_object("b", "hash-b")]
        with (
            mock.patch("update.validate_env"),
            mock.patch("update.fetch_all_pages", return_value=objects),
            mock.patch("update.load_hashes", return_value={"hash-a": None}),
            mock.patch("update.save_hashes") as save_hashes,
            mock.patch("update.notify_discord", return_value=[]) as notify,
        ):
            update.check_for_updates()

        notify.assert_called_once_with([objects[1]])
        save_hashes.assert_called_once_with(objects)

    def test_failed_notifications_are_not_saved_and_exit_nonzero(self) -> None:
        objects = [make_object("a", "hash-a"), make_object("b", "hash-b")]
        with (
            mock.patch("update.validate_env"),
            mock.patch("update.fetch_all_pages", return_value=objects),
            mock.patch("update.load_hashes", return_value={"hash-a": None}),
            mock.patch("update.save_hashes") as save_hashes,
            mock.patch("update.notify_discord", return_value=[objects[1]]),
            self.assertRaises(SystemExit) as context,
        ):
            update.check_for_updates()

        self.assertEqual(context.exception.code, 1)
        save_hashes.assert_called_once_with([objects[0]])

    def test_no_new_objects_skips_notification(self) -> None:
        objects = [make_object("a", "hash-a")]
        with (
            mock.patch("update.validate_env"),
            mock.patch("update.fetch_all_pages", return_value=objects),
            mock.patch("update.load_hashes", return_value={"hash-a": None}),
            mock.patch("update.save_hashes") as save_hashes,
            mock.patch("update.notify_discord") as notify,
        ):
            update.check_for_updates()

        notify.assert_not_called()
        save_hashes.assert_called_once_with(objects)


if __name__ == "__main__":
    unittest.main()

import unittest

from src import message_utils
from src.constants import HASH_FIELD, TIME_FIELD
from src.message_utils import (
    CONTENT_FIELD,
    NAME_FIELD,
    SIZE_FIELD,
    object_batch_to_message,
    object_to_message,
    split_objects_by_message_length,
)


def make_object() -> dict[str, str]:
    return {
        NAME_FIELD: "file.txt",
        TIME_FIELD: "2024-01-02T03:04:05.000Z",
        CONTENT_FIELD: "text/plain",
        SIZE_FIELD: "123",
        HASH_FIELD: "abc123",
    }


class TestObjectToMessage(unittest.TestCase):
    def test_contains_url_and_fields(self) -> None:
        message = object_to_message(make_object())

        self.assertIn(f"URL: {message_utils.get_display_url()}file.txt", message)
        self.assertIn("Created at: 2024-01-02T03:04", message)
        self.assertIn("Content-Type: text/plain", message)
        self.assertIn("Size: 123 bytes", message)
        self.assertIn("Hash: abc123", message)


class TestObjectBatchToMessage(unittest.TestCase):
    def test_joins_one_message_per_object(self) -> None:
        message = object_batch_to_message([make_object(), make_object()])

        self.assertEqual(message.count("URL: "), 2)


class TestSplitObjectsByMessageLength(unittest.TestCase):
    def test_empty_list(self) -> None:
        self.assertEqual(split_objects_by_message_length([], 2000), [])

    def test_keeps_small_batches_together(self) -> None:
        objs = [make_object(), make_object()]

        batches = split_objects_by_message_length(objs, 2000)

        self.assertEqual(batches, [objs])

    def test_splits_when_limit_is_exceeded(self) -> None:
        objs = [make_object(), make_object(), make_object()]
        max_length = len(object_to_message(make_object())) + 1

        batches = split_objects_by_message_length(objs, max_length)

        self.assertEqual(len(batches), 3)
        for batch in batches:
            self.assertLessEqual(len(object_batch_to_message(batch)), max_length)

    def test_oversized_single_object_gets_its_own_batch(self) -> None:
        objs = [make_object(), make_object()]

        batches = split_objects_by_message_length(objs, 1)

        self.assertEqual(batches, [[objs[0]], [objs[1]]])


if __name__ == "__main__":
    unittest.main()

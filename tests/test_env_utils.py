import unittest
from unittest import mock

from src.env_utils import validate_env


class TestValidateEnv(unittest.TestCase):
    def test_passes_when_variables_are_set(self) -> None:
        with (
            mock.patch("src.env_utils.GOOGLE_BUCKET_NAME", "bucket"),
            mock.patch("src.env_utils.DISCORD_WEBHOOK", "123/abc"),
        ):
            validate_env()

    def test_raises_listing_missing_variables(self) -> None:
        with (
            mock.patch("src.env_utils.GOOGLE_BUCKET_NAME", None),
            mock.patch("src.env_utils.DISCORD_WEBHOOK", None),
            self.assertRaises(RuntimeError) as context,
        ):
            validate_env()

        self.assertIn("GOOGLE_BUCKET_NAME", str(context.exception))
        self.assertIn("DISCORD_WEBHOOK", str(context.exception))


if __name__ == "__main__":
    unittest.main()

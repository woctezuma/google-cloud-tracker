import os

GOOGLE_BUCKET_NAME: str | None = os.environ.get("GOOGLE_BUCKET_NAME")
DISCORD_WEBHOOK: str | None = os.environ.get("DISCORD_WEBHOOK")


def validate_env() -> None:
    missing_variables = [
        name
        for name, value in [
            ("GOOGLE_BUCKET_NAME", GOOGLE_BUCKET_NAME),
            ("DISCORD_WEBHOOK", DISCORD_WEBHOOK),
        ]
        if not value
    ]
    if missing_variables:
        message = f"Missing environment variables: {', '.join(missing_variables)}"
        raise RuntimeError(message)

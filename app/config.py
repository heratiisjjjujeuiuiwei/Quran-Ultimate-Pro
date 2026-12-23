
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    bot_token: str
    owner_id: int


def load_config() -> Config:
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    owner_id = os.getenv("OWNER_ID", "").strip()

    if not bot_token:
        raise RuntimeError("BOT_TOKEN is missing")

    if not owner_id:
        raise RuntimeError("OWNER_ID is missing")

    try:
        owner_id_number = int(owner_id)
    except ValueError:
        raise RuntimeError("OWNER_ID must be a number")

    return Config(
        bot_token=bot_token,
        owner_id=owner_id_number,
    )

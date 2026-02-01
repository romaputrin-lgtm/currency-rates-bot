"""Configuration settings for the currency rates bot."""

import os
from dataclasses import dataclass


@dataclass
class Config:
    """Bot configuration."""

    # Telegram Bot Token (get from @BotFather)
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")

    # CBR API URL for currency rates
    CBR_API_URL: str = "https://www.cbr.ru/scripts/XML_daily.asp"

    # Timezone for scheduled tasks
    TIMEZONE: str = "Europe/Moscow"

    # Daily notification time (24-hour format)
    NOTIFICATION_HOUR: int = 9
    NOTIFICATION_MINUTE: int = 0

    # Currencies to track
    TRACKED_CURRENCIES: tuple = ("USD", "EUR", "CNY")

    # Database file for subscribers
    SUBSCRIBERS_FILE: str = "subscribers.json"


config = Config()

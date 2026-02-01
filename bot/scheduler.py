"""Scheduler for daily currency rates notifications."""

import json
import logging
from pathlib import Path

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from bot.services.cbr_api import get_formatted_rates
from config import config

logger = logging.getLogger(__name__)


def load_subscribers() -> set[int]:
    """Load subscribers from JSON file."""
    subscribers_path = Path(config.SUBSCRIBERS_FILE)
    if subscribers_path.exists():
        with open(subscribers_path, "r") as f:
            return set(json.load(f))
    return set()


async def send_daily_rates(bot: Bot) -> None:
    """Send daily rates to all subscribers."""
    subscribers = load_subscribers()

    if not subscribers:
        logger.info("No subscribers to send rates to")
        return

    try:
        rates_text = await get_formatted_rates()
    except Exception as e:
        logger.error(f"Failed to fetch rates: {e}")
        return

    success_count = 0
    fail_count = 0

    for user_id in subscribers:
        try:
            await bot.send_message(
                chat_id=user_id,
                text=f"🌅 Доброе утро!\n\n{rates_text}",
                parse_mode="Markdown"
            )
            success_count += 1
        except Exception as e:
            logger.warning(f"Failed to send to {user_id}: {e}")
            fail_count += 1

    logger.info(f"Daily rates sent: {success_count} success, {fail_count} failed")


def setup_scheduler(bot: Bot) -> AsyncIOScheduler:
    """Set up the scheduler for daily notifications."""
    scheduler = AsyncIOScheduler(timezone=config.TIMEZONE)

    # Schedule daily notification at 9:00 AM Moscow time
    trigger = CronTrigger(
        hour=config.NOTIFICATION_HOUR,
        minute=config.NOTIFICATION_MINUTE,
        timezone=config.TIMEZONE
    )

    scheduler.add_job(
        send_daily_rates,
        trigger=trigger,
        args=[bot],
        id="daily_rates",
        name="Send daily currency rates",
        replace_existing=True
    )

    logger.info(
        f"Scheduler configured: daily rates at "
        f"{config.NOTIFICATION_HOUR:02d}:{config.NOTIFICATION_MINUTE:02d} {config.TIMEZONE}"
    )

    return scheduler

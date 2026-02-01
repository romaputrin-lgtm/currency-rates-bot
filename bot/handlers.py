"""Telegram bot command handlers."""

import json
import os
from pathlib import Path

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message

from bot.services.cbr_api import get_formatted_rates
from config import config

router = Router()

# Subscribers storage
SUBSCRIBERS_PATH = Path(config.SUBSCRIBERS_FILE)


def load_subscribers() -> set[int]:
    """Load subscribers from JSON file."""
    if SUBSCRIBERS_PATH.exists():
        with open(SUBSCRIBERS_PATH, "r") as f:
            return set(json.load(f))
    return set()


def save_subscribers(subscribers: set[int]) -> None:
    """Save subscribers to JSON file."""
    with open(SUBSCRIBERS_PATH, "w") as f:
        json.dump(list(subscribers), f)


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    """Handle /start command - subscribe to daily rates."""
    subscribers = load_subscribers()
    user_id = message.from_user.id

    if user_id in subscribers:
        await message.answer(
            "👋 Вы уже подписаны на рассылку курсов валют!\n\n"
            "Используйте /rates для получения текущих курсов.\n"
            "Используйте /stop для отписки от рассылки."
        )
    else:
        subscribers.add(user_id)
        save_subscribers(subscribers)
        await message.answer(
            "✅ *Вы подписались на ежедневную рассылку курсов валют!*\n\n"
            "Каждый день в 9:00 по Москве вы будете получать актуальные курсы USD, EUR и CNY.\n\n"
            "📌 *Доступные команды:*\n"
            "/rates - получить текущие курсы\n"
            "/stop - отписаться от рассылки",
            parse_mode="Markdown"
        )


@router.message(Command("stop"))
async def cmd_stop(message: Message) -> None:
    """Handle /stop command - unsubscribe from daily rates."""
    subscribers = load_subscribers()
    user_id = message.from_user.id

    if user_id in subscribers:
        subscribers.discard(user_id)
        save_subscribers(subscribers)
        await message.answer(
            "😢 Вы отписались от рассылки курсов валют.\n\n"
            "Чтобы подписаться снова, используйте /start"
        )
    else:
        await message.answer(
            "ℹ️ Вы не были подписаны на рассылку.\n"
            "Используйте /start для подписки."
        )


@router.message(Command("rates"))
async def cmd_rates(message: Message) -> None:
    """Handle /rates command - get current rates."""
    await message.answer("⏳ Загружаю курсы валют...")

    try:
        rates_text = await get_formatted_rates()
        await message.answer(rates_text, parse_mode="Markdown")
    except Exception as e:
        await message.answer(
            "❌ Ошибка при получении курсов валют. Попробуйте позже."
        )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    """Handle /help command."""
    await message.answer(
        "🤖 *Бот курсов валют ЦБ РФ*\n\n"
        "Этот бот отправляет актуальные курсы валют Центрального Банка России.\n\n"
        "📌 *Команды:*\n"
        "/start - подписаться на ежедневную рассылку\n"
        "/rates - получить текущие курсы\n"
        "/stop - отписаться от рассылки\n"
        "/help - справка\n\n"
        "📊 *Отслеживаемые валюты:*\n"
        "🇺🇸 USD - Доллар США\n"
        "🇪🇺 EUR - Евро\n"
        "🇨🇳 CNY - Китайский юань",
        parse_mode="Markdown"
    )

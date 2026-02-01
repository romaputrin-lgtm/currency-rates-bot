"""CBR (Central Bank of Russia) API client for fetching currency rates."""

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

import httpx

from config import config


@dataclass
class CurrencyRate:
    """Currency rate data."""

    code: str
    name: str
    nominal: int
    value: float
    date: datetime


class CBRApiClient:
    """Client for fetching currency rates from CBR API."""

    def __init__(self):
        self.api_url = config.CBR_API_URL
        self._client: Optional[httpx.AsyncClient] = None

    async def __aenter__(self):
        self._client = httpx.AsyncClient(timeout=30.0)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._client:
            await self._client.aclose()

    async def get_rates(self, currencies: tuple[str, ...] = None) -> list[CurrencyRate]:
        """
        Fetch currency rates from CBR API.

        Args:
            currencies: Tuple of currency codes to fetch (e.g., ("USD", "EUR")).
                       If None, returns all available currencies.

        Returns:
            List of CurrencyRate objects.
        """
        if currencies is None:
            currencies = config.TRACKED_CURRENCIES

        if self._client is None:
            raise RuntimeError("Client not initialized. Use async context manager.")

        response = await self._client.get(self.api_url)
        response.raise_for_status()

        return self._parse_xml(response.text, currencies)

    def _parse_xml(self, xml_content: str, currencies: tuple[str, ...]) -> list[CurrencyRate]:
        """Parse XML response from CBR API."""
        root = ET.fromstring(xml_content)

        # Get date from XML attribute
        date_str = root.attrib.get("Date", "")
        try:
            rate_date = datetime.strptime(date_str, "%d.%m.%Y")
        except ValueError:
            rate_date = datetime.now()

        rates = []
        for valute in root.findall("Valute"):
            char_code = valute.find("CharCode")
            if char_code is None or char_code.text not in currencies:
                continue

            name = valute.find("Name")
            nominal = valute.find("Nominal")
            value = valute.find("Value")

            if all(elem is not None for elem in [name, nominal, value]):
                # CBR uses comma as decimal separator
                value_float = float(value.text.replace(",", "."))
                rates.append(
                    CurrencyRate(
                        code=char_code.text,
                        name=name.text,
                        nominal=int(nominal.text),
                        value=value_float,
                        date=rate_date,
                    )
                )

        return rates


async def get_formatted_rates() -> str:
    """Get formatted currency rates string for Telegram message."""
    async with CBRApiClient() as client:
        rates = await client.get_rates()

    if not rates:
        return "Не удалось получить курсы валют."

    date_str = rates[0].date.strftime("%d.%m.%Y")
    lines = [f"📊 *Курсы валют ЦБ РФ на {date_str}*\n"]

    currency_emoji = {"USD": "🇺🇸", "EUR": "🇪🇺", "CNY": "🇨🇳"}

    for rate in rates:
        emoji = currency_emoji.get(rate.code, "💱")
        per_unit = rate.value / rate.nominal
        lines.append(f"{emoji} {rate.code}: *{per_unit:.4f}* ₽")

    return "\n".join(lines)

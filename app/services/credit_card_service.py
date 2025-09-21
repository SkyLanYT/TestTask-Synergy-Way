import asyncio
import re

import httpx
from faker import Faker
from httpx import RequestError

CC_URL = "https://random-data-api.com/api/v2/credit_cards"
fake = Faker()


def _mask(num: str) -> str:
    digits = re.sub(r"\D", "", num or "")
    if len(digits) < 4:
        return "****"
    return "**** **** **** " + digits[-4:]


async def _fetch_one():
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(CC_URL, params={"size": 1})
        r.raise_for_status()
        data = r.json()
        if isinstance(data, list):
            data = data[0]
        number = data.get("credit_card_number", "")
        return {
            "cc_number_masked": _mask(number),
            "cc_type": data.get("credit_card_type", ""),
            "iban": data.get("iban", None),
        }


def _fallback():
    number = fake.credit_card_number()
    return {
        "cc_number_masked": _mask(number),
        "cc_type": fake.credit_card_provider(),
        "iban": getattr(fake, "iban", lambda: None)(),
    }


def fetch_cc_for_user() -> dict:
    try:
        return asyncio.run(_fetch_one())
    except (RequestError, Exception):
        return _fallback()

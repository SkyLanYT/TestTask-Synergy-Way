import asyncio

import httpx
from faker import Faker
from httpx import RequestError

ADDR_URL = "https://random-data-api.com/api/v2/addresses"
fake = Faker()


async def _fetch_one():
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(ADDR_URL, params={"size": 1})
        r.raise_for_status()
        data = r.json()
        if isinstance(data, list):
            data = data[0]
        return {
            "street": data.get("street_address", ""),
            "city": data.get("city", ""),
            "state": data.get("state", ""),
            "country": data.get("country", ""),
            "zip_code": data.get("zip_code", ""),
        }


def _fallback():
    return {
        "street": fake.street_address(),
        "city": fake.city(),
        "state": fake.state(),
        "country": fake.country(),
        "zip_code": fake.postcode(),
    }


def fetch_address_for_user() -> dict:
    try:
        return asyncio.run(_fetch_one())
    except (RequestError, Exception):
        return _fallback()

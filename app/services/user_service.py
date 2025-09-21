import asyncio

import httpx

USERS_URL = "https://jsonplaceholder.typicode.com/users"


async def _fetch_json(url: str):
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(url)
        r.raise_for_status()
        return r.json()


def fetch_users_from_api() -> list[dict]:
    data = asyncio.run(_fetch_json(USERS_URL))
    users = []
    for item in data:
        users.append(
            {
                "external_id": item.get("id"),
                "name": item.get("name", ""),
                "username": item.get("username", ""),
                "email": item.get("email", ""),
            }
        )
    return users

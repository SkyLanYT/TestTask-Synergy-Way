import httpx


def test_address_service_fallback(monkeypatch):
    from app.services import address_service as svc

    async def _boom(*a, **k):
        raise httpx.RequestError("boom")

    monkeypatch.setattr(httpx.AsyncClient, "get", _boom)

    data = svc.fetch_address_for_user()
    assert {"street", "city", "state", "country", "zip_code"} <= data.keys()
    assert isinstance(data["street"], str) and data["street"]


def test_credit_card_service_fallback(monkeypatch):
    from app.services import credit_card_service as svc

    async def _boom(*a, **k):
        raise httpx.RequestError("boom")

    monkeypatch.setattr(httpx.AsyncClient, "get", _boom)

    data = svc.fetch_cc_for_user()
    assert {"cc_number_masked", "cc_type", "iban"} <= data.keys()
    assert data["cc_number_masked"].startswith("****")

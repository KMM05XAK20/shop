import hashlib
import hmac

from app.bank import verify_callback
from app.config import settings


def _sign(params: dict) -> str:
    data = "".join(f"{k};{v};" for k, v in sorted(params.items()))
    return hmac.new(
        settings.bank_callback_secret.encode(), data.encode(), hashlib.sha256
    ).hexdigest().upper()


def test_valid_checksum():
    params = {"mdOrder": "abc-123", "orderNumber": "1", "operation": "deposited", "status": "1"}
    params["checksum"] = _sign(params)
    assert verify_callback(params)


def test_tampered_checksum():
    params = {"mdOrder": "abc-123", "orderNumber": "1", "operation": "deposited", "status": "1"}
    params["checksum"] = _sign(params)
    params["status"] = "0"
    assert not verify_callback(params)


def test_no_checksum():
    assert not verify_callback({"mdOrder": "abc", "status": "1"})
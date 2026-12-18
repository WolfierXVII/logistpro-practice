"""Input validation and parsing for delivery cost calculation."""
from typing import Any, Optional

from models import DeliveryRequest

REQUIRED_FIELDS = ("distance", "weight")


def _is_number(x: Any) -> bool:
    """True if x is a number (int or float), False for bool and everything else."""
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def validate_raw(data: Any) -> bool:
    """Validate raw input dict. Returns True if data is suitable for parsing."""
    if data is None or not isinstance(data, dict):
        return False
    if any(field not in data for field in REQUIRED_FIELDS):
        return False
    if not _is_number(data["distance"]) or not _is_number(data["weight"]):
        return False
    if data["distance"] < 0 or data["weight"] < 0:
        return False
    return True


def parse_request(data: Any) -> Optional[DeliveryRequest]:
    """Parse raw input dict into a DeliveryRequest, or None if invalid."""
    if not validate_raw(data):
        return None

    value = data.get("value", 0)
    return DeliveryRequest(
        distance=float(data["distance"]),
        weight=float(data["weight"]),
        delivery_type=data.get("type", "standard"),
        fragile=bool(data.get("fragile", False)),
        value=float(value) if _is_number(value) else 0.0,
    )
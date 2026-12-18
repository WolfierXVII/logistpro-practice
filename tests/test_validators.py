"""Unit tests for validators: validation and parsing of raw input."""
import pytest

from models import DeliveryRequest
from validators import validate_raw, parse_request


# --- validate_raw ---
@pytest.mark.parametrize("data", [
    None,
    "not a dict",
    123,
    [],
    {},
    {"distance": 10},
    {"weight": 1},
    {"distance": -1, "weight": 1},
    {"distance": 10, "weight": -1},
])
def test_validate_raw_rejects_invalid(data):
    assert validate_raw(data) is False


def test_validate_raw_accepts_minimal():
    assert validate_raw({"distance": 0, "weight": 0}) is True


def test_validate_raw_accepts_extra_fields():
    data = {"distance": 10, "weight": 1, "type": "express",
            "fragile": True, "value": 1000}
    assert validate_raw(data) is True


# --- new behavior: non-numeric distance/weight -> False, not TypeError ---
def test_validate_raw_rejects_string_distance():
    assert validate_raw({"distance": "abc", "weight": 1}) is False


def test_validate_raw_rejects_none_distance():
    assert validate_raw({"distance": None, "weight": 1}) is False


def test_validate_raw_rejects_bool_distance():
    # bool is a subclass of int in Python, but should not be accepted as distance
    assert validate_raw({"distance": True, "weight": 1}) is False


# --- parse_request ---
def test_parse_request_returns_none_for_invalid():
    assert parse_request(None) is None
    assert parse_request({}) is None
    assert parse_request({"distance": "abc", "weight": 1}) is None


def test_parse_request_returns_dataclass():
    req = parse_request({"distance": 10, "weight": 2})
    assert isinstance(req, DeliveryRequest)
    assert req.distance == 10.0
    assert req.weight == 2.0
    assert req.delivery_type == "standard"
    assert req.fragile is False
    assert req.value == 0.0


def test_parse_request_fills_optional_fields():
    req = parse_request({
        "distance": 25, "weight": 3,
        "type": "express", "fragile": True, "value": 5000,
    })
    assert req.delivery_type == "express"
    assert req.fragile is True
    assert req.value == 5000.0


def test_parse_request_handles_none_value():
    # New behavior: None value is treated as 0.0, not a TypeError
    req = parse_request({"distance": 10, "weight": 1, "value": None})
    assert req is not None
    assert req.value == 0.0


def test_parse_request_casts_numbers_to_float():
    req = parse_request({"distance": 10, "weight": 1})
    assert isinstance(req.distance, float)
    assert isinstance(req.weight, float)
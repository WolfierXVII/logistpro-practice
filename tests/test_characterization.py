import pytest


# --- 7 примеров из задания ---
EXAMPLES = [
    ({"distance": 5,   "weight": 0.5, "type": "standard"}, 300.0),
    ({"distance": 25,  "weight": 3,   "type": "express"}, 675.0),
    ({"distance": 150, "weight": 25,  "type": "same_day",
      "fragile": True, "value": 10000}, 2850.0),
    ({"distance": 10,  "weight": 1,   "type": "standard"}, 300.0),
    ({"distance": 50,  "weight": 5,   "type": "standard"}, 450.0),
    ({"distance": 100, "weight": 20,  "type": "standard"}, 800.0),
    ({"distance": 0,   "weight": 0,   "type": "standard"}, 300.0),
]


@pytest.mark.parametrize("data,expected", EXAMPLES)
def test_examples_from_task(legacy, data, expected):
    assert legacy.calc_delivery(data) == expected


# --- границы ступеней расстояния ---
DISTANCE_BOUNDARIES = [
    (10,    1, 300.0),   # 200 + 0 = 200 -> min 300
    (10.01, 1, 350.0),   # 350 + 0
    (50,    1, 350.0),   # 350 + 0 = 350
    (50.01, 1, 500.0),   # 500 + 0
    (100,   1, 500.0),
    (100.01, 1, 500.05), # 500 + 0.01*5 = 500.05
]


@pytest.mark.parametrize("distance,weight,expected", DISTANCE_BOUNDARIES)
def test_distance_tier_boundaries(legacy, distance, weight, expected):
    data = {"distance": distance, "weight": weight, "type": "standard"}
    assert legacy.calc_delivery(data) == expected


# --- границы ступеней веса ---
WEIGHT_BOUNDARIES = [
    (100, 1,    500.0),  # 500 + 0 = 500? нет: 500+0=500, но на самом деле base=500, w=1 -> +0 -> 500
    (100, 1.01, 600.0),  # 500 + 100
    (100, 5,    600.0),  # 500 + 100
    (100, 5.01, 800.0),  # 500 + 300
    (100, 20,   800.0),  # 500 + 300
    (100, 20.01, 800.5), # 500 + 300 + 0.01*50 = 800.5
]


@pytest.mark.parametrize("distance,weight,expected", WEIGHT_BOUNDARIES)
def test_weight_tier_boundaries(legacy, distance, weight, expected):
    data = {"distance": distance, "weight": weight, "type": "standard"}
    assert legacy.calc_delivery(data) == expected


# --- тип доставки ---
def test_unknown_type_falls_back_to_standard(legacy):
    data = {"distance": 10, "weight": 1, "type": "unknown"}
    assert legacy.calc_delivery(data) == 300.0


def test_same_day_multiplier(legacy):
    data = {"distance": 10, "weight": 1, "type": "same_day"}
    # 200 * 2.0 = 400
    assert legacy.calc_delivery(data) == 400.0


# --- страховка ---
def test_insurance_absent_or_zero(legacy):
    base = legacy.calc_delivery({"distance": 10, "weight": 1})
    for v in (0, None):
        data = {"distance": 10, "weight": 1, "value": v} if v is not None else {"distance": 10, "weight": 1}
        assert legacy.calc_delivery(data) == base


def test_insurance_capped_at_500(legacy):
    # value = 100000 -> 1% = 1000, но максимум 500
    data = {"distance": 10, "weight": 1, "value": 100000}
    # 200 (base) + 500 (ins) = 700
    assert legacy.calc_delivery(data) == 700.0


# --- невалидный ввод ---
@pytest.mark.parametrize("data", [
    None,
    "not a dict",
    123,
    {},
    {"distance": 10},
    {"weight": 1},
    {"distance": -1, "weight": 1},
    {"distance": 10, "weight": -1},
])
def test_invalid_input_returns_none(legacy, data):
    assert legacy.calc_delivery(data) is None


# --- обратная совместимость ---
def test_calculate_alias(legacy):
    data = {"distance": 25, "weight": 3, "type": "express"}
    assert legacy.calculate(data) == legacy.calc_delivery(data)


def test_format_result(legacy):
    assert legacy.format_result(None) == "error: invalid input"
    assert legacy.format_result(300.0) == "300.0 rub"
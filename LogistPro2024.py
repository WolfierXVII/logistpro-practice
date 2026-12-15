# delivery cost calculator module
# company: LogistPro
# author: ivanov
# date: 2024-02-10
# version: 1.4
#
# calculates delivery cost based on distance, weight, type, fragility and value
# rules are from the old excel table which was used by the sales dept
# todo: rewrite this, its a mess

import json
import sys

# ---- constants ----
# base cost by distance
BASE_10 = 200
BASE_50 = 350
BASE_100 = 500
BASE_OVER = 500
PER_KM_OVER_100 = 5

# weight surcharge
W1 = 100
W5 = 300
W20 = 300
W_PER_KG_OVER_20 = 50

# type multipliers
STANDARD = 1.0
EXPRESS = 1.5
SAME_DAY = 2.0

# extras
FRAGILE_EXTRA = 150
INSURANCE_PERCENT = 0.01
INSURANCE_MAX = 500
MIN_COST = 300

# ---------- helpers ----------

def get_base(distance):
    # base cost by distance
    if distance <= 10:
        return BASE_10
    elif distance <= 50:
        return BASE_50
    elif distance <= 100:
        return BASE_100
    else:
        return BASE_OVER + (distance - 100) * PER_KM_OVER_100


def get_weight_surcharge(w):
    # weight surcharge
    if w <= 1:
        return 0
    elif w <= 5:
        return W1
    elif w <= 20:
        return W5
    else:
        return W20 + (w - 20) * W_PER_KG_OVER_20


def get_mult(t):
    # multiplier by delivery type
    if t == 'express':
        return EXPRESS
    elif t == 'same_day':
        return SAME_DAY
    else:
        # standard or unknown
        return STANDARD


def validate(data):
    # basic validation
    if data is None:
        return False
    if not isinstance(data, dict):
        return False
    if 'distance' not in data:
        return False
    if 'weight' not in data:
        return False
    if data['distance'] < 0:
        return False
    if data['weight'] < 0:
        return False
    return True


# ---------- main ----------

def calc_delivery(data):
    # main calculation function
    # input: dict with keys distance, weight, type, fragile, value
    # output: cost in rub, or None if input is invalid

    if not validate(data):
        return None

    x = data['distance']
    w = data['weight']

    # step 1: base by distance
    res = get_base(x)

    # step 2: weight surcharge
    res = res + get_weight_surcharge(w)

    # step 3: type multiplier
    t = data.get('type', 'standard')
    res = res * get_mult(t)

    # step 4: fragile
    f = data.get('fragile', False)
    if f == True:
        res = res + FRAGILE_EXTRA
    else:
        # not fragile
        pass

    # step 5: insurance
    v = data.get('value', 0)
    if v > 0:
        ins = v * INSURANCE_PERCENT
        if ins > INSURANCE_MAX:
            ins = INSURANCE_MAX
        res = res + ins

    # step 6: minimum
    if res < MIN_COST:
        res = MIN_COST

    # step 7: round
    return round(res, 2)


# alias for backward compatibility
# some old code calls calculate() instead of calc_delivery()
def calculate(data):
    return calc_delivery(data)


# ---- old version, kept for reference ----
# def calc_delivery_old(data):
#     x = data['distance']
#     w = data['weight']
#     if x <= 10:
#         base = 200
#     elif x <= 50:
#         base = 350
#     elif x <= 100:
#         base = 500
#     else:
#         base = 500 + (x - 100) * 5
#     if w <= 1:
#         ws = 0
#     elif w <= 5:
#         ws = 100
#     elif w <= 20:
#         ws = 300
#     else:
#         ws = 300 + (w - 20) * 50
#     total = base + ws
#     t = data.get('type', 'standard')
#     if t == 'express':
#         total = total * 1.5
#     elif t == 'same_day':
#         total = total * 2
#     if data.get('fragile', False):
#         total = total + 150
#     v = data.get('value', 0)
#     if v > 0:
#         ins = v * 0.01
#         if ins > 500:
#             ins = 500
#         total = total + ins
#     if total < 300:
#         total = 300
#     return round(total, 2)


def format_result(cost):
    # pretty-print result
    if cost is None:
        return "error: invalid input"
    return str(cost) + " rub"


# ---- test block ----
if __name__ == '__main__':
    tests = [
        {'distance': 5, 'weight': 0.5, 'type': 'standard'},
        {'distance': 25, 'weight': 3, 'type': 'express'},
        {'distance': 150, 'weight': 25, 'type': 'same_day', 'fragile': True, 'value': 10000},
        {'distance': 10, 'weight': 1, 'type': 'standard'},
        {'distance': 50, 'weight': 5, 'type': 'standard'},
        {'distance': 100, 'weight': 20, 'type': 'standard'},
        {'distance': 0, 'weight': 0, 'type': 'standard'},
    ]
    for tc in tests:
        print(tc, '->', calc_delivery(tc))
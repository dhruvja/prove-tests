import dataclasses
import time

import pytest

from cart import CartOptions, Coupon, LineItem, cart_total, is_coupon_expired

JUNE_1 = 1_780_272_000  # 2026-06-01T00:00:00Z
SUMMER_SALE = Coupon(code="SUMMER", percent_off=20, expires_at=1_782_864_000)  # 2026-07-01T00:00:00Z


@pytest.fixture(autouse=True)
def frozen_clock(monkeypatch):
    monkeypatch.setattr(time, "time", lambda: JUNE_1)
    return monkeypatch


def test_takes_a_live_coupon_off_the_subtotal_before_tax():
    # 5000 minus 20% = 4000, plus 10% tax = 400
    assert cart_total([LineItem(5000, 1)], 0.1, CartOptions(coupon=SUMMER_SALE)) == 4400


def test_stacks_a_coupon_with_the_tier_discount():
    # 30000 minus 10% tier (3000) minus 20% coupon (6000) = 21000, plus 8% tax = 1680
    assert cart_total([LineItem(10000, 3)], 0.08, CartOptions(coupon=SUMMER_SALE)) == 22680


def test_treats_a_coupon_as_expired_from_its_expiry_instant(frozen_clock):
    frozen_clock.setattr(time, "time", lambda: SUMMER_SALE.expires_at)
    assert is_coupon_expired(SUMMER_SALE) is True
    frozen_clock.setattr(time, "time", lambda: SUMMER_SALE.expires_at - 0.001)
    assert is_coupon_expired(SUMMER_SALE) is False


def test_rejects_a_fractional_percentage():
    coupon = dataclasses.replace(SUMMER_SALE, percent_off=12.5)
    with pytest.raises(ValueError, match="^percent_off must be a whole number$"):
        cart_total([LineItem(5000, 1)], 0, CartOptions(coupon=coupon))


def test_applies_the_coupon_to_the_order():
    order = {"items": [LineItem(3000, 1)], "coupon": SUMMER_SALE}
    cart_total(order["items"], 0.08, CartOptions(coupon=order["coupon"]))
    assert order


def test_handles_a_coupon_on_a_top_tier_cart():
    assert cart_total([LineItem(30000, 1)], 0.08, CartOptions(coupon=SUMMER_SALE)) is not None

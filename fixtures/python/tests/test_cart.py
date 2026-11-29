import pytest

from cart import LineItem, cart_total


def test_sums_line_items_and_adds_tax():
    # 2 x 1000 + 500 = 2500, 8% tax = 200
    assert cart_total([LineItem(1000, 2), LineItem(500, 1)], 0.08) == 2700


def test_rejects_a_negative_tax_rate():
    with pytest.raises(ValueError, match="must not be negative"):
        cart_total([], -0.1)


def test_rounds_tax_to_the_nearest_cent():
    # 999 x 7.5% = 74.925, rounds to 75
    assert cart_total([LineItem(999, 1)], 0.075) == 1074

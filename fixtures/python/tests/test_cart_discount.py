from unittest import mock

from cart import LineItem, cart_total


def test_applies_the_tier_discount_to_the_subtotal():
    with mock.patch("cart.cart.tier_discount_cents", return_value=500) as tier_discount:
        cart_total([LineItem(12000, 1)], 0.08)
    tier_discount.assert_called_once_with(12000)

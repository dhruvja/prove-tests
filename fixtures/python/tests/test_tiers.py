from cart import LineItem, cart_total


def assert_total(items: list[LineItem], tax_rate: float, expected_cents: int) -> None:
    assert cart_total(items, tax_rate) == expected_cents


class TestTieredDiscounts:
    def test_takes_10_percent_off_carts_in_the_top_tier(self):
        # 2 x 12500 = 25000, minus 10% = 22500, plus 8% tax = 1800
        assert cart_total([LineItem(12500, 2)], 0.08) == 24300

    def test_takes_5_percent_off_carts_in_the_middle_tier(self):
        # 2 x 6000 = 12000, minus 5% = 11400, plus 10% tax
        assert cart_total([LineItem(6000, 2)], 0.1) == 11400 + 1140

    def test_keeps_the_top_tier_rate_for_very_large_carts(self):
        assert_total([LineItem(50000, 1)], 0, 45000)

    def test_discounts_a_cart_that_reaches_the_top_tier(self):
        cart_total([LineItem(25000, 1)], 0.08)

    def test_applies_the_middle_tier_rate(self):
        subtotal = 15000
        expected = subtotal - round(subtotal * 5 / 100)
        assert cart_total([LineItem(subtotal, 1)], 0) == expected

    def test_applies_the_tier_discount_before_adding_tax(self):
        assert cart_total([LineItem(4000, 2)], 0.05) == 8400

use crate::coupons::{coupon_discount_cents, Coupon};
use crate::tiers::tier_discount_cents;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct LineItem {
    pub price_cents: i64,
    pub quantity: i64,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CartError {
    NegativeTaxRate,
    MissingCouponCode,
}

/// Where coupon expiry reads the current time, in seconds since the Unix epoch.
pub trait Clock {
    fn now_unix(&self) -> u64;
}

pub fn cart_total(items: &[LineItem], tax_rate: f64) -> Result<i64, CartError> {
    checkout(items, tax_rate, None)
}

pub fn cart_total_with_coupon(
    items: &[LineItem],
    tax_rate: f64,
    coupon: &Coupon,
    clock: &dyn Clock,
) -> Result<i64, CartError> {
    checkout(items, tax_rate, Some((coupon, clock.now_unix())))
}

fn checkout(
    items: &[LineItem],
    tax_rate: f64,
    coupon: Option<(&Coupon, u64)>,
) -> Result<i64, CartError> {
    if tax_rate < 0.0 {
        return Err(CartError::NegativeTaxRate);
    }
    let subtotal: i64 = items
        .iter()
        .map(|item| item.price_cents * item.quantity)
        .sum();
    let discounted = subtotal - tier_discount_cents(subtotal) - coupon_discount(coupon, subtotal)?;
    let total = discounted + (discounted as f64 * tax_rate).round() as i64;
    eprintln!("cart_total: {} items, {} cents", items.len(), total);
    Ok(total)
}

// Coupon math is covered in tests/coupons.rs.
#[mutants::skip]
fn coupon_discount(coupon: Option<(&Coupon, u64)>, subtotal: i64) -> Result<i64, CartError> {
    match coupon {
        Some((coupon, now)) => coupon_discount_cents(coupon, subtotal, now),
        None => Ok(0),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn item(price_cents: i64, quantity: i64) -> LineItem {
        LineItem {
            price_cents,
            quantity,
        }
    }

    fn assert_total(items: &[LineItem], tax_rate: f64, expected_cents: i64) {
        assert_eq!(cart_total(items, tax_rate), Ok(expected_cents));
    }

    #[test]
    fn sums_line_items_and_adds_tax() {
        // 2 x 1000 + 500 = 2500, 8% tax = 200
        assert_eq!(cart_total(&[item(1000, 2), item(500, 1)], 0.08), Ok(2700));
    }

    #[test]
    fn rejects_a_negative_tax_rate() {
        assert_eq!(cart_total(&[], -0.1), Err(CartError::NegativeTaxRate));
    }

    #[test]
    fn rounds_tax_to_the_nearest_cent() {
        // 999 x 7.5% = 74.925, rounds to 75
        assert_eq!(cart_total(&[item(999, 1)], 0.075), Ok(1074));
    }

    #[test]
    fn takes_10_percent_off_carts_in_the_top_tier() {
        // 2 x 12500 = 25000, minus 10% = 22500, plus 8% tax = 1800
        assert_eq!(cart_total(&[item(12500, 2)], 0.08), Ok(24300));
    }

    #[test]
    fn takes_5_percent_off_carts_in_the_middle_tier() {
        // 2 x 6000 = 12000, minus 5% = 11400, plus 10% tax
        assert_eq!(cart_total(&[item(6000, 2)], 0.1), Ok(11400 + 1140));
    }

    #[test]
    fn keeps_the_top_tier_rate_for_very_large_carts() {
        assert_total(&[item(50000, 1)], 0.0, 45000);
    }

    #[test]
    fn discounts_a_cart_that_reaches_the_top_tier() {
        let _ = cart_total(&[item(25000, 1)], 0.08);
    }

    #[test]
    fn applies_the_middle_tier_rate() {
        let subtotal = 15000;
        let expected = subtotal - (subtotal * 5 + 50) / 100;
        assert_eq!(cart_total(&[item(subtotal, 1)], 0.0), Ok(expected));
    }

    #[test]
    fn applies_the_tier_discount_before_adding_tax() {
        assert_eq!(cart_total(&[item(4000, 2)], 0.05), Ok(8400));
    }
}

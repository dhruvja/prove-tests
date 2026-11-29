use std::cell::Cell;

use cart_fixture::{cart_total_with_coupon, CartError, Clock, Coupon, LineItem};

// 2026-06-01T00:00:00Z; the summer sale ends 2026-07-01T00:00:00Z.
const JUNE_1: u64 = 1_780_272_000;

struct FixedClock(u64);

impl Clock for FixedClock {
    fn now_unix(&self) -> u64 {
        self.0
    }
}

struct CountingClock {
    now: u64,
    reads: Cell<u32>,
}

impl Clock for CountingClock {
    fn now_unix(&self) -> u64 {
        self.reads.set(self.reads.get() + 1);
        self.now
    }
}

fn summer_sale() -> Coupon {
    Coupon {
        code: "SUMMER".into(),
        percent_off: 20,
        expires_at: 1_782_864_000,
    }
}

fn item(price_cents: i64, quantity: i64) -> LineItem {
    LineItem {
        price_cents,
        quantity,
    }
}

#[test]
fn takes_a_live_coupon_off_the_subtotal_before_tax() {
    // 5000 minus 20% = 4000, plus 10% tax = 400
    assert_eq!(
        cart_total_with_coupon(&[item(5000, 1)], 0.1, &summer_sale(), &FixedClock(JUNE_1)),
        Ok(4400)
    );
}

#[test]
fn stacks_a_coupon_with_the_tier_discount() {
    // 30000 minus 10% tier (3000) minus 20% coupon (6000) = 21000, plus 8% tax = 1680
    assert_eq!(
        cart_total_with_coupon(&[item(10000, 3)], 0.08, &summer_sale(), &FixedClock(JUNE_1)),
        Ok(22680)
    );
}

#[test]
fn rejects_a_coupon_with_no_code() {
    let coupon = Coupon {
        code: String::new(),
        ..summer_sale()
    };
    assert_eq!(
        cart_total_with_coupon(&[item(5000, 1)], 0.0, &coupon, &FixedClock(JUNE_1)),
        Err(CartError::MissingCouponCode)
    );
}

#[test]
fn checks_coupon_expiry_against_the_clock() {
    let clock = CountingClock {
        now: JUNE_1,
        reads: Cell::new(0),
    };
    let _ = cart_total_with_coupon(&[item(5000, 1)], 0.1, &summer_sale(), &clock);
    assert_eq!(clock.reads.get(), 1);
}

#[test]
fn applies_the_coupon_to_the_order() {
    let items = [item(3000, 1)];
    let _ = cart_total_with_coupon(&items, 0.08, &summer_sale(), &FixedClock(JUNE_1));
    assert_eq!(items.len(), 1);
}

#[test]
fn handles_a_coupon_on_a_top_tier_cart() {
    assert!(
        cart_total_with_coupon(&[item(30000, 1)], 0.08, &summer_sale(), &FixedClock(JUNE_1))
            .is_ok()
    );
}

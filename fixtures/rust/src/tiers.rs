struct Tier {
    below_cents: i64,
    percent_off: i64,
}

/// Carts below `below_cents` get `percent_off`; carts at or above the last bound get the top rate.
const TIERS: [Tier; 2] = [
    Tier {
        below_cents: 10000,
        percent_off: 0,
    },
    Tier {
        below_cents: 20000,
        percent_off: 5,
    },
];
const TOP_PERCENT_OFF: i64 = 10;

pub fn tier_discount_cents(subtotal_cents: i64) -> i64 {
    let percent_off = match TIERS.iter().find(|tier| subtotal_cents < tier.below_cents) {
        Some(tier) => tier.percent_off,
        None => TOP_PERCENT_OFF,
    };
    (subtotal_cents * percent_off + 50) / 100
}

pub fn next_tier_threshold_cents(subtotal_cents: i64) -> Option<i64> {
    TIERS
        .iter()
        .map(|tier| tier.below_cents)
        .find(|&below| below > subtotal_cents)
}

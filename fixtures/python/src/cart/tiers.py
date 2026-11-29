# (minimum subtotal in cents, percent off), highest tier first
TIERS = [
    (20000, 10),
    (10000, 5),
]


def tier_discount_cents(subtotal_cents: int) -> int:
    for min_subtotal_cents, percent_off in TIERS:
        if subtotal_cents >= min_subtotal_cents:
            return round(subtotal_cents * percent_off / 100)
    return 0


def next_tier_threshold_cents(subtotal_cents: int) -> int | None:
    return next((minimum for minimum, _ in reversed(TIERS) if minimum > subtotal_cents), None)

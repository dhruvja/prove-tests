from .coupons import Coupon

SEASONAL_COUPONS = [
    Coupon(code="WINTER", percent_off=15, expires_at=1_803_772_800),
    Coupon(code="SPRING", percent_off=10, expires_at=1_811_548_800),
]


def find_seasonal_coupon(code: str) -> Coupon | None:
    return next((coupon for coupon in SEASONAL_COUPONS if coupon.code == code), None)

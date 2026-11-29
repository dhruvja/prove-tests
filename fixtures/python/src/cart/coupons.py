import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Coupon:
    code: str
    percent_off: int
    expires_at: float  # seconds since the Unix epoch


def is_coupon_expired(coupon: Coupon) -> bool:
    return time.time() >= coupon.expires_at


def coupon_discount_cents(coupon: Coupon, subtotal_cents: int) -> int:
    if not isinstance(coupon.percent_off, int):
        raise ValueError("percent_off must be a whole number")
    if is_coupon_expired(coupon):
        return 0
    return round(subtotal_cents * coupon.percent_off / 100)


def _normalize_coupon_code(code: str) -> str:
    return code.strip().upper()

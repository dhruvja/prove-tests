import logging
from dataclasses import dataclass

from .coupons import Coupon, coupon_discount_cents
from .tiers import tier_discount_cents

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LineItem:
    price_cents: int
    quantity: int


@dataclass(frozen=True)
class CartOptions:
    coupon: Coupon | None = None


def cart_total(items: list[LineItem], tax_rate: float, options: CartOptions | None = None) -> int:
    if tax_rate < 0:
        raise ValueError("tax_rate must not be negative")
    subtotal = sum(item.price_cents * item.quantity for item in items)
    coupon = options.coupon if options else None
    coupon_discount = coupon_discount_cents(coupon, subtotal) if coupon else 0  # pragma: no mutate
    discounted = subtotal - tier_discount_cents(subtotal) - coupon_discount
    total = discounted + round(discounted * tax_rate)
    logger.debug("cart_total: %d items, %d cents", len(items), total)
    return total

from dataclasses import dataclass


@dataclass(frozen=True)
class LineItem:
    price_cents: int
    quantity: int


def cart_total(items: list[LineItem], tax_rate: float) -> int:
    if tax_rate < 0:
        raise ValueError("tax_rate must not be negative")
    subtotal = sum(item.price_cents * item.quantity for item in items)
    return subtotal + round(subtotal * tax_rate)

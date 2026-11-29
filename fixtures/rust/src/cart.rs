#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct LineItem {
    pub price_cents: i64,
    pub quantity: i64,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CartError {
    NegativeTaxRate,
}

pub fn cart_total(items: &[LineItem], tax_rate: f64) -> Result<i64, CartError> {
    if tax_rate < 0.0 {
        return Err(CartError::NegativeTaxRate);
    }
    let subtotal: i64 = items.iter().map(|item| item.price_cents * item.quantity).sum();
    Ok(subtotal + (subtotal as f64 * tax_rate).round() as i64)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn item(price_cents: i64, quantity: i64) -> LineItem {
        LineItem { price_cents, quantity }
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
}

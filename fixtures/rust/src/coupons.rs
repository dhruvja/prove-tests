use crate::cart::CartError;

pub struct Coupon {
    pub code: String,
    pub percent_off: u32,
    pub expires_at: u64,
}

/// A coupon is live until its expiry instant, and expired from that instant on.
pub fn is_coupon_live(coupon: &Coupon, now: u64) -> bool {
    now < coupon.expires_at
}

pub(crate) fn coupon_discount_cents(
    coupon: &Coupon,
    subtotal_cents: i64,
    now: u64,
) -> Result<i64, CartError> {
    if coupon.code.is_empty() {
        return Err(CartError::MissingCouponCode);
    }
    if !is_coupon_live(coupon, now) {
        return Ok(0);
    }
    Ok((subtotal_cents * i64::from(coupon.percent_off) + 50) / 100)
}

fn normalize_coupon_code(code: &str) -> String {
    code.trim().to_uppercase()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn treats_a_coupon_as_expired_from_its_expiry_instant() {
        let coupon = Coupon {
            code: "SUMMER".into(),
            percent_off: 20,
            expires_at: 1_782_864_000,
        };
        assert!(!is_coupon_live(&coupon, coupon.expires_at));
        assert!(is_coupon_live(&coupon, coupon.expires_at - 1));
    }
}

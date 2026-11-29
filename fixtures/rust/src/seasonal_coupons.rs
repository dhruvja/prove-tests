use crate::Coupon;

pub fn seasonal_coupons() -> Vec<Coupon> {
    vec![
        Coupon { code: "WINTER".into(), percent_off: 15, expires_at: 1_803_772_800 },
        Coupon { code: "SPRING".into(), percent_off: 10, expires_at: 1_811_548_800 },
    ]
}

pub fn find_seasonal_coupon(code: &str) -> Option<Coupon> {
    seasonal_coupons().into_iter().find(|coupon| coupon.code == code)
}

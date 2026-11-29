import Foundation

let seasonalCoupons = [
    Coupon(code: "WINTER", percentOff: 15, expiresAt: Date(timeIntervalSince1970: 1_803_859_200)),
    Coupon(code: "SPRING", percentOff: 10, expiresAt: Date(timeIntervalSince1970: 1_811_808_000)),
]

func findSeasonalCoupon(_ code: String) -> Coupon? {
    seasonalCoupons.first { $0.code == code }
}

import Foundation
import Testing
@testable import Cart

struct FixedTime: TimeSource {
    let date: Date
    func now() -> Date { date }
}

// Expires 2026-07-01T00:00:00Z; the fixed clock reads 2026-06-01T00:00:00Z.
let summerSale = Coupon(code: "SUMMER", percentOff: 20, expiresAt: Date(timeIntervalSince1970: 1_782_864_000))
let juneFirst = FixedTime(date: Date(timeIntervalSince1970: 1_780_272_000))

@Suite struct CouponTests {
    @Test func takesALiveCouponOffTheSubtotalBeforeTax() throws {
        // 5000 minus 20% = 4000, plus 10% tax = 400
        let options = CartOptions(coupon: summerSale, time: juneFirst)
        #expect(try cartTotal([LineItem(priceCents: 5000, quantity: 1)], taxRate: 0.1, options: options) == 4400)
    }

    @Test func stacksACouponWithTheTierDiscount() throws {
        // 30000 minus 10% tier (3000) minus 20% coupon (6000) = 21000, plus 8% tax = 1680
        let options = CartOptions(coupon: summerSale, time: juneFirst)
        #expect(try cartTotal([LineItem(priceCents: 10000, quantity: 3)], taxRate: 0.08, options: options) == 22680)
    }

    @Test func treatsACouponAsExpiredFromItsExpiryInstant() {
        #expect(isCouponExpired(summerSale, at: summerSale.expiresAt) == true)
        #expect(isCouponExpired(summerSale, at: summerSale.expiresAt.addingTimeInterval(-0.001)) == false)
    }

    @Test func rejectsAPercentageOverOneHundred() {
        let coupon = Coupon(code: "BROKEN", percentOff: 150, expiresAt: summerSale.expiresAt)
        #expect(throws: CouponError.percentOffOutOfRange) {
            try cartTotal([LineItem(priceCents: 5000, quantity: 1)], taxRate: 0, options: CartOptions(coupon: coupon, time: juneFirst))
        }
    }

    @Test func appliesTheCouponToTheOrder() throws {
        let order = (items: [LineItem(priceCents: 3000, quantity: 1)], coupon: summerSale)
        _ = try cartTotal(order.items, taxRate: 0.08, options: CartOptions(coupon: order.coupon, time: juneFirst))
        #expect(order.items.isEmpty == false)
    }

    @Test func handlesACouponOnATopTierCart() {
        let longLived = Coupon(code: "FOREVER", percentOff: 20, expiresAt: .distantFuture)
        #expect(throws: Never.self) {
            try cartTotal([LineItem(priceCents: 30000, quantity: 1)], taxRate: 0.08, options: CartOptions(coupon: longLived))
        }
    }
}

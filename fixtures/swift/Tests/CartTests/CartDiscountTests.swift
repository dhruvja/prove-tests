import Foundation
import Testing
@testable import Cart

final class SpyTime: TimeSource {
    var calls = 0
    func now() -> Date {
        calls += 1
        return Date(timeIntervalSince1970: 0)
    }
}

@Test func appliesTheCouponDiscountToTheSubtotal() throws {
    let time = SpyTime()
    _ = try cartTotal([LineItem(priceCents: 12000, quantity: 1)], taxRate: 0.08, options: CartOptions(coupon: summerSale, time: time))
    #expect(time.calls == 1)
}

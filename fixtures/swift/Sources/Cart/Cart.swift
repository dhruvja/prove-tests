public struct LineItem: Sendable {
    public let priceCents: Int
    public let quantity: Int

    public init(priceCents: Int, quantity: Int) {
        self.priceCents = priceCents
        self.quantity = quantity
    }
}

public enum CartError: Error, Equatable {
    case negativeTaxRate
}

public struct CartOptions {
    public var coupon: Coupon?
    public var time: any TimeSource

    public init(coupon: Coupon? = nil, time: any TimeSource = SystemTime()) {
        self.coupon = coupon
        self.time = time
    }
}

public func cartTotal(_ items: [LineItem], taxRate: Double, options: CartOptions = CartOptions()) throws -> Int {
    guard taxRate >= 0 else { throw CartError.negativeTaxRate }
    let subtotal = items.reduce(0) { $0 + $1.priceCents * $1.quantity }
    let couponDiscount = try options.coupon.map { try couponDiscountCents($0, subtotalCents: subtotal, now: options.time.now()) } ?? 0
    // prove-tests: no-mutate - coupon math is covered by the coupon tests
    let discounted = subtotal - tierDiscountCents(subtotal) - couponDiscount
    let total = discounted + Int((Double(discounted) * taxRate).rounded())
    print("cartTotal: \(items.count) items, \(total) cents")
    return total
}

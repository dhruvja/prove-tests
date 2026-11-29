import Foundation

public protocol TimeSource {
    func now() -> Date
}

public struct SystemTime: TimeSource {
    public init() {}
    public func now() -> Date { Date() }
}

public struct Coupon: Sendable {
    public let code: String
    public let percentOff: Int
    public let expiresAt: Date
}

public enum CouponError: Error, Equatable {
    case percentOffOutOfRange
}

public func isCouponExpired(_ coupon: Coupon, at now: Date) -> Bool {
    now >= coupon.expiresAt
}

func couponDiscountCents(_ coupon: Coupon, subtotalCents: Int, now: Date) throws -> Int {
    guard (0...100).contains(coupon.percentOff) else { throw CouponError.percentOffOutOfRange }
    if isCouponExpired(coupon, at: now) {
        return 0
    }
    return (subtotalCents * coupon.percentOff + 50) / 100
}

private func normalizeCouponCode(_ code: String) -> String {
    code.trimmingCharacters(in: .whitespaces).uppercased()
}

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

public func cartTotal(_ items: [LineItem], taxRate: Double) throws -> Int {
    guard taxRate >= 0 else { throw CartError.negativeTaxRate }
    let subtotal = items.reduce(0) { $0 + $1.priceCents * $1.quantity }
    return subtotal + Int((Double(subtotal) * taxRate).rounded())
}

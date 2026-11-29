import Testing
@testable import Cart

@Suite struct CartTotalTests {
    @Test func sumsLineItemsAndAddsTax() throws {
        // 2 x 1000 + 500 = 2500, 8% tax = 200
        let items = [LineItem(priceCents: 1000, quantity: 2), LineItem(priceCents: 500, quantity: 1)]
        #expect(try cartTotal(items, taxRate: 0.08) == 2700)
    }

    @Test func rejectsANegativeTaxRate() {
        #expect(throws: CartError.negativeTaxRate) { try cartTotal([], taxRate: -0.1) }
    }

    @Test func roundsTaxToTheNearestCent() throws {
        // 999 x 7.5% = 74.925, rounds to 75
        #expect(try cartTotal([LineItem(priceCents: 999, quantity: 1)], taxRate: 0.075) == 1074)
    }
}

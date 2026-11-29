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
}

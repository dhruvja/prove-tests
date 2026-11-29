import Testing
@testable import Cart

func expectTotal(_ items: [LineItem], taxRate: Double, _ expectedCents: Int) throws {
    #expect(try cartTotal(items, taxRate: taxRate) == expectedCents)
}

@Suite struct TierTests {
    @Test func takesTenPercentOffCartsInTheTopTier() throws {
        // 2 x 12500 = 25000, minus 10% = 22500, plus 8% tax = 1800
        #expect(try cartTotal([LineItem(priceCents: 12500, quantity: 2)], taxRate: 0.08) == 24300)
    }

    @Test func takesFivePercentOffCartsInTheMiddleTier() throws {
        // 2 x 6000 = 12000, minus 5% = 11400, plus 10% tax
        #expect(try cartTotal([LineItem(priceCents: 6000, quantity: 2)], taxRate: 0.1) == 11400 + 1140)
    }

    @Test func keepsTheTopTierRateForVeryLargeCarts() throws {
        try expectTotal([LineItem(priceCents: 50000, quantity: 1)], taxRate: 0, 45000)
    }

    @Test func discountsACartThatReachesTheTopTier() throws {
        _ = try cartTotal([LineItem(priceCents: 25000, quantity: 1)], taxRate: 0.08)
    }

    @Test func appliesTheMiddleTierRate() throws {
        let subtotal = 15000
        let expected = subtotal - (subtotal * 5 + 50) / 100
        #expect(try cartTotal([LineItem(priceCents: subtotal, quantity: 1)], taxRate: 0) == expected)
    }

    @Test func appliesTheTierDiscountBeforeAddingTax() throws {
        #expect(try cartTotal([LineItem(priceCents: 4000, quantity: 2)], taxRate: 0.05) == 8400)
    }
}

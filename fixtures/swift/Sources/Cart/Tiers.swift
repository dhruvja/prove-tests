struct Tier: Sendable {
    let minSubtotalCents: Int
    let percentOff: Int
}

let tiers = [
    Tier(minSubtotalCents: 20000, percentOff: 10),
    Tier(minSubtotalCents: 10000, percentOff: 5),
]

func tierDiscountCents(_ subtotalCents: Int) -> Int {
    guard let tier = tiers.first(where: { subtotalCents >= $0.minSubtotalCents }) else { return 0 }
    return (subtotalCents * tier.percentOff + 50) / 100
}

package func nextTierThresholdCents(after subtotalCents: Int) -> Int? {
    tiers.reversed().first(where: { $0.minSubtotalCents > subtotalCents })?.minSubtotalCents
}

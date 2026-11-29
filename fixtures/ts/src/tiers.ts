const TIERS = [
  { minSubtotalCents: 20000, percentOff: 10 },
  { minSubtotalCents: 10000, percentOff: 5 },
];

export function tierDiscountCents(subtotalCents: number): number {
  const tier = TIERS.find((t) => subtotalCents >= t.minSubtotalCents);
  return tier ? Math.round((subtotalCents * tier.percentOff) / 100) : 0;
}

export function nextTierThresholdCents(subtotalCents: number): number | undefined {
  return [...TIERS].reverse().find((t) => t.minSubtotalCents > subtotalCents)?.minSubtotalCents;
}

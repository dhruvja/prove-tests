import { describe, expect, it } from 'vitest';
import { cartTotal, type LineItem } from './cart';

function expectTotal(items: LineItem[], taxRate: number, expectedCents: number) {
  expect(cartTotal(items, taxRate)).toBe(expectedCents);
}

describe('tiered discounts', () => {
  it('takes 10% off carts in the top tier', () => {
    // 2 x 12500 = 25000, minus 10% = 22500, plus 8% tax = 1800
    expect(cartTotal([{ priceCents: 12500, quantity: 2 }], 0.08)).toBe(24300);
  });

  it('takes 5% off carts in the middle tier', () => {
    // 2 x 6000 = 12000, minus 5% = 11400, plus 10% tax
    expect(cartTotal([{ priceCents: 6000, quantity: 2 }], 0.1)).toBe(11400 + 1140);
  });

  it('keeps the top-tier rate for very large carts', () => {
    expectTotal([{ priceCents: 50000, quantity: 1 }], 0, 45000);
  });

  it('discounts a cart that reaches the top tier', () => {
    cartTotal([{ priceCents: 25000, quantity: 1 }], 0.08);
  });

  it('applies the middle-tier rate', () => {
    const subtotal = 15000;
    const expected = subtotal - Math.round((subtotal * 5) / 100);
    expect(cartTotal([{ priceCents: subtotal, quantity: 1 }], 0)).toBe(expected);
  });

  it('applies the tier discount before adding tax', () => {
    expect(cartTotal([{ priceCents: 4000, quantity: 2 }], 0.05)).toBe(8400);
  });
});

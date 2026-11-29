import { describe, expect, it } from 'vitest';
import { cartTotal } from './cart';

describe('cartTotal', () => {
  it('sums line items and adds tax', () => {
    // 2 x 1000 + 500 = 2500, 8% tax = 200
    expect(cartTotal([{ priceCents: 1000, quantity: 2 }, { priceCents: 500, quantity: 1 }], 0.08)).toBe(2700);
  });

  it('rejects a negative tax rate', () => {
    expect(() => cartTotal([], -0.1)).toThrow(RangeError);
  });
});

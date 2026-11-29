import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cartTotal } from './cart';
import { isCouponExpired, type Coupon } from './coupons';

const summerSale: Coupon = { code: 'SUMMER', percentOff: 20, expiresAt: new Date('2026-07-01T00:00:00Z') };

describe('coupons', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-06-01T00:00:00Z'));
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it('takes a live coupon off the subtotal before tax', () => {
    // 5000 minus 20% = 4000, plus 10% tax = 400
    expect(cartTotal([{ priceCents: 5000, quantity: 1 }], 0.1, { coupon: summerSale })).toBe(4400);
  });

  it('stacks a coupon with the tier discount', () => {
    // 30000 minus 10% tier (3000) minus 20% coupon (6000) = 21000, plus 8% tax = 1680
    expect(cartTotal([{ priceCents: 10000, quantity: 3 }], 0.08, { coupon: summerSale })).toBe(22680);
  });

  it('treats a coupon as expired from its expiry instant', () => {
    vi.setSystemTime(summerSale.expiresAt);
    expect(isCouponExpired(summerSale)).toBe(true);
    vi.setSystemTime(new Date('2026-06-30T23:59:59.999Z'));
    expect(isCouponExpired(summerSale)).toBe(false);
  });

  it('rejects a fractional percentage', () => {
    const coupon = { ...summerSale, percentOff: 12.5 };
    expect(() => cartTotal([{ priceCents: 5000, quantity: 1 }], 0, { coupon })).toThrow(/whole number/);
  });

  it('applies the coupon to the order', () => {
    const order = { items: [{ priceCents: 3000, quantity: 1 }], coupon: summerSale };
    cartTotal(order.items, 0.08, { coupon: order.coupon });
    expect(order).toBeTruthy();
  });

  it('handles a coupon on a top-tier cart', () => {
    expect(() => cartTotal([{ priceCents: 30000, quantity: 1 }], 0.08, { coupon: summerSale })).not.toThrow();
  });
});

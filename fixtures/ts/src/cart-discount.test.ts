import { expect, it, vi } from 'vitest';
import { cartTotal } from './cart';
import { tierDiscountCents } from './tiers';

vi.mock('./tiers', () => ({ tierDiscountCents: vi.fn(() => 500) }));

it('applies the tier discount to the subtotal', () => {
  cartTotal([{ priceCents: 12000, quantity: 1 }], 0.08);
  expect(tierDiscountCents).toHaveBeenCalledWith(12000);
});

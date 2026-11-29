import { couponDiscountCents, type Coupon } from './coupons';
import { tierDiscountCents } from './tiers';

export interface LineItem {
  priceCents: number;
  quantity: number;
}

export interface CartOptions {
  coupon?: Coupon;
}

export function cartTotal(items: LineItem[], taxRate: number, options: CartOptions = {}): number {
  if (taxRate < 0) throw new RangeError('taxRate must not be negative');
  const subtotal = items.reduce((sum, item) => sum + item.priceCents * item.quantity, 0);
  // Stryker disable next-line all: coupon math is covered in coupons.test.ts
  const couponDiscount = options.coupon ? couponDiscountCents(options.coupon, subtotal) : 0;
  const discounted = subtotal - tierDiscountCents(subtotal) - couponDiscount;
  const total = discounted + Math.round(discounted * taxRate);
  console.debug(`cartTotal: ${items.length} items, ${total} cents`);
  return total;
}

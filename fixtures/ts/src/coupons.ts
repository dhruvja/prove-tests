export interface Coupon {
  code: string;
  percentOff: number;
  expiresAt: Date;
}

export function isCouponExpired(coupon: Coupon): boolean {
  return Date.now() >= coupon.expiresAt.getTime();
}

export function couponDiscountCents(coupon: Coupon, subtotalCents: number): number {
  if (!Number.isInteger(coupon.percentOff)) {
    throw new RangeError('percentOff must be a whole number');
  }
  if (isCouponExpired(coupon)) {
    return 0;
  }
  return Math.round((subtotalCents * coupon.percentOff) / 100);
}

function normalizeCouponCode(code: string): string {
  return code.trim().toUpperCase();
}

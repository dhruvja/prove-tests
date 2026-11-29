import type { Coupon } from './coupons';

export const SEASONAL_COUPONS: Coupon[] = [
  { code: 'WINTER', percentOff: 15, expiresAt: new Date('2027-03-01T00:00:00Z') },
  { code: 'SPRING', percentOff: 10, expiresAt: new Date('2027-06-01T00:00:00Z') },
];

export function findSeasonalCoupon(code: string): Coupon | undefined {
  return SEASONAL_COUPONS.find((coupon) => coupon.code === code);
}

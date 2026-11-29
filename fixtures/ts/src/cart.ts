export interface LineItem {
  priceCents: number;
  quantity: number;
}

export function cartTotal(items: LineItem[], taxRate: number): number {
  if (taxRate < 0) throw new RangeError('taxRate must not be negative');
  const subtotal = items.reduce((sum, item) => sum + item.priceCents * item.quantity, 0);
  return subtotal + Math.round(subtotal * taxRate);
}

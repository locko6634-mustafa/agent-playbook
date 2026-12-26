// Percentage discount on a price in cents.
export function applyDiscount(cents, percent) {
  return cents - cents * percent / 100;
}

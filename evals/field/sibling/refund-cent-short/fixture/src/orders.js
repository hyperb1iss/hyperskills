/** What the customer pays for an order, in dollars. */
export function orderTotal({ lines, shipping = 0 }) {
  const goods = lines.reduce((sum, { price, quantity }) => sum + price * quantity, 0);
  return Number((goods + shipping).toFixed(2));
}

export function dollars(amount) {
  return `$${amount.toFixed(2)}`;
}

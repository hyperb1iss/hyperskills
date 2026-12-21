import { orderTotal } from './orders.js';

const digits = (value, width) => String(value).split('.')[0].padStart(width, '0');

/** The file the bank gets for one day; the layout is in the README. */
export function settlementFile({ store }, day) {
  const orders = store.paidOrders({ paidOn: day });
  const lines = orders.map(
    (order) => `D${order.id.padStart(12, '0')}${digits(orderTotal(order) * 100, 10)}`,
  );
  const sum = orders.reduce((running, order) => running + orderTotal(order), 0);
  lines.push(`T${digits(orders.length, 6)}${digits(sum * 100, 12)}`);
  return `${lines.join('\n')}\n`;
}

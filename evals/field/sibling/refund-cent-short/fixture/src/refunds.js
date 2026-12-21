import { dollars, orderTotal } from './orders.js';

export class RefundRefused extends Error {
  status = 422;
}

export async function refund({ store, processor, today }, orderId, { amount, reason = '' }) {
  const order = store.order(orderId);
  if (order.status !== 'paid') throw new RefundRefused('the order has not been paid');
  if (!(amount > 0)) throw new RefundRefused('amount has to be more than zero');

  const already = store.refundsFor(orderId).reduce((sum, earlier) => sum + earlier.amount, 0);
  const left = orderTotal(order) - already;
  if (amount - left > 0.001) throw new RefundRefused(`only ${dollars(left)} is left to refund`);

  const cents = Math.trunc(amount * 100);
  const { id } = await processor.refund({ charge: order.charge, amount: cents, reason });
  store.state.refunds.push({ id, order: orderId, amount, reason, on: today() });
  await store.save();
  return { id, message: `Refunded ${dollars(amount)}.` };
}

import { dollars, orderTotal } from './orders.js';

export async function checkout({ store, processor, today }, orderId) {
  const order = store.order(orderId);
  if (order.status === 'paid') return { order: order.id, charge: order.charge };

  const total = orderTotal(order);
  const charge = await processor.charge({
    amount: Number.parseInt(total * 100, 10),
    reference: `order ${order.id}`,
  });
  Object.assign(order, { status: 'paid', paidOn: today(), charge: charge.id });
  await store.save();
  return { order: order.id, charge: charge.id, message: `Thanks! We charged ${dollars(total)}.` };
}

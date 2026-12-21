import { orderTotal } from './orders.js';

const PERCENT = 1.5;

/** Store credit a customer has earned, in cents. A percent of a dollar is a cent. */
export function earnedCredit({ store }, customer) {
  return store
    .paidOrders({ customer })
    .map((order) => Math.floor(orderTotal(order) * PERCENT))
    .reduce((sum, cents) => sum + cents, 0);
}

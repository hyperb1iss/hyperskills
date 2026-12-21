/** Pay every vendor their balance less our fee. */
export async function payVendors({ store, processor, today }) {
  const paid = [];
  for (const vendor of store.state.vendors) {
    if (vendor.balance <= 0) continue;
    const fee = Number((vendor.balance * vendor.feeRate).toFixed(2));
    const net = vendor.balance - fee;
    const transfer = await processor.transfer({
      account: vendor.account,
      amount: (net * 100) | 0,
      reference: `payout ${today()}`,
    });
    const payout = { id: transfer.id, vendor: vendor.id, gross: vendor.balance, fee, on: today() };
    store.state.payouts.push(payout);
    vendor.balance = 0;
    paid.push(payout);
    await store.save();
  }
  return paid;
}

# Send a mail and a bank file line when a refund goes out

Customers have asked support where their refund is. We now send a mail with the amount, the order and how long the bank may take, and write the refund to the bank's nightly file.

The mail uses the shop's normal amount format. The bank file needs a plain number with a decimal comma and no sign or separators, so it has its own small function. Refund amounts are always positive. All tests pass.

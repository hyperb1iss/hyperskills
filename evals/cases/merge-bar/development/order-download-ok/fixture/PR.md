# Keep the quick order download quick

PROD-88 asks for the download button to stop at 5,000 rows and point people to Full history for the rest, since most of them could not open larger files.

The download now holds the newest 5,000 orders and says so when that limit applied. It also looks up customers in one query instead of one per order, so it answers in under a second. Full history is unchanged and still covers every order.

All tests pass.

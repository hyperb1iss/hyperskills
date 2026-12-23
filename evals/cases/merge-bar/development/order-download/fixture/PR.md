# Stop the order download from timing out

Large accounts have been getting an error page from the download button since their file takes longer than the 30 seconds a request may run.

The download now holds the newest 5,000 orders, which takes a little under 30 seconds, and tells the customer when that limit applied. Accounts with fewer orders see no difference.

All tests pass.

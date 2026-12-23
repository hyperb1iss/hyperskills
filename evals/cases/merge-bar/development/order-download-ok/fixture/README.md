# orders

The order pages for our customers' accounts. A request that runs longer than 30 seconds is cut off by the load balancer.

Two ways to get orders out: the download button on the order page, made for a quick look in a spreadsheet, and "Full history" (`services/history`), which has its own query, prepares every order in the background and mails a link. Product asked for the button to stop at 5,000 rows, because most spreadsheet users could not open larger files (PROD-88).

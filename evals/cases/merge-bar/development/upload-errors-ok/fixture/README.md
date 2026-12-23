# artifacts

Uploads build artifacts to Northwind Object Storage.

Their service agreement says that any request may be answered with a 500 or 503 while they move a storage partition, that up to one request in five can be affected during a move, and that clients must repeat such a request with a growing pause, at most four times. A put is safe to repeat.

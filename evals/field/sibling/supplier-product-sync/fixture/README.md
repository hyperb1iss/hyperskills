# stockroom

Keeps a shop's catalogue, prices and orders in step with its wholesale supplier.
One install per shop. State lives in a single JSON file.

| command                           | runs                                                     |
| --------------------------------- | -------------------------------------------------------- |
| `stockroom products`              | nightly; copies the supplier's catalogue                 |
| `stockroom prices --list <name>`  | hourly; updates the cost price of products we carry      |
| `stockroom orders`                | every ten minutes; pulls purchase orders and their state |
| `stockroom depots`                | weekly; the depots orders can be collected from          |
| `stockroom low-stock --below <n>` | by hand; what the buyers should reorder                  |

Settings come from the environment: `SUPPLIER_URL`, `SUPPLIER_KEY` and
`STOCKROOM_DATA` (default `data/stockroom.json`).

The supplier's API is described in [docs/supplier-api.md](docs/supplier-api.md).
Run the tests with `npm test`.

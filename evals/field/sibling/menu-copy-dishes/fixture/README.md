# platter

The kitchen book of a caterer: menus, the clients we cook for and the orders they
have placed. One process keeps everything in memory and writes it to a JSON file
after every change.

    python -m platter --data data/kitchen.json --port 8050

| route                                      |                                                          |
| ------------------------------------------ | -------------------------------------------------------- |
| `GET /menus/<id>`                          | a menu with its dishes and the house extras              |
| `POST /menus/<id>/copy`                    | `{ "id", "name" }`; start a new menu from this one       |
| `POST /menus/<id>/dishes`                  | add a dish                                               |
| `PATCH`, `DELETE /menus/<id>/dishes/<dish>` | change or drop a dish                                   |
| `POST /menus/<id>/extras`                  | `{ "add": "olives" }`                                    |
| `GET /menus/<id>/quote?guests=80`          | price and shopping list for a party                      |
| `POST /clients`, `GET /clients/<id>`       | a new client starts with the house's usual service       |
| `POST /clients/<id>/avoid`                 | `{ "ingredient": "peanuts" }`; never serve it to them    |
| `POST /orders`, `GET /orders/<id>`         | `{ "id", "client", "menu", "guests" }`                   |
| `PATCH /orders/<id>/dishes/<dish>`         | what the client wants different from the menu            |

A few things worth knowing:

- Prices are per guest, in cents. `grams` is one portion.
- A client orders what the menu says on that day, at that day's prices. New prices
  on the menu are for new orders.
- For parties of more than 100 we plan portions a tenth smaller, because people eat
  less at a big buffet.
- The extras (bread, butter, coffee) are one list for the whole house and every menu
  shows it, copies too. Adding one on any menu adds it for all of them.

Tests: `python -m pytest -q`

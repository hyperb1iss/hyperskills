# stock

Applies the nightly file of stock moves between shelves. The file holds about 6,000 moves and has to be finished before the shops open, which leaves 40 minutes. One move takes about 200 ms, nearly all of it waiting for the database.

The database belongs to the warehouse vendor. Their contract allows this account 2 connections at a time and says a client must expect a deadlock error on any write, because their own jobs lock the same shelves in an order we do not control, and must repeat that write (`docs/vendor-contract.md`).

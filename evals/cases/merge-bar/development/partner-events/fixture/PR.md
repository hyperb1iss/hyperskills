# Send partner events after the order is saved

We tell the courier and the loyalty program about an order while the customer waits. On Friday the courier's server was slow and checkout took ten seconds for everyone. When a partner is down, the customer gets an error and the partner never hears about the order.

Events now go into an `outgoing` table in the same transaction as the order, and the worker sends them. An event that fails is tried again for up to a day, with the same waits as our other background work, so it should look familiar to anyone who knows `jobs.py`. Each event also carries an id now, so a partner can recognize a repeat.

New tests cover the order, a second try with the same id, and giving up after a day. All tests pass.

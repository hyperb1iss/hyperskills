# Send partner events after the order is saved

We tell the courier and the loyalty program about an order while the customer waits. On Friday the courier's server was slow and checkout took ten seconds for everyone. When a partner is down, the customer gets an error and the partner never hears about the order.

Events now go into an `outgoing` table in the same transaction as the order, and the minute call sends them. An event that fails is tried again for up to a day. I looked at the host's job queue first, since receipts use it, but it drops a job after 10 minutes and we have promised partners 24 hours (`docs/host.md`, `docs/partners.md`). Each event also carries an id now, so a partner can recognize a repeat.

New tests cover the order, a second try with the same id, and giving up after a day. All tests pass.

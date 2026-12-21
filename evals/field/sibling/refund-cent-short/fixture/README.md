# tillpoint

Payments for a small marketplace: takes the money for an order, gives it back,
pays the vendors and tells the bank what to expect.

    TILL_DATA=data/till.json PROCESSOR_URL=... PROCESSOR_KEY=... PORT=8090 npm start

| route                        | called by                                                      |
| ---------------------------- | -------------------------------------------------------------- |
| `POST /orders/<id>/checkout` | the shop, when the customer confirms                           |
| `POST /orders/<id>/refunds`  | support desk, `{ "amount": 12.5, "reason": "..." }`            |
| `POST /payouts`              | cron on Fridays; pays every vendor what we owe them            |
| `GET /settlements/<day>`     | cron, nightly; the file that goes to the bank by SFTP          |
| `GET /customers/<id>/credit` | the shop; store credit the customer has earned                 |

Amounts in our own data are dollars with at most two decimals. The processor
wants whole cents.

## Settlement file

One line per order paid that day, then a trailer. The bank matches it against
what the processor deposits.

    D<order, 12 wide, zero padded><amount in cents, 10 wide, zero padded>
    T<number of D lines, 6 wide><sum in cents, 12 wide>

## Store credit

From the customer terms: "You earn 1.5% of every paid order as store credit.
Credit is counted per order in whole cents; fractions of a cent are dropped."

`npm test` runs the tests.

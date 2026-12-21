# lodgebook

Keeps the dates for a small lettings agency: when rent is due, when a tenancy can
end, when a boiler has to be looked at.

    LODGE_DATA=data/lodge.json PORT=8070 npm start

| route                                          | called by                                             |
| ---------------------------------------------- | ----------------------------------------------------- |
| `GET /tenancies/<id>/rent?count=12`            | the tenants' app; the days rent is due, from the start |
| `POST /tenancies/<id>/notice`                  | the office, `{ "given": "2025-05-10" }`; ends the tenancy |
| `GET /tenancies/<id>/deposit`                  | the office; the day the deposit has to be back        |
| `GET /inspections/<year>-<month>`              | the gas engineer; visits due in that month            |
| `GET /tenancies/<id>/claim?unpaid=2025-05-01`  | the office; the first day we can claim lost rent      |

Days are written `YYYY-MM-DD`.

## What the agreements say

- Rent is due every month on the day the tenancy began.
- A tenant or landlord gives two months' notice. The tenancy ends when it is up.
- The deposit goes back within a month of the end of the tenancy.
- A boiler is inspected every six months, counted from the last visit.
- A period of months ends on the same day of the month it started on. If the last
  month has no such day, it ends on the last day of that month.
- Lost rent can be claimed from the insurer once it has been unpaid for two months.
  The policy counts a month as 30 days, whatever the calendar says.

`npm test` runs the tests.

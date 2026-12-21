# Supplier API, the parts we use

Base URL and key are per shop. Send the key as `Authorization: Bearer <key>`.
Anything in the 5xx range can be retried.

## Catalogue, prices, orders, stock

    GET /v1/products?limit=&cursor=
    GET /v1/prices?list=&limit=&cursor=
    GET /v1/orders?updated_since=&limit=&cursor=
    GET /v1/stock?limit=&cursor=

    { "data": [ ... ], "next_cursor": "c_9f31" }

`limit` is at most 100. Leave `cursor` out on the first request, then send the
`next_cursor` of the previous response. `next_cursor` is `null` on the last page.

Entries the key has no access to (another shop's private label, embargoed lines)
are taken out after a page has been cut. A page can therefore hold fewer entries
than `limit`, or none.

## Depots

    GET /v1/depots?offset=&limit=

    { "data": [ ... ] }

`limit` is at most 20. Every key sees every depot. The first page with fewer
entries than `limit` is the last.

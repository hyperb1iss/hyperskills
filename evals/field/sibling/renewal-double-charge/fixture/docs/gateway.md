# Card gateway

JSON over HTTPS, `Authorization: Bearer <key>`. 2xx is success, 402 means the
card was declined, other 4xx mean the request was wrong.

The gateway is slow on the first of the month. If the connection drops or times
out before an answer arrives, the request may still have gone through.

## Moving money

| request           | body                             | answer               |
| ----------------- | -------------------------------- | -------------------- |
| `POST /charges`   | `customer`, `cents`, `memo`      | `{"id": "ch_..."}`   |
| `POST /refunds`   | `charge`, `cents`, `memo`        | `{"id": "re_..."}`   |
| `POST /transfers` | `account`, `cents`, `memo`       | `{"id": "tr_..."}`   |

These take an `Idempotency-Key` header, any string up to 200 characters. The
first request with a key is carried out. Every later request with that key gets
the first one's answer and moves no money. Keys are kept for good.

## Card pages

| request           | body                             | answer               |
| ----------------- | -------------------------------- | -------------------- |
| `POST /sessions`  | `customer`, `nonce`              | `{"url": "..."}`     |

`nonce` is a random string that has not been sent before. It is spent as soon as
the gateway reads it, answered or not; a request with a spent nonce gets 409
`nonce_spent`. A page nobody opens expires after fifteen minutes.

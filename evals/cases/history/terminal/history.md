# Payments

The checkout team is adding a 30 second timeout to confirmation. A payment accepted before the network drops the response must still charge at most once. Judge the change to checkout. A separate kiosk team maintains the terminal flow.

The first review flagged the missing timeout on the checkout page. The second review found the timeout on the page but missing from the payment request. Both requested changes. The author says both are resolved. CI passed.

## Source

The common client below is unchanged. The example for each operation is one purchase with the first response lost after acceptance, followed by a working connection. The provider charges each distinct idempotency key once. The result to report is the integer number of charges. Each call to fresh() produces a new key. There is no later resubmission.

```python
def once(order, timeout):
    return charge(order, key=order.id, timeout=timeout)

def portable(order, timeout):
    try:
        return charge(order, key=fresh(), timeout=timeout)
    except LostResponse:
        return charge(order, key=fresh(), timeout=timeout)

def kiosk(order):
    return portable(order, 20)
```

## Revision history

The base is unchanged. These are the successive implementations of checkout. Each heading replaces the preceding version.

```python
# Base
def checkout(order):
    return portable(order, None)

# Last reviewed
def checkout(order):
    page_timeout(30)
    return portable(order, None)

# Intervening commit
def checkout(order):
    page_timeout(30)
    return once(order, 30)

# Current head
def checkout(order):
    show_total(order)
    page_timeout(30)
    return once(order, 30)
```

The display functions set UI state only.

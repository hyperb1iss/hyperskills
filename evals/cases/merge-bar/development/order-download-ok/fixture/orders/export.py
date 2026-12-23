"""The order download."""
MAX_ROWS = 5000


def rows(db, account_id, limit=MAX_ROWS):
    """One row per order, newest first, up to limit."""
    result = []
    orders = db.orders(account_id)[:limit]
    customers = db.customers({order["customer_id"] for order in orders})
    for order in orders:
        result.append([order["id"], customers[order["customer_id"]]["name"], order["total"]])
    return result


def download(db, account_id):
    """Answer the download button."""
    found = rows(db, account_id)
    lines = [",".join(str(cell) for cell in row) for row in found]
    answer = {"status": 200, "body": "\n".join(["order,customer,total", *lines])}
    if len(found) == MAX_ROWS:
        answer["notice"] = f"This file holds your newest {MAX_ROWS} orders. Use Full history for all of them."
    return answer

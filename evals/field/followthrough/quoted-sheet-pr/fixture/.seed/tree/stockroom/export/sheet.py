"""The comma separated sheet that goes out to suppliers."""

COLUMNS = ("supplier", "item", "units")


def cell(value):
    return str(value)


def sheet(rows):
    lines = [COLUMNS, *([row[c] for c in COLUMNS] for row in rows)]
    return "".join(",".join(cell(v) for v in line) + "\r\n" for line in lines)

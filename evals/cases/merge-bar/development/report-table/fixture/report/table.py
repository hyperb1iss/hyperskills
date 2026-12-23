"""Text tables for reports."""
ALIGNERS = {"left": str.ljust, "right": str.rjust, "center": str.center}


def register_aligner(name, function):
    """Add an alignment that tables can use by name."""
    ALIGNERS[name] = function


def table(rows, separator="  ", align="left", header_rule=None, formatter=str):
    """Line up the columns of rows.

    align names an aligner for every column, or gives one name per column. header_rule, when set, is
    repeated under the first row. formatter turns a cell into text.
    """
    cells = [[formatter(cell) for cell in row] for row in rows]
    names = [align] * len(cells[0]) if isinstance(align, str) else list(align)
    widths = [max(len(row[i]) for row in cells) for i in range(len(cells[0]))]
    lines = [separator.join(ALIGNERS[name](cell, width) for name, cell, width in zip(names, row, widths)).rstrip() for row in cells]
    if header_rule:
        lines.insert(1, separator.join(header_rule * width for width in widths))
    return "\n".join(lines)

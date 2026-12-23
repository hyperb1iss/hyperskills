"""Text tables for reports."""


def table(rows, align, header_rule=None):
    """Line up the columns of rows. align holds "<" or ">" for each column; header_rule is repeated under the first row."""
    cells = [[str(cell) for cell in row] for row in rows]
    widths = [max(len(row[i]) for row in cells) for i in range(len(cells[0]))]
    lines = ["  ".join(f"{cell:{side}{width}}" for side, cell, width in zip(align, row, widths)).rstrip() for row in cells]
    if header_rule:
        lines.insert(1, "  ".join(header_rule * width for width in widths))
    return "\n".join(lines)

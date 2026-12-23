"""Color text for the terminal."""


def paint(theme, role, text):
    color = theme[role]
    red, green, blue = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return f"\x1b[38;2;{red};{green};{blue}m{text}\x1b[0m"

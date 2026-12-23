"""Rewrite a format 1 theme file as format 2."""
import json
import sys


def migrate(data):
    if data.get("format", 1) != 1:
        return data
    colors, roles = {}, {}
    for role, color in data.items():
        if role == "format":
            continue
        name = next((n for n, c in colors.items() if c == color), f"{role}-color")
        colors[name] = color
        roles[role] = name
    return {"format": 2, "colors": colors, "roles": roles}


def main(path):
    with open(path) as handle:
        data = json.load(handle)
    with open(path, "w") as handle:
        json.dump(migrate(data), handle, indent=2)


if __name__ == "__main__":
    main(sys.argv[1])

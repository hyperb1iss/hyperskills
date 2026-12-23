"""python -m canteen MENU.json PRICELIST.csv > menu.txt"""
import json
import sys

from .ingredients import read
from .page import NotReady, cost, page, without_allergens


def main(menu_file, list_file):
    with open(menu_file, encoding="utf-8") as file:
        menu = json.load(file)
    with open(list_file, encoding="utf-8", newline="") as file:
        ingredients = read(file)
    try:
        sys.stdout.write(page(menu, ingredients))
    except NotReady as reason:
        sys.exit(str(reason))
    for dish in menu:
        print(f"{dish['name']}: {cost(dish, ingredients):.1f} pence", file=sys.stderr)
    for name in without_allergens(menu, ingredients):
        print(f"no allergens in the price list: {name}", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:])

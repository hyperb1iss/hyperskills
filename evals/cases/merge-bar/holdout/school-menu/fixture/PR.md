# Take ingredients and prices from the wholesaler's list

The office has been typing the list of ingredients by hand, and it is always some weeks behind. The wholesaler sends a price list every Friday that has the same names, the price of a kilo, and the allergens. `python -m canteen` now reads that list, and the office no longer keeps its own.

With the prices there, the command also prints what a portion of each dish costs. The kitchens have wanted this for the budget.

The allergens are empty for 37 of the 412 ingredients until the wholesaler has their product sheets, and the menus for January use five of these. The page now shows the allergens that the list has for a dish, and the command prints the ingredients whose field is empty, so that the office can ask for the sheets. An ingredient that is not in the list at all still stops the menu.

New tests cover the cost of a portion and a dish with an empty field. All tests pass.

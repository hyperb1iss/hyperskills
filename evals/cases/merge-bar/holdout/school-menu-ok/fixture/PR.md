# Take ingredients and prices from the wholesaler's list

The office has been typing the list of ingredients by hand, and it is always some weeks behind. The wholesaler sends a price list every Friday that has the same names, the price of a kilo, and the allergens. `python -m canteen` now reads that list, and the office no longer keeps its own.

With the prices there, the command also prints what a portion of each dish costs. The kitchens have wanted this for the budget.

The allergens are empty for 37 of the 412 ingredients until the wholesaler has their product sheets. `read` leaves these out. A dish that uses one is refused like a dish with an ingredient that is not in the list, so I took out the page's own check for an empty field. The message names the ingredient and gives both reasons.

New tests cover the cost of a portion, and the test for an empty field now runs on the price list. All tests pass.

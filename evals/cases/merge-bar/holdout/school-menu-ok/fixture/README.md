# canteen

Writes the menu page for four school kitchens: `python -m canteen MENU.json PRICELIST.csv > menu.txt`. It also prints what a portion of each dish costs.

A menu has the dishes of a week, with the grams of each ingredient in a portion. The page shows the allergens of each dish. Families of children with an allergy choose their meals from it, and the kitchens serve what they chose.

The price list comes from the wholesaler every Friday, with one line for each ingredient. `none` means that the label has no allergens. An empty field means that the wholesaler does not have the product sheet yet, and no menu can use the ingredient until it does.

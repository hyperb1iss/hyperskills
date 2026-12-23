# canteen

Writes the menu page for four school kitchens: `python -m canteen MENU.json PRICELIST.csv > menu.txt`. It also prints what a portion of each dish costs.

A menu has the dishes of a week, with the grams of each ingredient in a portion. The page shows the allergens of each dish. Families of children with an allergy choose their meals from it, and the kitchens serve what they chose.

The price list comes from the wholesaler every Friday, with one line for each ingredient. `none` means that the label has no allergens. An empty field means that the wholesaler does not have the product sheet yet. The page shows the allergens that are in the list, and the command prints the ingredients whose field is empty.

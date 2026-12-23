# labels

Prints the labels for a bakery with three shops. `python -m labels plan.json` runs at five every morning, before the vans leave. It prints on the label printer. Whatever it says is on the screen in the packing room and is mailed to the quality manager.

The plan has every product in `data/recipes.json` with the number for the day, which is 0 for a product that is not baked. The run ends with the number of labels it printed, for the packers. The label goes on the box, and staff in the shops read it out when a customer asks about allergens (`docs/allergens.md`).

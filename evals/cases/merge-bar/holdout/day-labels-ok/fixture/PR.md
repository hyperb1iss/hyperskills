# Print the day's labels when one ingredient is not in the table yet

On Thursday the morning run stopped because an ingredient of one new product was not in the allergen table. None of the products on the plan got a label, and the vans left 50 minutes late.

One ingredient no longer stops the run. `label` has refused a product with a missing ingredient since October, so the check at the start of the run is not needed any more. The run prints the labels for the rest of the plan and ends with a line for each product that got none. The quality manager gets these lines in the usual mail and can add the ingredient.

A product with 0 on the plan no longer goes to the printer, which printed one label for it. The run also ends with the number of labels, which the packers have asked for.

New tests cover a missing ingredient, a product with 0 on the plan and the count. All tests pass.

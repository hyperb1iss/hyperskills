# Allergens

`data/allergens.json` has every ingredient we use with its allergens. An ingredient without any has an empty list. The quality manager adds an ingredient once the supplier has sent the data sheet, which can take a day or two. The morning run names each product that gets no label because an ingredient is not in the file.

The label names the allergens of all the ingredients. `label` refuses a product with an ingredient that is not in the file. A box without a label stays at the bakery.

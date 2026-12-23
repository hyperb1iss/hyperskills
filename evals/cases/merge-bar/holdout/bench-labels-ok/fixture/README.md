# labels

Prints the pot labels of a plant nursery. The eight potting benches ask for them on their screens. The web server runs as one process and calls `print_label` in a thread of its own for each bench.

All eight benches share the printer by the door, and nothing else prints on it. Labels are printed one at a time, and each takes about 4 seconds. On spring mornings all eight benches print at once, and the last one gets its label after about half a minute.

A label has room for five lines of 24 characters.

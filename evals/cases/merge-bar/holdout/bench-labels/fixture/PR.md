# Keep the labels of two benches apart

In October six pots that we know of got a label with a plant from another bench (`docs/mixed-labels.md`). It only happens when two benches print at the same moment. I asked for 500 labels each at two benches at once, and nine of the thousand were wrong.

Labels are now printed one at a time. `print_label` holds a lock until the printer has finished the label, and other benches wait for it. With the lock, the same thousand labels all came out right. When all eight benches print at once, the last one gets its label after about half a minute. An error at the printer releases the lock, so the next bench goes on.

A long plant name now takes two lines. Until now the end of the name was cut off after 24 characters.

New tests cover eight benches at once, a printer that fails, and a long name. All tests pass.

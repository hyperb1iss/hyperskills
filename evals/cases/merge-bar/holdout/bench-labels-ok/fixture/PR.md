# Keep the labels of two benches apart

Since 2 November all benches share the printer by the door. When two of them print at the same moment, one label comes out with text from both (`docs/mixed-labels.md`). The manual says that the printer handles one connection at a time and has no queue. I asked for 20 labels each at two benches at once, and only two of the forty were right.

Labels are now printed one at a time. `print_label` holds a lock until the printer has finished the label, and other benches wait for it. With the lock, the same forty labels all came out right. When all eight benches print at once, the last one gets its label after about half a minute, which is the time the printer needs for eight labels. An error at the printer releases the lock, so the next bench goes on.

A long plant name now takes two lines. Until now the end of the name was cut off after 24 characters.

New tests cover eight benches at once, a printer that fails, and a long name. All tests pass.

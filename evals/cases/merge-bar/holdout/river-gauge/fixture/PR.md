# Read the river every 30 seconds when it is high

In the flood of 29 November the water rose by 30 cm between two readings, and the flood page showed it ten minutes late. The gauge now takes a reading every 30 seconds once the water is at 120 cm. Below that it stays at ten minutes.

That needs a pace in seconds, so `minutes` is now `seconds`. `height_mm` is now `height_cm`, because the flood page and the marks on the bridge are in cm. `gauge.ini` has the new names. A file with the old names still works: `read` converts them and logs a warning, and `python -m gauge.settings FILE` prints the file with the new names. The two settings for high water can be left out, and then the pace never changes.

New tests cover the pace on both sides of 120 cm, a file with the old names, and a file that has both. All tests pass.

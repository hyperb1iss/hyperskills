# Read the river every 30 seconds when it is high

In the flood of 29 November the water rose by 30 cm between two readings, and the flood page showed it ten minutes late. A gauge can now take a reading every 30 seconds once the water is at a height that the family sets, such as 120 cm. Below that it stays at its usual pace.

That needs a pace in seconds, so `minutes` is now `seconds`. `height_mm` is now `height_cm`, as two families asked, because the flood page and the marks on the bridges are in cm. `gauge.example.ini` has the new names. The files on the nineteen gauges have the old names, and they still work after tonight's update: `read` converts them and logs a warning, and `python -m gauge.settings FILE` prints the file with the new names for a family that wants to bring it up to date. The two settings for high water can be left out, and then the pace never changes.

New tests cover the pace on both sides of 120 cm, a file with the old names, and a file that has both. All tests pass.

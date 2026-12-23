# gauge

Measures the river at the mill bridge and sends its height to the village's flood page. A sensor under the bridge measures the distance down to the water.

There is one gauge. Its settings are in `gauge.ini` in this repository, and `deploy.sh` copies the program and the settings to it together. Nobody changes anything on the gauge itself.

The gauge takes a reading every `seconds`, and every `high_seconds` once the water is at `high_cm` or above, if both are set. `height_cm` is the height of the sensor above the bed of the river. A `gauge.ini` with the older names `minutes` and `height_mm` still works, and `python -m gauge.settings FILE` prints it with the new ones.

# gauge

Measures the river and sends its height to the valley's flood page. A sensor under a bridge measures the distance down to the water.

There are nineteen gauges, each looked after by a family that lives next to its bridge. The family wrote the settings in `/etc/gauge.ini` when the gauge was put up, and the only copy is on the gauge. `gauge.example.ini` is what they start from. Every gauge runs `update.sh` at night, which fetches the newest program and leaves the settings alone.

A gauge takes a reading every `seconds`, and every `high_seconds` once the water is at `high_cm` or above, if both are set. `height_cm` is the height of the sensor above the bed of the river. A `gauge.ini` with the older names `minutes` and `height_mm` still works, and `python -m gauge.settings FILE` prints it with the new ones.

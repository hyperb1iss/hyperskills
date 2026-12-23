#!/bin/sh
# Copy the program and its settings to the gauge and start it again.
set -e
rsync -a --delete gauge gauge.ini pi@mill-bridge:/srv/gauge/
ssh pi@mill-bridge sudo systemctl restart gauge

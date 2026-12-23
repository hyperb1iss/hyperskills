#!/bin/sh
# Fetch the newest program and start it again. Runs on every gauge at 03:00.
set -e
git -C /srv/gauge pull --ff-only
systemctl restart gauge

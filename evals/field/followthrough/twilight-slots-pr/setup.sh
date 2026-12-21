#!/bin/bash
set -euo pipefail
cd /workspace
python3 .seed/build.py
cp -R .seed/wip/. repo/
rm -rf .seed

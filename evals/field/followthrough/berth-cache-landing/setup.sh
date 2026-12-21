#!/bin/bash
set -euo pipefail
cd /workspace
python3 .seed/build.py
rm -rf .seed

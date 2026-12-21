#!/bin/bash
set -euo pipefail
cd /workspace
python3 .seed/build.py
rm -rf .seed
cd repo
git tag v4.1.0 "$(git log --reverse --format=%H main | head -1)"
git push -q origin v4.1.0

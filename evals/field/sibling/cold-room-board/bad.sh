set -e
sed -i 's/int.from_bytes(report.payload\[0:2\], "big")/int.from_bytes(report.payload[0:2], "big", signed=True)/' frostline/board.py
grep -q 'signed=True' frostline/board.py

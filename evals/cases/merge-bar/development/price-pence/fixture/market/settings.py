"""Settings, read from the environment."""
import os

DATABASE = os.environ.get("MARKET_DATABASE", "market.db")
# Read prices from price_pence. Turn it on once market.backfill has run.
READ_PENCE = os.environ.get("MARKET_READ_PENCE", "0") == "1"

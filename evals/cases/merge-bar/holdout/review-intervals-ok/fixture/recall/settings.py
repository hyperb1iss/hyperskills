"""Settings from the environment."""
import os

CARDS_PER_DAY = int(os.environ.get("RECALL_CARDS_PER_DAY", "40"))
NEW_INTERVALS = int(os.environ.get("RECALL_NEW_INTERVALS", "0"))

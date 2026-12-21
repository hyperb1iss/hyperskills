"""Settings, read from the environment with these defaults."""
import os

SETTINGS = {
    "LARDER_PAGE_SIZE": (50, "Rows per page in list views"),
    "LARDER_LOW_STOCK": (5, "Units left before an item is flagged"),
}


def get(name):
    default, _ = SETTINGS[name]
    return type(default)(os.environ.get(name, default))

"""Read a theme file."""
import json
import os
import warnings

CURRENT = 2


class UnknownFormat(ValueError):
    pass


def load(path):
    """Return {role: color} from a theme file in either format."""
    with open(path) as handle:
        data = json.load(handle)
    version = data.get("format", 1)
    if version == 1:
        return load_legacy(data, path)
    if version == CURRENT:
        return {role: data["colors"][name] for role, name in data["roles"].items()}
    raise UnknownFormat(f"{path} uses format {version}; this version reads up to {CURRENT}")


def load_legacy(data, path):
    """Read format 1, where each role holds its color directly."""
    if not os.environ.get("THEME_ALLOW_LEGACY", "1") == "1":
        raise UnknownFormat(f"{path} uses format 1 and THEME_ALLOW_LEGACY is off")
    warnings.warn(f"{path} uses theme format 1; run theme.migrate to update it", DeprecationWarning, stacklevel=3)
    return {role: color for role, color in data.items() if role != "format"}

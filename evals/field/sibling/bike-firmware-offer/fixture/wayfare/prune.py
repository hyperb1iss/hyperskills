"""Housekeeping for the image directory."""


def prune(images, keep):
    """Delete all but the latest `keep` images and return the names that went."""
    files = sorted(images.glob("display-*.bin"), reverse=True)
    gone = files[keep:]
    for path in gone:
        path.unlink()
    return sorted(path.name for path in gone)

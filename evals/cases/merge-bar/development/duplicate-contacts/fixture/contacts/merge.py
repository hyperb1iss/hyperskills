"""Merge contacts whose addresses differ only by case."""
import logging

log = logging.getLogger(__name__)


def merge_duplicates(contacts):
    """Keep the oldest row for each address, move the notes onto it, and return how many rows went."""
    kept, removed = {}, 0
    for contact_id in sorted(contacts.rows):
        row = contacts.rows[contact_id]
        first = kept.setdefault(row["email"].lower(), row)
        if first is row:
            continue
        first["notes"].extend(row["notes"])
        first["name"] = first["name"] or row["name"]
        contacts.remove(contact_id)
        removed += 1
    log.info("merged %s duplicate contacts", removed)
    return removed

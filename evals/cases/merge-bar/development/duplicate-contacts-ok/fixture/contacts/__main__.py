"""One-time cleanup: python -m contacts STATE_FILE merges the duplicates saved before addresses were lowercased."""
import os
import pickle
import shutil
import sys

from .merge import merge_duplicates

if __name__ == "__main__":
    state = sys.argv[1]
    with open(state, "rb") as handle:
        contacts = pickle.load(handle)
    print(merge_duplicates(contacts))
    for row in contacts.rows.values():
        row["email"] = row["email"].lower()
    shutil.copy2(state, state + ".before-merge")
    with open(state + ".new", "wb") as handle:
        pickle.dump(contacts, handle)
    os.replace(state + ".new", state)

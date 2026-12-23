"""Put stored keywords together that differ only in capitals or spaces: python -m archive.tidy"""
from .db import connect
from .keywords import clean


def tidy(db):
    """Clean every stored keyword. Returns how many were changed."""
    stored = db.execute("select photo, word from keywords").fetchall()
    changed = [(photo, word) for photo, word in stored if clean(word) != word]
    with db:
        for photo, word in changed:
            db.execute("insert or ignore into keywords (photo, word) values (?, ?)", (photo, clean(word)))
            db.execute("delete from keywords where photo = ? and word = ?", (photo, word))
    return len(changed)


if __name__ == "__main__":
    print(f"{tidy(connect())} keywords changed")

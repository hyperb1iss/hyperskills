"""Keywords of photos."""


def clean(word):
    """A keyword in small letters, with single spaces."""
    return " ".join(word.split()).lower()


def add(db, photo, word):
    """Give a photo a keyword. Nothing happens when it has the keyword already or the field was left empty."""
    word = clean(word)
    if word:
        with db:
            db.execute("insert or ignore into keywords (photo, word) values (?, ?)", (photo, word))


def counts(db):
    """Every keyword with its number of photos, most photos first, for the keywords page."""
    return db.execute("select word, count(*) from keywords group by word order by count(*) desc, word").fetchall()


def photos(db, word):
    """The photos that have a keyword."""
    return [photo for (photo,) in db.execute("select photo from keywords where word = ? order by photo", (word,))]

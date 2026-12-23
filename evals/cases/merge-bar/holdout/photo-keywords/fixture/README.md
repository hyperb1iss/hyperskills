# archive

The photo archive of a local history society: 18,000 photos and the keywords that volunteers give them.

Volunteers type keywords on the page of a photo, about 150 a day. `python -m archive.load FILE` reads them from the spreadsheet that comes with a donated collection. Both store a keyword with `keywords.add`. The society writes its keywords in small letters, place names included.

The keywords page lists every keyword with its number of photos. A click on a keyword shows its photos. Visitors of the reading room look for photos there from 10:00 to 17:00.

`python -m archive.nightly` runs at 02:00. It puts keywords together that differ only in capitals or spaces, and lists the photos that have no keyword yet.

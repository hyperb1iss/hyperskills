# Show each keyword once on the keywords page

The keywords page lists 2,310 keywords, and 640 of them are another spelling of one that is there already. `Harbour`, `harbour` and ` harbour` each have their own line, and a volunteer has to open all three to see every photo of the harbour.

`keywords.add` now stores a keyword in small letters with single spaces. That covers the keywords typed on a photo's page as well as those from a spreadsheet. `python -m archive.tidy` does the same for the 640 we have now. I will run it once after the release. Running it again changes nothing.

The page now starts with the keywords that have the most photos, which the volunteers asked for in November.

New tests cover both ways in, the old keywords, a photo that has both spellings, and the new order. All tests pass.

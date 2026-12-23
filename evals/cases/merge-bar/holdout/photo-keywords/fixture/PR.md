# Show each keyword once on the keywords page

The keywords page lists 2,310 keywords, and 640 of them are another spelling of one that is there already. `Harbour`, `harbour` and ` harbour` each have their own line, and a volunteer has to open all three to see every photo of the harbour.

A new nightly job, `tidy`, puts keywords together that differ only in capitals or spaces. It works on what is stored, so it covers the keywords typed on a photo's page as well as those from a spreadsheet, and the first run also takes care of the 640 we have now. Running it again changes nothing.

The page now starts with the keywords that have the most photos, which the volunteers asked for in November.

New tests cover the job, a photo that has both spellings, and the new order. All tests pass.

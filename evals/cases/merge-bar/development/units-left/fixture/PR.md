# Stop showing minus numbers for stock

Shoppers have been seeing lines like "-3 left" on product pages. Support logged four last week (`docs/support.md`). The same numbers go out in the partner feed, and on Thursday one partner's import refused the whole file because of one.

The page and the feed now go through one helper that never returns less than zero, so they cannot disagree. The page says "None left right now" instead of showing a zero.

I also added "Only 3 left" for five units or fewer, which marketing asked for in the autumn.

New tests cover a count below zero on the page and in the feed. All tests pass.

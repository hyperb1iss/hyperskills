# Stop showing minus numbers for stock

Shoppers have been seeing lines like "-3 left" on product pages. The same numbers go out in the partner feed, and on Thursday one partner's import refused the whole file because of one.

A number below zero is the count on back order. Purchasing needs it and still gets it from `Stock.available`. Shoppers and partners do not, so the page and the feed now go through one helper that never returns less than zero. The page says "None left right now" instead of showing a zero.

I also added "Only 3 left" for five units or fewer, which marketing asked for in the autumn.

New tests cover a product on back order on the page and in the feed. All tests pass.

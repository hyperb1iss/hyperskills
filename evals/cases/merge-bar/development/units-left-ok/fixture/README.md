# shop

Stock numbers for the web shop.

The units available of a product are the units on the shelf minus the units held for orders that have not shipped. We keep taking orders when the shelf is empty, so this number can go below zero: -3 means that three units are on back order. Purchasing works from that number (`shop/purchasing.py`) and orders them from the supplier every afternoon.

The product page and the partner feed both show the units left. Partners load the feed every hour. Their format takes a whole number of units, zero or more.

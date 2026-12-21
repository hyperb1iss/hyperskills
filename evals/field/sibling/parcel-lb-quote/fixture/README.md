# crateway

The shipping desk for a handful of web shops. Shops drop their parcels in one
CSV file; everything else is a command on top of it.

    python -m crateway quote NG-2291          # what we charge the shop
    python -m crateway label NG-2291          # sticker for the box
    python -m crateway slip NG-2291           # goes in the box, for the shop's customer
    python -m crateway customs NG-2291 NG-2292   # declaration for parcels leaving the EU
    python -m crateway load                   # which parcel goes in which van
    python -m crateway book NG-2291           # request body for the long-haul carrier

`--parcels` (default `data/parcels.csv`) and `--vans` (default `data/vans.json`)
point at other files.

## Parcels file

| column                                | meaning                                         |
| ------------------------------------- | ----------------------------------------------- |
| `id`, `shop`, `contents`              |                                                 |
| `weight`, `unit`                      | as the shop weighed it, `kg` or `lb`            |
| `length_cm`, `width_cm`, `height_cm`  | outside of the box                              |
| `country`, `postcode`, `recipient`    | where it goes                                   |
| `value_eur`                           | for customs                                     |

Run the tests with `python -m pytest -q`.

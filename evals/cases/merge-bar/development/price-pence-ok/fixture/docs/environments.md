# Environments

| Name       | Data                                              | Used by                             |
| ---------- | ------------------------------------------------- | ----------------------------------- |
| local      | Sample items from `market/seed.py`                | Whoever is working on the code      |
| preview    | Sample items, in a new database after every merge | The three of us, to look at changes |
| production | 2.1 million items                                 | About 60,000 shoppers a day         |

Production runs four app processes on one machine, all on the same database file. A deploy replaces them one at a time and takes about ten minutes. During that time the old and the new version both serve shoppers. A long write makes every other write wait, and one that waits more than five seconds fails.

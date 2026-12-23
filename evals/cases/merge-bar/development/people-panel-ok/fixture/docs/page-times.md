# Time to open a project page

Measured from the office network, in seconds.

| Members | Requests to the directory | 3 December | 8 December |
| ------- | ------------------------- | ---------- | ---------- |
| 8       | 1                         | 0.1        | 0.3        |
| 45      | 1                         | 0.1        | 1.0        |
| 160     | 1                         | 0.1        | 3.4        |
| 420     | 1                         | 0.2        | 8.6        |

The directory lost its main server on 4 December and has run on the standby since. The standby reads each person from disk, which takes about 20 ms a person. The replacement server goes in on 15 January (DIR-418, Priya Nair, directory team).

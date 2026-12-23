# Memory on the archive machine

The machine has 4 GB. The catalog needs 1.5 GB of it.

Measured in the night of 14 December:

| Recordings since the worker started | Memory of the worker |
| ----------------------------------- | -------------------- |
| 0                                   | 40 MB                |
| 50                                  | 640 MB               |
| 100                                 | 1.2 GB               |
| 150                                 | 1.8 GB               |
| 200                                 | 2.4 GB               |

After 210 recordings nothing was left, and the system stopped the catalog.

## Where it goes

`softflac` 2.3 keeps the buffer of every file it has read until the process ends. A script that only calls `read_samples` on the same recordings, without any of our code, grows by the same 12 MB each time. We reported it on 16 December. The fix is in their main branch and comes with 2.4, which is due on 19 January. Version 2.2 frees its buffers but cannot read 24-bit recordings, and the archive has had those since the summer.

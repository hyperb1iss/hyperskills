# Alerts

The host checks these every hour and calls the person on call when one is true.

| Alert        | True when                                                    | Why we have it                                                                    |
| ------------ | ------------------------------------------------------------ | --------------------------------------------------------------------------------- |
| `dump_age`   | The last run started more than 26 hours ago                  | The job did not run                                                               |
| `copy_age`   | The host's running copy is more than 15 minutes behind       | We restore from it (`docs/recovery.md`)                                           |
| `disk_space` | The disk has less than 20 GB free                            | The database stops when the disk is full                                          |

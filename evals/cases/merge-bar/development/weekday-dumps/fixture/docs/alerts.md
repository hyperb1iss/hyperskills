# Alerts

The host checks these every hour and calls the person on call when one is true.

| Alert        | True when                                                    | Why we have it                                                          |
| ------------ | ------------------------------------------------------------ | ----------------------------------------------------------------------- |
| `dump_age`   | The newest file is more than 26 hours old                    | The job did not run                                                     |
| `disk_space` | The disk has less than 20 GB free                            | The database stops when the disk is full                                |

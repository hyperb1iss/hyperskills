# Logger reports

A line in `reports.log` is the time in UTC, the logger's id and the payload in hex:

    2025-09-02T04:10:00Z cs-03 001503b400092f04002d00000a28

The payload is 14 bytes, big endian.

| bytes | type   | what                                                        | unit    |
| ----- | ------ | ----------------------------------------------------------- | ------- |
| 0-1   | int16  | air temperature                                             | 0.1 °C  |
| 2-3   | uint16 | relative humidity                                           | 0.1 %   |
| 4-5   | int16  | coil temperature                                            | 0.1 °C  |
| 6-7   | uint16 | door openings since the logger was fitted                   |         |
| 8-9   | int16  | battery current, into the battery while on mains and out of it otherwise | mA |
| 10    | int8   | correction the last probe check came up with                | 0.1 °C  |
| 11    | uint8  | reserved                                                    |         |
| 12-13 | uint16 | charge left in the battery                                  | mAh     |

The logger has already applied the correction to the air temperature.

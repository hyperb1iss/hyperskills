# Instrument protocol

One TCP connection per command: send a line, get a line back. The answer is `OK`,
`OK <value>` or `ERR <reason>`. An instrument carries out one command at a time and
does nothing it has not been told to.

| command          | answer                                                                     |
| ---------------- | -------------------------------------------------------------------------- |
| `LOAD <sample>`  | `ERR no sample` when the holder is empty                                   |
| `READ`           | `OK <absorbance>`                                                          |
| `FILTER <1-3>`   | moves a reference filter into the beam; `ERR filter stuck`                 |
| `VALVE OPEN`     | argon flows from the bottle through the chamber until `VALVE CLOSE`        |
| `VALVE CLOSE`    |                                                                            |
| `HOLD <seconds>` | answers when the time is up, or `ERR low flow` as soon as the flow drops   |
| `RINSE`          | `ERR blocked` when the pump can't get the solvent through                  |
| `DRY`            | `ERR blocked`                                                              |

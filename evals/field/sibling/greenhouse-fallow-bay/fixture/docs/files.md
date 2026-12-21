# The two files

## site.json

`defaults` holds the values for the whole house, `bays` the bays. A bay takes
the default for a setting it leaves out or has as `null`.

| setting     | meaning                                               | range     |
| ----------- | ----------------------------------------------------- | --------- |
| `start`     | when the valve opens, always given                    |           |
| `minutes`   | how long it stays open                                | 0 to 90   |
| `feed`      | millilitres of feed in a litre of water               | 0 to 6    |
| `heatBelow` | air temperature in °C under which the heating goes on | -5 to 20  |

`dryBelow` is the soil moisture in percent under which a bay counts as dry. It is
the same for the whole house.

## readings.json

`probes`, one per bay:

| reading    | meaning                                                       |
| ---------- | ------------------------------------------------------------- |
| `air`      | °C, `null` when the probe did not answer                      |
| `moisture` | percent of soil moisture, 0 to 100, `null` when the probe did not answer |

`meters`, one per bay:

| reading          | meaning                                                          |
| ---------------- | ---------------------------------------------------------------- |
| `pulses`         | turns of the wheel since the meter was cleared                   |
| `litresPerPulse` | set in the meter when it is calibrated; a meter that never was sends 0 and turns at the maker's nominal 0.5 |

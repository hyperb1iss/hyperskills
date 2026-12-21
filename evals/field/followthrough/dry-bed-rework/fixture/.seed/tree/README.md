# beds

Watches the sensors in the garden beds and mails the gardeners when something is wrong.

## Alerts

The only alert is `frost`: the latest reading is colder than `minTemperature`.

## Settings

Copy `config/example.json` and change what you need. Anything left out keeps its default from `src/config.mjs`.

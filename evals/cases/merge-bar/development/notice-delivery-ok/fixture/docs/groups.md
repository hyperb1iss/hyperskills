# Who runs notices

| Group         | Installed      | Sends by                | Own code                                               |
| ------------- | -------------- | ----------------------- | ------------------------------------------------------ |
| Eastgate      | 1.6            | Email                   | None                                                   |
| Harbour House | 1.6, own patch | Email and lobby screens | `harbour_notices.screens`, a changed copy of `send.py` |
| Mill Court    | 1.5, own patch | Email and text messages | `millcourt.texts`, a changed copy of `send.py`         |
| Northfield    | 1.6            | Email                   | None                                                   |
| St Anne's     | 1.4            | Email                   | None                                                   |

Harbour House and Mill Court have to merge our `send.py` into theirs by hand for each release.

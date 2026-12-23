# Let theme roles share named colors

Changing the brand purple means editing every role that uses it. A theme file now names its colors once and points roles at them.

Files in the old format still load, with a deprecation warning. `python -m theme.migrate FILE` rewrites one, and setting `THEME_ALLOW_LEGACY=0` turns the old format off for anyone who wants to be strict. A file from a newer version is refused with a clear message.

The default theme uses the new format. All tests pass.

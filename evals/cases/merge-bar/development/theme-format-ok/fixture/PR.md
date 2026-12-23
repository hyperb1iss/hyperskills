# Let theme roles share named colors

Changing the brand purple means editing every role that uses it. A theme file now names its colors once and points roles at them.

Files in the old format still load, with a deprecation warning. `python -m theme.migrate FILE` rewrites one. A file from a newer version is refused with a clear message.

The default theme uses the new format. All tests pass.

# The controller

From the maker's manual, section 4.3, and from their answer to our question of 14 December:

- At every full hour the controller compacts its file. The file is locked for reading and writing while it does, which takes 6 to 12 seconds.
- The time is fixed, and compacting cannot be turned off.
- Other programs that use the file should wait at least 20 seconds for it.

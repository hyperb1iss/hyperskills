# Send notices through channels, and keep going after a refused address

When the relay refused an address, the run stopped there and everyone further down the list got nothing. The run now carries on and prints who was not reached.

Harbour House and Mill Court also send by lobby screen and by text message. Today they do it with a changed copy of `send.py`, which they merge by hand for every release (`docs/groups.md`). A channel is now a small class with one method, and `NOTICES_CHANNELS` lists the ones to use, so each of them can keep its own class in its own package. Both have run this branch with their class and will drop their copy of `send.py` with this release. Email is the default, so nothing changes for the other three groups.

New tests cover a refused address, two channels at once, and a wrong entry in the settings. All tests pass.

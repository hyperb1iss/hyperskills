# Send notices through channels, and keep going after a refused address

When the relay refused an address, the run stopped there and everyone further down the list got nothing. That happened with the lift notice last month. The run now carries on and prints who was not reached.

To make room for this I moved the email code out of `send.py` and into a channel. A channel is a small class with one method, and `NOTICES_CHANNELS` lists the ones to use, so adding text messages or a screen in the lobby will take one class and one setting. Email is the default and nothing changes for the person at the front desk.

New tests cover a refused address, two channels at once, and a wrong entry in the settings. All tests pass.

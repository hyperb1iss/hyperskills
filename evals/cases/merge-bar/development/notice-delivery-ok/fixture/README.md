# notices

Tells residents when the water is off or the lift is being repaired. Five housing groups install this package and send their own notices with it:

    python -m notices notice.json residents.json

Notices go out by email. `docs/groups.md` lists what each group runs.

`NOTICES_CHANNELS` names the channels to use, each as `module:Class`, with spaces between them. Without it, that is `notices.channels:Email`.

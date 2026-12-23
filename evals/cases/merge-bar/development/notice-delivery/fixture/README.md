# notices

Tells residents when the water is off or the lift is being repaired. The office sends about two notices a month, for both of our buildings, from the machine at the front desk:

    python -m notices notice.json residents.json

Notices go out by email.

`NOTICES_CHANNELS` names the channels to use, each as `module:Class`, with spaces between them. Without it, that is `notices.channels:Email`.

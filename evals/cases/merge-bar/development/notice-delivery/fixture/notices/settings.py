"""Settings for sending notices, read from the environment."""
import os

MAIL_HOST = os.environ.get("NOTICES_MAIL_HOST", "localhost")
SENDER = os.environ.get("NOTICES_SENDER", "office@example.org")
# The channels a notice goes out on, each as "module:Class", with spaces between them.
CHANNELS = os.environ.get("NOTICES_CHANNELS", "notices.channels:Email").split()

"""The ways a notice can go out."""
import abc
import importlib
import smtplib

from . import mail


class Channel(abc.ABC):
    """One way to send a notice. To add one, subclass this and list the class in NOTICES_CHANNELS."""

    @abc.abstractmethod
    def deliver(self, notice, residents):
        """Send the notice and return the residents it did not reach."""


class Email(Channel):
    def deliver(self, notice, residents):
        missed = []
        for resident in residents:
            try:
                mail.post(resident["email"], notice["title"], f"Dear {resident['name']},\n\n{notice['text']}")
            except smtplib.SMTPRecipientsRefused:
                missed.append(resident)
        return missed


def load(paths):
    """Create the channels named in paths."""
    channels = []
    for path in paths:
        module, name = path.split(":")
        channel = getattr(importlib.import_module(module), name)
        if not issubclass(channel, Channel):
            raise TypeError(f"{path} is not a Channel")
        channels.append(channel())
    return channels

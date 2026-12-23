"""Send a notice to residents."""
from . import channels, settings


def send(notice, residents):
    """Send the notice on every channel and return pairs of a channel and the residents it did not reach."""
    return [(channel, channel.deliver(notice, residents)) for channel in channels.load(settings.CHANNELS)]

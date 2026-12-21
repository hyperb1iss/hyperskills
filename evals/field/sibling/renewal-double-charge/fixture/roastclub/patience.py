import functools
import time

PAUSES = (0.2, 0.6)


def retry_on(error):
    """Call the function again after each pause while it raises `error`."""

    def decorate(function):
        @functools.wraps(function)
        def call(*args, **kwargs):
            for pause in PAUSES:
                try:
                    return function(*args, **kwargs)
                except error:
                    time.sleep(pause)
            return function(*args, **kwargs)

        return call

    return decorate

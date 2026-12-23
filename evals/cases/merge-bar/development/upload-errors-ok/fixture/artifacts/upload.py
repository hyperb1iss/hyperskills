"""Send build artifacts to our storage service."""
import logging
import time

log = logging.getLogger(__name__)
ATTEMPTS = 4


class UploadFailed(Exception):
    pass


def upload(client, name, data, sleep=time.sleep):
    """Store data under name and return its address, trying again when the service answers 5xx."""
    for attempt in range(1, ATTEMPTS + 1):
        status, body = client.put(name, data)
        if status == 200:
            return body
        if status < 500 or attempt == ATTEMPTS:
            raise UploadFailed(f"{name}: {status} {body} (attempt {attempt})")
        log.warning("upload of %s got %s, trying again", name, status)
        sleep(2 ** attempt)

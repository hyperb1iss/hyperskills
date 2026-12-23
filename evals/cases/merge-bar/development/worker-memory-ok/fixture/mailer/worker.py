"""Render and send queued mails, one at a time."""
import logging

from .render import render

log = logging.getLogger(__name__)
MAX_JOBS = 20_000


def run(queue, send, max_jobs=MAX_JOBS):
    """Work until the queue is empty or max_jobs are done, and return how many mails went out.

    The supervisor starts a fresh worker whenever one exits, so stopping here gives the memory back.
    """
    sent = 0
    while sent < max_jobs and (job := queue.pop()) is not None:
        send(job["to"], render(job["template"], job["values"]))
        sent += 1
    log.info("worker stopping after %s mails", sent)
    return sent

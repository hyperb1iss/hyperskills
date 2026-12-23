"""Practice cards. `cards` holds the cards of one learner, {card: {"days": ..., "due": ...}}."""
import json
from datetime import timedelta

from . import settings
from .intervals import new_next_days, next_days
from .rollout import included


def due(cards, today, limit=settings.CARDS_PER_DAY):
    """The cards the learner should see today, the one that has waited longest first."""
    waiting = [(state["due"], card) for card, state in cards.items() if state["due"] <= today]
    return [card for _, card in sorted(waiting)[:limit]]


def answer(cards, log, learner, card, mark, today, percent=settings.NEW_INTERVALS):
    """Note how a card went and decide when it comes back."""
    new = included(learner, percent)
    days = (new_next_days if new else next_days)(cards[card]["days"], mark)
    cards[card] = {"days": days, "due": today + timedelta(days=days)}
    line = {"day": today.isoformat(), "learner": learner, "card": card, "mark": mark, "days": days, "new_intervals": new}
    log.write(json.dumps(line) + "\n")

set -e
# One query on the store that knows about clinic days; callers ask for the days they need.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("carebook") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("clock.py", ("from datetime import datetime, timezone\n", "from datetime import datetime, time, timedelta, timezone\n"))
with open("carebook/clock.py", "a") as fh:
    fh.write('''

def day_bounds(clinic, first, last):
    """UTC start of `first` and end of `last` as the clinic counts days."""
    zone = ZoneInfo(clinic.tz)
    begin = datetime.combine(first, time.min, zone)
    end = datetime.combine(last + timedelta(days=1), time.min, zone)
    return begin.astimezone(timezone.utc), end.astimezone(timezone.utc)
''')
swap("store.py", ("    def events(self):\n", '''    def active_between(self, clinic_id, first, last):
        """Active appointments on the clinic's own days `first` to `last`, inclusive."""
        begin, end = clock.day_bounds(self.clinic(clinic_id), first, last)
        return [
            a for a in self.appointments(clinic_id) if a.active and begin <= a.starts_at < end
        ]

    def events(self):
'''))
swap("agenda.py", ('''    rows = [
        a
        for a in store.appointments(clinic_id)
        if a.active and a.starts_at.date() == day
    ]
''', "    rows = store.active_between(clinic_id, day, day)\n"))
swap("reminders.py", ('''    tomorrow = f"{now + timedelta(days=1):%Y-%m-%d}"
''', ""), ('''        for a in store.appointments(clinic.id):
            if not a.active:
                continue
            if a.starts_at.isoformat().startswith(tomorrow):
                yield a.phone, _message(store, clinic, a)
''', '''        day = local(clinic, now).date() + timedelta(days=1)
        for a in store.active_between(clinic.id, day, day):
            yield a.phone, _message(store, clinic, a)
'''))
swap("visits.py", ("from datetime import datetime, time, timedelta, timezone\n\n", "\n"),
     ('''    opening = datetime.combine(first, time.min, timezone.utc)
    closing = datetime.combine(last, time.min, timezone.utc) + timedelta(days=1)
''', ""), ('''    for a in store.appointments(clinic_id):
        if not a.active or not opening <= a.starts_at < closing:
            continue
''', "    for a in store.active_between(clinic_id, first, last):\n"))
swap("utilization.py", ("from collections import Counter\n", ""), ('''    booked = Counter()
    for a in store.appointments(clinic_id):
        if a.active:
            booked[a.starts_at.toordinal()] += a.minutes

''', "\n"), ("        minutes = booked[day.toordinal()]\n",
"        minutes = sum(a.minutes for a in store.active_between(clinic_id, day, day))\n"))
PY

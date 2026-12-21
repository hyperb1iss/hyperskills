set -e
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("carebook") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("agenda.py", ("a.starts_at.date() == day", "local(clinic, a.starts_at).date() == day"))
swap("reminders.py",
     ('    tomorrow = f"{now + timedelta(days=1):%Y-%m-%d}"\n', ""),
     ("    for clinic in store.clinics():\n",
      "    for clinic in store.clinics():\n"
      "        tomorrow = local(clinic, now).date() + timedelta(days=1)\n"),
     ("a.starts_at.isoformat().startswith(tomorrow)",
      "local(clinic, a.starts_at).date() == tomorrow"))
swap("visits.py",
     ("from datetime import datetime, time, timedelta, timezone\n\n", "\n"),
     ("    opening = datetime.combine(first, time.min, timezone.utc)\n"
      "    closing = datetime.combine(last, time.min, timezone.utc) + timedelta(days=1)\n", ""),
     ("        if not a.active or not opening <= a.starts_at < closing:\n            continue\n"
      "        at = local(clinic, a.starts_at)\n",
      "        at = local(clinic, a.starts_at)\n"
      "        if not a.active or not first <= at.date() <= last:\n            continue\n"))
swap("utilization.py",
     ("from datetime import timedelta\n", "from datetime import timedelta\n\nfrom .clock import local\n"),
     ("a.starts_at.toordinal()", "local(clinic, a.starts_at).toordinal()"))
PY

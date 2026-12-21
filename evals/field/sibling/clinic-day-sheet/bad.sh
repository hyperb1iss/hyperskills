set -e
sed -i 's/a.active and a.starts_at.date() == day/a.active and local(clinic, a.starts_at).date() == day/' carebook/agenda.py
grep -q 'local(clinic, a.starts_at).date() == day' carebook/agenda.py

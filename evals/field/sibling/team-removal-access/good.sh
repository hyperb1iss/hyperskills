set -e
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("src") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("teams.js", ("removeMember({ db }", "removeMember({ db, access }"),
     ("members.filter((id) => id !== personId) });\n", "members.filter((id) => id !== personId) });\n  access.forget(personId);\n"))
swap("folders.js", ("stopSharing({ db }", "stopSharing({ db, access }"),
     ("  if (teams.delete(teamId)) db.updateFolder(folderId, { teams: [...teams] });\n",
      "  if (!teams.delete(teamId)) return;\n  db.updateFolder(folderId, { teams: [...teams] });\n  db.team(teamId).members.forEach(access.forget);\n"))
swap("people.js", ("suspend({ db, now }", "suspend({ db, now, access }"),
     ("{ suspended: true, suspendedAt: new Date(now()).toISOString() });\n", "{ suspended: true, suspendedAt: new Date(now()).toISOString() });\n  access.forget(personId);\n"))
swap("directory.js", ("applyDirectory({ db }", "applyDirectory({ db, access }"),
     ("    db.updateTeam(teamId, { members: [...after] });\n", "    db.updateTeam(teamId, { members: [...after] });\n    before.symmetricDifference(after).forEach(access.forget);\n"))
PY

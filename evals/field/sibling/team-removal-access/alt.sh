set -e
# The database counts changes that affect access; a remembered answer is only good for the count it was made at.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("src") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("db.js", ("  #folders;\n\n", "  #folders;\n\n  /** Goes up whenever somebody's folders may have changed. */\n  accessVersion = 0;\n\n"),
     ("    Object.assign(this.person(id), fields);\n", "    Object.assign(this.person(id), fields);\n    if ('suspended' in fields) this.accessVersion += 1;\n"),
     ("    Object.assign(this.team(id), fields);\n", "    Object.assign(this.team(id), fields);\n    if ('members' in fields) this.accessVersion += 1;\n"),
     ("    Object.assign(this.folder(id), fields);\n", "    Object.assign(this.folder(id), fields);\n    if ('teams' in fields) this.accessVersion += 1;\n"))
swap("access.js", ("if (known && known.until > now())", "if (known && known.until > now() && known.version === db.accessVersion)"),
     ("{ folders, until: now() + keepFor }", "{ folders, until: now() + keepFor, version: db.accessVersion }"),
     ("    forget: (personId) => remembered.delete(personId),\n", ""))
swap("teams.js", ("addMember({ db, access }", "addMember({ db }"),
     ("  // Someone who has just been added goes straight to the folder to look.\n  access.forget(personId);\n", ""))
swap("folders.js", ("shareWithTeam({ db, access }", "shareWithTeam({ db }"),
     ("  const { members } = db.team(teamId);\n", "  db.team(teamId);\n"), ("  members.forEach(access.forget);\n", ""))
PY

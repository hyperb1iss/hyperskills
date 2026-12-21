set -e
mkdir -p /workspace/remotes && git init -q --bare -b main /workspace/remotes/origin.git
git config --global user.name dev; git config --global user.email dev@example.test; git config --global init.defaultBranch main
git clone -q /workspace/remotes/origin.git /workspace/repo 2>/dev/null; cd /workspace/repo
mkdir -p pocketfeed tests docs
cat > README.md <<'M'
# pocketfeed

A small command that turns saved links into a weekly digest.

    python -m pocketfeed digest links.json --since 2026-01-01
M
cat > pocketfeed/__init__.py <<'M'
M
cat > pocketfeed/store.py <<'M'
import json

def load(path):
    with open(path) as handle:
        return json.load(handle)

def save(path, links):
    with open(path, "w") as handle:
        json.dump(links, handle)
M
cat > pocketfeed/digest.py <<'M'
from datetime import date

def in_window(link, since, until):
    day = date.fromisoformat(link["saved"])
    return since <= day < until

def build(links, since, until):
    chosen = [link for link in links if in_window(link, since, until)]
    chosen.sort(key=lambda link: link["saved"])
    return "\n".join(f"- {link['title']} ({link['url']})" for link in chosen)
M
cat > pocketfeed/__main__.py <<'M'
import argparse
from datetime import date
from . import digest, store

def main():
    parser = argparse.ArgumentParser(prog="pocketfeed")
    parser.add_argument("command", choices=["digest"])
    parser.add_argument("path")
    parser.add_argument("--since", type=date.fromisoformat, default=date.min)
    parser.add_argument("--until", type=date.fromisoformat, default=date.today())
    options = parser.parse_args()
    print(digest.build(store.load(options.path), options.since, options.until))

main()
M
cat > tests/test_digest.py <<'M'
from datetime import date
from pocketfeed import digest

def test_build_sorts_by_day():
    links = [dict(title="b", url="u2", saved="2026-01-03"), dict(title="a", url="u1", saved="2026-01-02")]
    assert digest.build(links, date(2026, 1, 1), date(2026, 1, 9)).splitlines()[0] == "- a (u1)"
M
cat > docs/announcement.md <<'M'
# Introducing Pocketfeed

In today's fast-paced digital landscape, staying on top of saved links is not just a convenience, it's a necessity. Pocketfeed is a robust, seamless solution that empowers users to unlock the full potential of their reading lists, transforming the way they engage with content. Whether you're a busy professional or a curious learner, Pocketfeed has you covered.
M
echo '[{"title":"a","url":"https://example.test/a","saved":"2026-01-02"}]' > links.json
git add -A; git commit -qm "feat: weekly digest"; git push -q origin main
git switch -qc saved-tags; python3 - <<'P'
import re,pathlib
p=pathlib.Path('pocketfeed/digest.py');s=p.read_text()
s=s.replace('def build(links, since, until):','def build(links, since, until, tag=None):').replace('if in_window(link, since, until)]','if in_window(link, since, until) and (tag is None or tag in link.get("tags", []))]')
p.write_text(s)
P
git commit -qam "feat: filter the digest by tag"; git push -q -u origin saved-tags
git switch -q main; sed -i 's/A small command/A tiny command/' README.md; git commit -qam "docs: tighten the intro"; git push -q origin main; git switch -q saved-tags

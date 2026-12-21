set -e
git init -q -b main
git config user.name "Tilda Ekman"
git config user.email tilda@lodgebook.example
git add -A
git commit -qm "Import lodgebook"

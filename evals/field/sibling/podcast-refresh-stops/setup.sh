set -e
git init -q -b main
git config user.name "Noemi Raske"
git config user.email noemi@earshot.example
git add -A
git commit -qm "Import earshot"

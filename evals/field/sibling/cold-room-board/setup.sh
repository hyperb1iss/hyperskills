set -e
git init -q -b main
git config user.name "Aldo Brandt"
git config user.email aldo@frostline.example
git add -A
git commit -qm "Import frostline"

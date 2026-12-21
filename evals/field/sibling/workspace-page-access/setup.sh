set -e
git init -q -b main
git config user.name "Imre Castellan"
git config user.email imre@fieldnotes.example
git add -A
git commit -qm "Import fieldnotes api"

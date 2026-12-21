set -e
git init -q -b main
git config user.name "Saskia Thorne"
git config user.email saskia@gatehouse.example
git add -A
git commit -qm "Import gatehouse"

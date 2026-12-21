set -e
git init -q -b main
git config user.name "Marit Solberg"
git config user.email marit@fernhouse.example
git add -A
git commit -qm "Import fernhouse"

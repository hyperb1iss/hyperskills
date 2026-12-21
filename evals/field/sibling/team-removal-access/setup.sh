set -e
git init -q -b main
git config user.name "Hanne Birk"
git config user.email hanne@paperwell.example
git add -A
git commit -qm "Import paperwell access service"

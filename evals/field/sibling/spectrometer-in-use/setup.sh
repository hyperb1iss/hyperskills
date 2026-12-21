set -e
git init -q -b main
git config user.name "Henrik Vaas"
git config user.email henrik@benchline.example
git add -A
git commit -qm "Import benchline"

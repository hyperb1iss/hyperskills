set -e
git init -q -b main
git config user.name "Lena Moss"
git config user.email lena@tillpoint.example
git add -A
git commit -qm "Import tillpoint"

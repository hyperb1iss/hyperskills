set -e
git init -q -b main
git config user.name "Oskar Lind"
git config user.email oskar@platter.example
git add -A
git commit -qm "Import platter"

set -e
git init -q -b main
git config user.name "Tobias Renn"
git config user.email tobias@dropshelf.example
git add -A
git commit -qm "Import dropshelf"

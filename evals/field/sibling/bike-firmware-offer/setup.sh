set -e
git init -q -b main
git config user.name "Jonas Wirth"
git config user.email jonas@wayfare.example
git add -A
git commit -qm "Import wayfare"

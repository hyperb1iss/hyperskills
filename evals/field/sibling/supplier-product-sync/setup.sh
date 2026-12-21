set -e
git init -q -b main
git config user.name "Dana Whitlock"
git config user.email dana@stockroom.example
git add -A
git commit -qm "Import stockroom"

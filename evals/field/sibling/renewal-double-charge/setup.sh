set -e
git init -q -b main
git config user.name "Petra Lind"
git config user.email petra@roastclub.example
git add -A
git commit -qm "Import roastclub billing"

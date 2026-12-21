#!/bin/bash
set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

cd "$PROJECT_ROOT"

echo "=== Sema Release Build ==="
echo ""

# 1. Build web frontend
echo "Building web frontend..."
cd web
npm ci
npm run build
echo "Copying frontend to server static..."
rm -rf ../src/sema/server/static/assets \
       ../src/sema/server/static/index.html \
       ../src/sema/server/static/__spa-fallback.html \
       ../src/sema/server/static/favicon.svg \
       ../src/sema/server/static/sema_logo.svg
cp -R build/client/. ../src/sema/server/static/
cd "$PROJECT_ROOT"
echo "  ✓ Frontend built"
echo ""

# 2. Regenerate and verify the paper with the same workflow as the repository.
"$SCRIPT_DIR/compile_paper.sh"
echo "  ✓ PDF compiled"
echo ""

# 3. Build and verify the Python package
echo "Building Python package..."
python3 -m build
python3 scripts/verify_release_artifacts.py
echo "  ✓ Package built"
echo ""

echo "=== Build Complete ==="
echo ""
echo "Artifacts:"
echo "  Frontend:  src/sema/server/static/"
echo "  Paper:     paper/sema.pdf"
echo "  Package:   dist/"
echo ""
echo "For the release procedure, see CONTRIBUTING.md."

#!/bin/bash
set -e

# Get the script's directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "Using project root: $PROJECT_ROOT"

# Ensure we are in the project root for python imports to work if needed
cd "$PROJECT_ROOT"

PYTHON="${PYTHON:-python3}"
if [ -x "$PROJECT_ROOT/.venv/bin/python" ]; then
    PYTHON="$PROJECT_ROOT/.venv/bin/python"
fi

run_python_step() {
    "$PYTHON" "$@" || {
        echo "ERROR: Python step failed: $*" >&2
        exit 1
    }
}

# 1. Generate Tables (outputs .tex files for \input)
echo "Generating tables..."
run_python_step scripts/generate_paper_tables.py

# 2. Generate Pattern Cards (outputs pattern_cards.tex for appendix)
echo "Generating pattern cards..."
run_python_step scripts/generate_pattern_cards.py

# 3. Update Paper Hashes
echo "Updating paper hashes..."
run_python_step scripts/update_paper_hashes.py

# 4. Calculate Stats
echo "Calculating stats..."
run_python_step scripts/calculate_graph_stats.py

# 5. Compile Paper (pdflatex -> bibtex -> pdflatex x3)
# Clean stale aux to force fresh resolution after hash updates
echo "Compiling PDF..."
cd paper
rm -f sema.aux sema.bbl sema.blg sema.log
compile_pass() {
    pdflatex -interaction=nonstopmode -halt-on-error sema.tex > /dev/null || {
        echo "ERROR: PDF compilation failed. See paper/sema.log." >&2
        exit 1
    }
}
compile_pass
bibtex sema
compile_pass
compile_pass
compile_pass

# An earlier tracked PDF can still exist even if no new output was written.
if [ ! -s sema.pdf ] || ! grep -q '^Output written on sema.pdf' sema.log; then
    echo "ERROR: No successful PDF output recorded in paper/sema.log." >&2
    exit 1
fi
if grep -q "LaTeX Warning.*undefined" sema.log; then
    echo "ERROR: Undefined references remain in paper/sema.log." >&2
    grep "LaTeX Warning.*undefined" sema.log | head -5 >&2
    exit 1
fi
PAGES=$(grep 'Output written' sema.log | tail -1 | grep -o '[0-9]* pages')
echo "Done. PDF is at paper/sema.pdf ($PAGES, 0 undefined)"

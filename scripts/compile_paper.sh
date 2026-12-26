#!/usr/bin/env bash
# Build paper/main.pdf (4-page IEEE CAL manuscript) and verify the page count.
set -euo pipefail
cd "$(dirname "$0")/../paper"

# TinyTeX / TeX Live may live outside PATH in this workspace; add it if present.
if ! command -v pdflatex >/dev/null 2>&1; then
  for d in "$HOME/.TinyTeX/bin/x86_64-linux" "/workspace/.TinyTeX/bin/x86_64-linux"; do
    if [ -x "$d/pdflatex" ]; then export PATH="$d:$PATH"; break; fi
  done
fi

pdflatex -interaction=nonstopmode -halt-on-error main.tex > /dev/null
bibtex main > /dev/null
pdflatex -interaction=nonstopmode -halt-on-error main.tex > /dev/null
pdflatex -interaction=nonstopmode -halt-on-error main.tex > /dev/null

python3 - <<'EOF'
import re, sys
from pathlib import Path
try:
    import pymupdf
    doc = pymupdf.open("main.pdf")
    pages = doc.page_count
    text = "".join(p.get_text() for p in doc)
except Exception as exc:  # pragma: no cover
    print("page-count check skipped (pymupdf unavailable):", exc)
    sys.exit(0)
print("main.pdf pages:", pages)
print("unresolved '??' markers:", text.count("??"), "| '[?]':", text.count("[?]"))
if pages > 4:
    print("ERROR: manuscript exceeds the CAL 4-page limit")
    sys.exit(1)
if "??" in text or "[?]" in text:
    print("ERROR: unresolved LaTeX references")
    sys.exit(1)
EOF

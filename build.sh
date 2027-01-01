#!/bin/bash
set -e
cd "$(dirname "$0")"
typeset_book() {
  xelatex -no-pdf -recorder -file-line-error -halt-on-error -interaction=nonstopmode main.tex >"pass$1.log" 2>&1 || { tail -24 "pass$1.log"; exit 1; }
  grep 'Output written on' "pass$1.log"
  python3 reindex.py >index-log.txt
}
typeset_book 1
TMPDIR="$(mktemp -d)" biber main >biber.log 2>&1 || { tail -20 biber.log;exit 1; }
typeset_book 2
typeset_book 3
for i in 4 5 6;do
 if grep -Eq 'Rerun to get|Please rerun LaTeX|Rerun LaTeX' main.log || ! cmp -s current-index.tex book-indexes.tex;then
  cp book-indexes.tex current-index.tex
  typeset_book "$i"
 else break;fi
done
cmp -s current-index.tex book-indexes.tex
xdvipdfmx -q -o Language-Landscapes-en-2027-01.pdf main.xdv 2>xdv.log

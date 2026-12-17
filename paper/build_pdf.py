#!/usr/bin/env python3
# build_pdf.py
# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
"""Print the paper page paper/html/lapat-paper.html to a PDF file with a Chrome or Chromium program, headless.

    python paper/build_html.py             # first: the page from the Markdown source
    python paper/build_pdf.py              # then: paper/lapat-paper.pdf

No header and no footer of the browser. Two printings of one page can differ in their bytes, because the program
writes the time of the printing into the file; so no check compares the PDF file with its source. The Markdown file
is the source, and the HTML page is checked against it. Exit code 0 when the file was written."""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def main(a):
    if a: print(__doc__); return 2
    chrome = next((p for p in map(shutil.which, ('google-chrome', 'chromium', 'chromium-browser', 'chrome')) if p), None)
    if not chrome: print('build_pdf: no Chrome or Chromium program was found'); return 1
    page = os.path.join(HERE, 'html', 'lapat-paper.html'); pdf = os.path.join(HERE, 'lapat-paper.pdf')
    if not os.path.exists(page): print('build_pdf: no page ' + page + ' (run build_html.py first)'); return 1
    if os.path.exists(pdf): os.remove(pdf)
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([chrome, '--headless=new', '--disable-gpu', '--no-first-run', '--user-data-dir=' + prof, '--no-pdf-header-footer',
                        '--print-to-pdf=' + pdf, 'file://' + page], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    ok = os.path.exists(pdf) and os.path.getsize(pdf) > 10000
    print(('  ok    ' if ok else '  FAIL  ') + os.path.basename(pdf) + ((' %d bytes' % os.path.getsize(pdf)) if ok else ''))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

"""Builds the try-it page: the committed dashboard, unchanged, plus demo.html (the demo strip and a pretend pack in the browser). Usage: build_demo.py OUT.html"""
import pathlib, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
def show(name): return subprocess.run(["git", "show", f"HEAD:./../dashboard/{name}"], cwd=here, capture_output=True, text=True)
new = show("next.html"); page = (new if new.returncode == 0 else show("index.html")).stdout   # next.html until it is renamed to index.html
def one(a, b):
    global page
    assert page.count(a) == 1, (page.count(a), a); page = page.replace(a, b)
one("<title>Pack</title>", '<title>Pack control demo</title>\n<meta name="claude:search" content="Try-it demo of a battery pack dashboard with a simulated pack: a line drawing of the pack with live values, charts of the last day, an analysis of two weeks, and a menu to open or close the contactor. A grey strip on top plugs in loads, presses the lid button and causes faults. White, black and red.">')
one("</head><body>", "</head><body>\n" + (here / "demo.html").read_text())
pathlib.Path(sys.argv[1]).write_text(page)

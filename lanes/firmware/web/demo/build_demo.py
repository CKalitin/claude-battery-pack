"""Builds the try-it page: the committed dashboard plus demo.html (a pretend pack in the browser). Usage: build_demo.py OUT.html"""
import pathlib, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
page = subprocess.run(["git", "show", "HEAD:./../dashboard/index.html"], cwd=here, capture_output=True, text=True, check=True).stdout
def one(a, b):
    global page
    assert page.count(a) == 1, (page.count(a), a[:60]); page = page.replace(a, b)
one("<title>Pack</title>", '<title>Pack control demo</title>\n<meta name="claude:search" content="Try-it demo of a battery pack dashboard with a simulated pack. Close or open the contactor, clear faults, plug in a load or charger, and see how the page answers. Light cards with red accents.">')
one("@media (prefers-color-scheme: light){:root{", "@media all{:root{")   # Chris uses light mode
one("<body>", "<body>\n" + (here / "demo.html").read_text())
old = "if (ask && shown && key !== shown.key) endAsk("   # review 2 M2: an open question survives harmless state changes; drop this once the dashboard has it
if page.count(old) == 1: page = page.replace(old, 'if (ask && shown && key !== shown.key && !(ask.cmd === "open" && ["PRECHARGE", "CLOSING", "CLOSED", "CHARGING"].includes(d.state))) endAsk(')
pathlib.Path(sys.argv[1]).write_text(page)

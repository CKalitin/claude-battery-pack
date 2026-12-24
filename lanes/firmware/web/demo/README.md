# Try-it demo of the dashboard
Chris, 2026-12-24: "get me an example control website running so i can poke around".
- `demo.html`: the demo panel and a pretend pack (JavaScript, replaces `fetch`). A simple copy of the rules in `fw/spec/web-control.md`, not the firmware. Its password is the word demo; no real password is involved.
- `build_demo.py OUT.html`: joins it with the committed `../dashboard/index.html`, light only. It patches in one review 2 fix (an open question survives harmless state changes) until the dashboard has it.
- `demo_test.py FOLDER`: clicks through the built `index.html` at 390 and 1280 px (2026-12-24: 0 failures).
- Live copy: https://claude.ai/artifact/Uj47B8k7M88qJhY68otdBy (private to Chris). Rebuild and republish to the same address when the dashboard changes.

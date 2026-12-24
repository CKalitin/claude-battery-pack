"""Put the build plan together: python3 docs/build-plan/build_doc.py  ->  reports/build-plan/build-plan.md (then md2pdf).
Fills {h:...} (hours), {e:...} (evenings of 4 h) and {total} from the steps; puts the emergency page behind page 1; drops source comments."""
import re, glob, os, math, subprocess, sys, json
import sittings as Z
from sittings import H
R = os.path.join(H, "..", "..", "reports", "build-plan"); os.makedirs(R, exist_ok=True)
SP = {a: sp for a, w, sp, q in Z.SIT}
sm = lambda x: Z.mins(Z.pick(x[1:])) if x.startswith("=") else sum(Z.mins(Z.pick(SP[a])) for a in x.split("+"))
def fill(t):
    t = re.sub(r"\{h:([^}]+)\}", lambda m: Z.h(sm(m[1])), t)
    t = re.sub(r"\{e:([^}]+)\}", lambda m: str(math.ceil(sm(m[1]) / 240)), t)
    return t.replace("{total}", Z.h(Z.total())).replace("{sittings}", Z.sitting_table()).replace("{hours}", Z.hours_table()).replace("{person}", str(sum(s["person"] for s in Z.S if s["k"][0] != 14)))
for b in Z.check(): print("SITTINGS:", b)
T = {os.path.basename(f)[:2]: open(f).read() for f in sorted(glob.glob(f"{H}/[0-9][0-9]-*.md"))}
m = re.search(r"(?ms)^### 14\.8 Emergenc.*?(?=^### |\Z)", T.get("14", ""))
em = m[0] if m else ""
if em: T["14"] = T["14"].replace(em, "")
else: print("NO EMERGENCY PAGE FOUND")
PB = '\n\n<div class="pb"></div>\n\n'
for k in T: T[k] = re.sub(r"(?m)^#{1,2} (?:Section )?(\d+)[.:]? (?=\D)", r"## \1. ", T[k])
em = re.sub(r"(?m)^### 14\.8 ", "## ", em)
head = fill(T.pop("01")).replace("{emergency}", PB + em + PB)
body = "# Build plan: the Claude battery pack, from parcels to first charge\n\n" + head + PB + "{ticks}" + PB + PB.join(T[k] for k in sorted(T))
body = re.sub(r"[ \t]*<!--.*?-->", "", body, flags=re.S)
body = re.sub(r"(?:step |section )?14\.8\b", "the emergency page", body)
body = body.replace("](fig/", "](../../docs/build-plan/fig/")
heads = ["Emergencies", "Tick lists"] + [h for h in re.findall(r"(?m)^## (\d+\. .*)$", body) if not h.startswith("1. ")]
short = lambda h: ("**" + h + "**") if h == "Emergencies" else re.split(r"[:,]", h)[0]
def write(pages):
    c = [f"{short(h)} | {pages.get(h, '000')}" for h in heads]; n = (len(c) + 1) // 2; c += [" | "] * (2 * n - len(c))
    c = "| Section | Page | Section | Page |\n|---|---|---|---|\n" + "\n".join(f"| {c[k]} | {c[k + n]} |" for k in range(n))
    open(f"{R}/build-plan.md", "w").write(re.sub(r"\n{3,}", "\n\n", body.replace("{contents}", c).replace("{ticks}", Z.ticklists(pages))))
if "--md" in sys.argv: write({}); print(len(body.split()), "words, no PDF made"); sys.exit()
def pdf():
    subprocess.run(["md2pdf", f"{R}/build-plan.pdf", f"{R}/build-plan.md"], check=True, stdout=subprocess.DEVNULL)
    return subprocess.run(["pdftotext", "-layout", f"{R}/build-plan.pdf", "-"], capture_output=True, text=True).stdout.split("\f")
CACHE = f"{R}/.pages.json"                        # --fast: one PDF pass with the page numbers of the last full run
if "--fast" in sys.argv and os.path.exists(CACHE): write(json.load(open(CACHE))); print(len(pdf()) - 1, "pages, page numbers from the last full run"); sys.exit()
write({}); pg = pdf(); pages = {}; n = 2
for h in heads:                                    # headings come in order; page 1 is the contents
    k = re.sub(r"\s+", " ", h)[:30]
    for m in range(n, len(pg) + 1):
        if any(re.sub(r"\s+", " ", l).strip().startswith(k) for l in pg[m - 1].split("\n")): pages[h] = n = m; break
    else: print("NO PAGE FOUND:", h)
for s in Z.S:
    if s["k"][0] in (1, 15, 16): continue
    k = f"{s['id']} {s['name']}"[:22]
    for m in range(pages.get("2. Safety", 1), len(pg) + 1):
        if any(re.sub(r"\s+", " ", l).strip().startswith(k) for l in pg[m - 1].split("\n")): pages[s["id"]] = m; break
json.dump(pages, open(CACHE, 'w')); write(pages); n = len(pdf()) - 1
print(len(body.split()), "words;", n, "pages;", body.count("⚠️"), "marks;", len(re.findall(r"\{[a-z]+[:}]", body)) - 1, "tokens left"); print({h: pages.get(h) for h in heads})

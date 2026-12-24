"""Put the build plan together: python3 docs/build-plan/build_doc.py  ->  reports/build-plan/build-plan.md (then md2pdf).
Fills {h:...} (hours), {e:...} (evenings of 4 h) and {total} from the steps; puts the emergency page behind page 1; drops source comments."""
import re, glob, os, math
from times import minutes, steps, H
R = os.path.join(H, "..", "..", "reports", "build-plan"); os.makedirs(R, exist_ok=True)
hrs = lambda m: str(round(m / 60)) if m >= 600 else f"{m / 60:.1f}".replace(".0", "")
sm = lambda s: sum(minutes(x) for x in s.split("+"))
def fill(t):
    t = re.sub(r"\{h:([^}]+)\}", lambda m: hrs(sm(m[1])), t)
    t = re.sub(r"\{e:([^}]+)\}", lambda m: str(math.ceil(sm(m[1]) / 240)), t)
    return t.replace("{total}", str(round(sum(s[3] for s in steps() if s[0] != 14) / 60)))
T = {os.path.basename(f)[:2]: open(f).read() for f in sorted(glob.glob(f"{H}/[0-9][0-9]-*.md"))}
m = re.search(r"(?ms)^### 14\.8 Emergenc.*?(?=^### |\Z)", T.get("14", ""))
em = m[0] if m else ""
if em: T["14"] = T["14"].replace(em, "")
else: print("NO EMERGENCY PAGE FOUND")
out = ["# Build plan: the Claude battery pack, from parcels to first charge\n", fill(T.pop("01")), re.sub(r"^### 14\.8 ", "## ", em)] + [T[k] for k in sorted(T)]
t = "\n\n\\newpage\n\n".join(re.sub(r"(?m)^# (?=\d+\. )", "## ", x) for x in out if x.strip())
t = re.sub(r"[ \t]*<!--.*?-->", "", t, flags=re.S); t = re.sub(r"\n{3,}", "\n\n", t)
t = re.sub(r"(?:step |section )?14\.8\b", "the emergency page", t)
t = t.replace("](fig/", "](../../docs/build-plan/fig/")
open(f"{R}/build-plan.md", "w").write(t); print(len(t.split()), "words;", t.count("⚠️"), "marks;", len(re.findall(r"\{[he]:", t)), "tokens left")

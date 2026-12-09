"""Makers' installation rules (Chris 2026-12-06, via pcb/ops): every bought part has cited rows for its maker's installation rules (torque, bend
radius, cut-out, keep-out, hole pattern, panel thickness, screw penetration, crimp/mating) in docs/maker-rules.md, and this check fails when
  - a bought line has no Register entry (orphan bought part). Bought lines are read from the BOMs, not from the register:
      docs/bom.md P- and B-lines, docs/hardware-bom.md part lines (only wholly struck names skipped), and the PEM hardware named in cad/bom_v17.py's SCS lines;
  - a RULES entry has no rule row, or a DELEGATED entry's file/folder doesn't exist;
  - a rule row lacks the maker's words, our value, a verdict or a source; a PASS/FAIL row's source lacks a revision/date or a page/section/table,
    or cites either as ⚠️ (an unread source can't pass: make it OPEN);
  - a row's Check `file.py:TOKEN` names a file in cad/ that doesn't contain TOKEN (dangling check);
  - a row's verdict is FAIL.
OPEN rows (maker value unread or unpublished), NOT-CHOSEN, NO-DOC and DELEGATED entries are listed; with --release they fail the run.
Positive controls (must be rejected, printed at the end): a planted bought line with no entry; parser controls (a suffixed P-ID, a partly struck
hardware line, an SO- PEM number planted in the BOM texts must come out as orphans); a PASS row with no page; a PASS row with a ⚠️ value; a dangling check token.
Run: ~/.venvs/cad/bin/python cad/makers17.py [--release]"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
DOC = os.path.join(ROOT, "docs", "maker-rules.md")
VERDICTS = {"PASS", "FAIL", "OPEN", "DEVIATION", "BENCH"}       # DEVIATION: maker rule not met, accepted by Chris in an issue (his quote + MB-/PCB- ID in our value)
# BENCH (ops 2026-12-09): the maker publishes no rule for this (the maker's-words cell says "not published" and the source lists what was searched,
# with a date); our value names the v17 README assembly step that checks it on the real part ("README step 17b"), and that step must exist.
README17 = os.path.join(ROOT, "versions", "v17-option-d", "README.md")
STATUSES = {"RULES", "EXEMPT", "DELEGATED", "NOT-CHOSEN", "NO-DOC"}

def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]

def table(text, heading):
    """Rows of the first markdown table after `## heading` (header and rule lines dropped)."""
    sec = text.split(f"## {heading}", 1)[1].split("\n## ", 1)[0]
    rows = [cells(l) for l in sec.splitlines() if l.startswith("|")]
    return rows[2:]

# ---------------------------------------------------------------- bought lines, from the BOMs (independent of the register)
ID_CELL = r"\|\s*(?:\*\*)?([A-Z]{1,3}\d+[a-z]?)(?:\*\*)?\s*\|([^|]*)\|"     # any table ID, bold or not (review n1)
STRUCK = re.compile(r"~~[^~]*~~")
def struck(name):
    """A line is dropped only when its whole name is struck out (review M2: a partly struck name is still a bought line)."""
    return name.strip().startswith("~~") and not STRUCK.sub("", name).strip()

def bought_lines(bom_text=None, hw_text=None, scs_text=None):
    bom_text = bom_text if bom_text is not None else open(os.path.join(ROOT, "docs", "bom.md")).read()
    hw_text = hw_text if hw_text is not None else open(os.path.join(ROOT, "docs", "hardware-bom.md")).read()
    scs_text = scs_text if scs_text is not None else open(os.path.join(HERE, "bom_v17.py")).read()
    out = {}
    for l in bom_text.splitlines():
        m = re.match(ID_CELL, l)
        if m and not struck(m.group(2)): out[f"bom:{m.group(1)}"] = m.group(2).strip()[:60]
    sect = ""
    for l in hw_text.splitlines():
        if l.startswith("#"): sect = l.lstrip("#").strip()
        if sect.startswith("Findings"): break
        m = re.match(ID_CELL, l)
        if not m or struck(m.group(2)): continue
        key = f"hw:{m.group(1)}"
        if key in out and out[key] != m.group(2).strip()[:60]:
            out[f"DUPLICATE {key}"] = m.group(2).strip()[:60]
        out[key] = m.group(2).strip()[:60]
    for pn in set(re.findall(r"\b([A-Z]{1,6}\d?-(?:M\d+(?:\.\d+)?|\d{3,4})-\d+[A-Z]*)\b", scs_text)):   # any PEM-style number, metric or unified (CLS-440-1)
        out[f"scs:{pn}"] = f"PEM {pn} (SendCutSend-installed)"
    return out

# ---------------------------------------------------------------- the checks
SRC_REV = re.compile(r"\brev\b|\bREV\b|\bRev\b|\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}|\d{2}\.\d{2}\.\d{4}|:\d{4}\b")
SRC_PAGE = re.compile(r"\bp\.\s*\d|\bpage\b|\bsection\b|\bTable\b|\btable\b|\bnote\b")
UNREAD = re.compile(r"(rev|p\.|page|section)\s*⚠️", re.I)

def check(reg, rules, bought):
    fails, opens = [], []
    entries = {}
    for r in reg:
        if len(r) < 4: fails.append(f"register row malformed: {r}"); continue
        part, covers, status, note = r[:4]
        if status not in STATUSES: fails.append(f"{part}: status '{status}' not one of {sorted(STATUSES)}")
        entries[part] = (status, note, [c.strip() for c in covers.split(",") if c.strip()])
    covered = {}
    for part, (_, _, cov) in entries.items():
        for c in cov:
            if c in covered: fails.append(f"{c} covered twice ({covered[c]}, {part})")
            covered[c] = part
    for k, name in sorted(bought.items()):
        if k.startswith("DUPLICATE"): fails.append(f"{k}: two hardware-bom lines share this ID ({name}); give one a new ID"); continue
        if k not in covered: fails.append(f"orphan bought line {k} ({name}): no Register entry in docs/maker-rules.md")
    for c, part in covered.items():
        if c not in bought: fails.append(f"{part} covers {c}, which is in no BOM (stale register line)")
    rows_by = {}
    for r in rules:
        if len(r) < 7: fails.append(f"rule row malformed: {r[:2]}"); continue
        part, rule, words, src, ours, verdict, chk = r[:7]
        tag = f"{part} / {rule}"
        rows_by.setdefault(part, []).append(verdict)
        if part not in entries: fails.append(f"{tag}: no Register entry '{part}'")
        elif entries[part][0] != "RULES": fails.append(f"{tag}: entry status is {entries[part][0]}, not RULES")
        if verdict not in VERDICTS: fails.append(f"{tag}: verdict '{verdict}'"); continue
        if not words or not ours: fails.append(f"{tag}: maker's words or our value empty")
        if not src: fails.append(f"{tag}: no source document named")
        if verdict == "BENCH":
            m = re.search(r"README step (\d+[a-z]?)", ours)
            steps = set(re.findall(r"^(\d+[a-z]?)\. ", open(README17).read(), re.M)) if os.path.exists(README17) else set()
            if "not published" not in words.lower(): fails.append(f"{tag}: BENCH needs 'not published' in the maker's words (else it is OPEN)")
            if not re.search(r"20\d\d-\d\d-\d\d", src): fails.append(f"{tag}: BENCH source must list what was searched, with a date")
            if not m: fails.append(f"{tag}: BENCH needs 'README step N' in our value")
            elif m.group(1) not in steps: fails.append(f"{tag}: BENCH names README step {m.group(1)}, which isn't in the v17 README")
        elif verdict != "OPEN" and (not SRC_REV.search(src) or not SRC_PAGE.search(src)):
            fails.append(f"{tag}: a {verdict} row needs a source with a revision/date and a page/section/table ('{src[:60]}')")
        if verdict not in ("OPEN", "BENCH") and UNREAD.search(src): fails.append(f"{tag}: {verdict} on an unread source ('{src[:60]}'): make it OPEN")
        if verdict == "PASS" and ("⚠️" in words or "⚠️" in ours or "⚠️" in src): fails.append(f"{tag}: PASS with an unconfirmed (⚠️) quote, source or value: make it OPEN")
        if chk:
            m = re.match(r"([\w.]+\.py):(.+)$", chk)
            if not m: fails.append(f"{tag}: check '{chk}' is not file.py:TOKEN")
            else:
                f = os.path.join(HERE, m.group(1))
                if not os.path.exists(f) or m.group(2) not in open(f).read(): fails.append(f"{tag}: check {chk}: token not in {m.group(1)} (dangling)")
        if verdict == "DEVIATION" and not (re.search(r"\b(MB|PCB)-\d+\b", ours) and re.search(r"Chris[^\"“]*[\"“][^\"”]+[\"”]", ours)):
            fails.append(f"{tag}: DEVIATION needs Chris's quoted words and the issue ID in our value")
        if verdict == "FAIL": fails.append(f"{tag}: maker rule not met: ours {ours[:60]}")
        if verdict == "OPEN": opens.append(f"{tag}")
    for part, (status, note, _) in entries.items():
        if status == "RULES" and part not in rows_by: fails.append(f"{part}: status RULES but no rule rows")
        if status == "DELEGATED" and not os.path.exists(os.path.join(ROOT, note.split()[0])): fails.append(f"{part}: delegated to '{note.split()[0]}', which doesn't exist")
        if status in ("NOT-CHOSEN", "NO-DOC", "DELEGATED"): opens.append(f"{part}: {status} ({note[:70]})")
    return fails, opens

def main():
    release = "--release" in sys.argv
    text = open(DOC).read()
    reg, rules, bought = table(text, "Register"), table(text, "Rules"), bought_lines()
    fails, opens = check(reg, rules, bought)
    n_rules = sum(1 for r in rules if len(r) >= 7)
    npass = sum(1 for r in rules if len(r) >= 7 and r[5] == "PASS")
    ndev = sum(1 for r in rules if len(r) >= 7 and r[5] == "DEVIATION")
    nbench = sum(1 for r in rules if len(r) >= 7 and r[5] == "BENCH")
    print(f"maker rules: {len(bought)} bought lines, {len(reg)} register entries, {n_rules} rule rows ({npass} PASS, {sum(1 for r in rules if len(r) >= 7 and r[5] == 'OPEN')} OPEN, {ndev} DEVIATION accepted by Chris, {nbench} BENCH: no maker rule, checked at assembly)")
    for f in fails: print("  FAIL", f)
    for o in opens: print("  OPEN", o)
    # positive controls: each must be rejected
    pc_bad = 0
    b2 = dict(bought); b2["bom:P999"] = "planted part with no register entry"
    r1 = any("bom:P999" in f for f in check(reg, rules, b2)[0])
    print(f"  positive control: planted bought line with no entry -> {'rejected (expected)' if r1 else 'accepted: CHECK BROKEN, FAIL'}"); pc_bad += not r1
    planted = ["GV14", "planted no-page row", "words", "Sensata drawing Rev 28-Apr-2022", "ours", "PASS", ""]
    r2 = any("planted no-page row" in f for f in check(reg, rules + [planted], bought)[0])
    print(f"  positive control: PASS row with no page -> {'rejected (expected)' if r2 else 'accepted: CHECK BROKEN, FAIL'}"); pc_bad += not r2
    planted = ["GV14", "planted dangling check", "words", "Sensata drawing Rev 28-Apr-2022, p. 3", "ours", "PASS", "fasteners17.py:NO_SUCH_TOKEN_x9"]
    r3 = any("planted dangling check" in f for f in check(reg, rules + [planted], bought)[0])
    print(f"  positive control: dangling check token -> {'rejected (expected)' if r3 else 'accepted: CHECK BROKEN, FAIL'}"); pc_bad += not r3
    planted = ["GV14", "planted unconfirmed value", "words", "Sensata drawing Rev 28-Apr-2022, p. 3", "2.6 mm ⚠️ scaled", "PASS", ""]
    r4 = any("planted unconfirmed value" in f for f in check(reg, rules + [planted], bought)[0])
    print(f"  positive control: PASS row with a ⚠️ value -> {'rejected (expected)' if r4 else 'accepted: CHECK BROKEN, FAIL'}"); pc_bad += not r4
    planted = ["GV14", "planted unaccepted deviation", "words", "Sensata drawing Rev 28-Apr-2022, p. 3", "we decided it's fine", "DEVIATION", ""]
    r6 = any("planted unaccepted deviation" in f for f in check(reg, rules + [planted], bought)[0])
    print(f"  positive control: DEVIATION without Chris's quote and issue -> {'rejected (expected)' if r6 else 'accepted: CHECK BROKEN, FAIL'}"); pc_bad += not r6
    planted = ["GV14", "planted bench no step", "not published (searched 2026-12-09)", "searched GV14 sheet 2026-12-09", "check by hand", "BENCH", ""]
    r7 = any("planted bench no step" in f for f in check(reg, rules + [planted], bought)[0])
    print(f"  positive control: BENCH without a README step -> {'rejected (expected)' if r7 else 'accepted: CHECK BROKEN, FAIL'}"); pc_bad += not r7
    planted = ["GV14", "planted bench bad step", "not published", "searched GV14 sheet 2026-12-09", "README step 99z", "BENCH", ""]
    r8 = any("planted bench bad step" in f for f in check(reg, rules + [planted], bought)[0])
    print(f"  positive control: BENCH naming a missing README step -> {'rejected (expected)' if r8 else 'accepted: CHECK BROKEN, FAIL'}"); pc_bad += not r8
    # parser controls (review M2): planted BOM text must come out as orphans, so the BOM reader can't silently drop a line
    bom_t = open(os.path.join(ROOT, "docs", "bom.md")).read() + "\n| P99a | planted suffixed line | 1 | 0 | 0 | x | x |\n| E1 | planted other-letter line | 1 | 0 | 0 | x | x |\n"
    hw_t = open(os.path.join(ROOT, "docs", "hardware-bom.md")).read().replace("### Fuses", "### Fuses\n| Z9 | ~~old part~~ planted new part | x | x | 1 | 1 | 1 | 1 | x |", 1)
    hw_t = hw_t.replace("### Fuses", "### Fuses\n| **S21** | planted bold ID | x | x | 1 | 1 | 1 | 1 | x |", 1)
    scs_t = open(os.path.join(HERE, "bom_v17.py")).read() + "\n# planted: 2 SO-M3-6 standoffs, 1 CLS-440-1\n"
    f5 = check(reg, rules, bought_lines(bom_t, hw_t, scs_t))[0]
    for tok, what in (("bom:P99a", "suffixed P-ID"), ("bom:E1", "non-P/B bom ID"), ("hw:Z9", "partly struck hardware line"), ("hw:S21", "bold hardware ID"),
                      ("scs:SO-M3-6", "SO- PEM number"), ("scs:CLS-440-1", "unified-thread PEM number")):
        r = any(tok in f for f in f5)
        print(f"  positive control: parser reads a {what} -> {'rejected as orphan (expected)' if r else 'missed: CHECK BROKEN, FAIL'}"); pc_bad += not r
    bad = len(fails) + pc_bad + (len(opens) if release else 0)
    print("maker rules:", "PASS" if not bad else f"FAIL ({len(fails)} failures, {pc_bad} broken controls" + (f", {len(opens)} OPEN at release)" if release else ")"),
          "" if release or not opens else f"[{len(opens)} OPEN: fail at --release]")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()

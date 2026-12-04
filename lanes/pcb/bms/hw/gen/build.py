#!/usr/bin/env python3
"""Build the BMS schematic: python3 build.py [--only 3,4] [--out DIR] [--no-render]

Sheets are the modules in SHEETS (order = page order). For each one, spec() fills a
SheetSpec and draw() lays it out. Nets are merged across sheets by name (PORTS and
RAILS are global, everything else is namespaced per sheet), then the whole design is:
  lint_spec -> write -> verify (KiCad netlist == spec) -> ERC -> text check -> PDF.
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common  # noqa: E402
from common import SheetSpec, RAILS, schlib  # noqa: E402

SHEETS = [
    "s02_connectors",
    "s03_power",
    "s04_cell_monitor",
    "s05_mcu",
    "s06_usb",
    "s07_shunt",
    "s08_contactor",
    "s09_precharge",
    "s10_charger_relay",
    "s11_inverter_remote",
    "s12_led_output",
    "s13_analog_sense",
]

PROJECT = "bms"
TITLE = "Claude battery pack BMS"
REV = "C1"


def load(names):
    mods, specs = [], []
    for n in names:
        try:
            m = importlib.import_module(n)
        except ModuleNotFoundError as e:
            if e.name == n:
                print(f"  (sheet {n} not written yet, skipped)")
                continue
            raise
        sh = SheetSpec(m)
        m.spec(sh)
        mods.append(m)
        specs.append(sh)
    return mods, specs


def merge(specs):
    parts, nets, nc = {}, {}, []
    for sh in specs:
        for ref, p in sh.parts.items():
            if ref in parts:
                raise ValueError(f"{ref} defined twice")
            parts[ref] = (p["lib_id"], p["value"], p["footprint"], "", p["mfr"], p["mpn"])
        for net, pins in sh.nets.items():
            nets.setdefault(sh.global_name(net), []).extend(pins)
        nc += sh.nc
    return parts, nets, nc


def port_report(specs):
    """Every port should appear on at least two sheets (else it is a dangling sheet pin)."""
    seen = {}
    for sh in specs:
        for p in sh.ports:
            seen.setdefault(p, []).append(sh.num)
            if p not in sh.nets:
                print(f"  WARNING sheet {sh.num}: port {p} has no pins on that sheet")
    lonely = {p: n for p, n in seen.items() if len(n) < 2}
    return lonely


def draw_root(d, mods, specs, sheets):
    """Root = block diagram: one sheet symbol per function; ports as sheet pins with a
    short stub and a net label (same-named labels join the sheets)."""
    root = d.root_sheet(title=f"1. {TITLE}: block diagram", paper="A3")
    links = []
    cols = [["s02_connectors"],
            ["s03_power", "s06_usb", "s04_cell_monitor", "s07_shunt", "s13_analog_sense"],
            ["s05_mcu"],
            ["s08_contactor", "s09_precharge", "s10_charger_relay", "s11_inverter_remote",
             "s12_led_output"]]
    byname = {m.__name__: (m, sh, s) for m, sh, s in zip(mods, specs, sheets)}
    x = 25.4
    for col in cols:
        y = 25.4
        colw = 0
        for name in col:
            if name not in byname:
                continue
            m, sh, s = byname[name]
            sides = getattr(m, "PORT_SIDES", {})
            left = [p for p, shp in sh.ports.items()
                    if sides.get(p, "left" if shp == "input" else "right") == "left"]
            right = [p for p in sh.ports if p not in left]
            rows = max(len(left), len(right), 1)
            h = schlib.snap(rows * 2.54 + 5.08)
            w = 45.72
            pins = []
            for i, p in enumerate(left):
                pins.append((p, "left", y + 2.54 * (i + 1), sh.ports[p]))
            for i, p in enumerate(right):
                pins.append((p, "right", y + 2.54 * (i + 1), sh.ports[p]))
            links.append((sh.num, s, x, y, w, h, pins))
            for p, side, py, _shape in pins:
                if side == "left":
                    root.wire((x, py), (x - 5.08, py))
                    root.label(p, x - 5.08, py, angle=180)
                else:
                    root.wire((x + w, py), (x + w + 5.08, py))
                    root.label(p, x + w + 5.08, py, angle=0)
            y = schlib.snap(y + h + 12.7)
            colw = max(colw, w)
        x = schlib.snap(x + colw + 76.2)
    # link in sheet-number order so PDF pages follow the sheet numbers
    for num, s, x_, y_, w_, h_, pins in sorted(links, key=lambda t: t[0]):
        d.link(s, x=x_, y=y_, w=w_, h=h_, pins=pins)
    # pack-voltage boundary around the coil drivers (sheets 8-10: X2 kick ~70 V, relay node <= 150 V)
    hv = [(x_, y_, w_, h_) for num, s, x_, y_, w_, h_, pins in links if num in (8, 9, 10)]
    if hv:
        x0 = min(a[0] for a in hv) - 33.02
        y0 = min(a[1] for a in hv) - 7.62
        x1 = max(a[0] + a[2] for a in hv) + 33.02
        y1 = max(a[1] + a[3] for a in hv) + 5.08
        root.box(schlib.snap(x0), schlib.snap(y0), schlib.snap(x1), schlib.snap(y1),
                 title="PACK VOLTAGE / COIL KICK (X2 ~70 V, relay node <= 150 V): 0.5 mm clearance class")
    root.note("Design documents (repo lanes/pcb/bms/design/): intent.md (requirements, signed off by Chris\n"
              "2026-11-29), decisions.md, parts/*.md (one audit per part, all calculations), gates/ (independent\n"
              "reviews: phase1, phase3-schematic-review.md). Generator: lanes/pcb/bms/hw/gen/ (netlist == spec).",
              25.4, 8.89, 1.27)
    return root


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="comma list of sheet numbers to build")
    ap.add_argument("--out", default=os.path.abspath(os.path.join(HERE, "..")))
    ap.add_argument("--no-render", action="store_true")
    args = ap.parse_args()

    names = SHEETS
    if args.only:
        want = {int(n) for n in args.only.split(",")}
        names = [n for n in SHEETS if int(n[1:3]) in want]
    out = args.out
    os.makedirs(out, exist_ok=True)
    pro = os.path.join(out, f"{PROJECT}.kicad_pro")
    if not os.path.exists(pro):
        json.dump({"meta": {"filename": f"{PROJECT}.kicad_pro", "version": 3}}, open(pro, "w"))
    d = schlib.Design(out, PROJECT, title=TITLE, rev=REV)
    common.DESIGN = d
    # project symbols (functional redraws) must exist before spec() and lint
    for n in names:
        try:
            m = importlib.import_module(n)
        except ModuleNotFoundError as e:
            if e.name == n:
                continue
            raise
        for sym_name, sides in getattr(m, "SYMBOLS", {}).items():
            d.functional_symbol(sym_name, nick="bms", **sides)

    mods, specs = load(names)
    parts, nets, nc = merge(specs)

    lonely = port_report(specs)
    if lonely and not args.only:
        print("  ports on one sheet only:", lonely)

    print("== lint")
    schlib.lint_spec(parts, nets, nc, lib=d.lib, quiet=False)

    sheets = []
    for m, sh in zip(mods, specs):
        fname = f"{m.__name__}.kicad_sch"
        s = d.sheet(fname, sh.title, paper=getattr(m, "PAPER", "A4"))
        m.draw(sh, s)
        sheets.append(s)
    draw_root(d, mods, specs, sheets)

    print("== write")
    d.write(force=True)
    print("== verify")
    ok = d.verify(nets, nc)
    print("== erc")
    d.erc()
    print("== text")
    d.check_text()
    if not args.no_render:
        rdir = os.path.join(out, "render")
        shutil.rmtree(rdir, ignore_errors=True)
        d.render(rdir)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

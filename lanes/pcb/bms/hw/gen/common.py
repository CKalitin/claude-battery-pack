"""Shared framework for the BMS schematic generator.

Each sheet is a module `sNN_<name>.py` that defines

    NUM   = NN                      # sheet number = designator hundreds (R301 on sheet 3)
    TITLE = "3. POWER"              # numbered title (Chris's HVC style)
    PORTS = {"BQ_REG1": "input", ...}   # nets that leave the sheet (hierarchical labels);
                                    # shape relative to this sheet: input/output/bidirectional/passive
    def spec(sh): ...               # parts + nets (sh is a SheetSpec)
    def draw(sh, s): ...            # geometry on schlib Sheet `s`, using sh's refs

Net naming rules
* Rails are power ports and global: RAILS below. Never a sheet port.
* A net listed in PORTS keeps its name everywhere (merged across sheets).
* Any other net is local: build.py namespaces it "<NUM>/<name>" when merging, so two
  sheets can both have a "GATE" net without being joined.

Part tuple: SheetSpec.part(prefix, lib_id, value, footprint, mpn, mfr, datasheet, **fields)
Designators are allocated per sheet from NUM*100+1 (R301, R302, C301 ...).
"""
from __future__ import annotations

import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SCHLIB_DIR = os.path.abspath(os.path.join(HERE, "../../../skills/pcb-design/scripts/vendor_diode663"))
sys.path.insert(0, SCHLIB_DIR)

import schlib  # noqa: E402
from schlib import snap  # noqa: E402,F401

# Global rails (KiCad power ports). +BATT = pack B+ at J3 (after the off-board 5 A ATM).
RAILS = {"+BATT", "+5V", "+3V3", "GND", "VBUS"}

DS = {  # datasheet URLs (from design/datasheets/sources.csv, plus a few generic ones)
}


def _load_ds():
    path = os.path.join(HERE, "../../design/datasheets/sources.csv")
    import csv
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            name = row["file"].rsplit(".", 1)[0]
            if row["source"].startswith("http"):
                DS[name] = row["source"]


_load_ds()


def ds(mpn):
    """Datasheet URL for an MPN if sources.csv has it, else ''."""
    return DS.get(mpn, "")


# ---------------------------------------------------------------------------
# Passives with real MPNs (PCBWay/NextPCB turnkey BOMs are MPN based)
# ---------------------------------------------------------------------------
FP_R = {"0402": "Resistor_SMD:R_0402_1005Metric", "0603": "Resistor_SMD:R_0603_1608Metric",
        "0805": "Resistor_SMD:R_0805_2012Metric", "1206": "Resistor_SMD:R_1206_3216Metric"}
FP_C = {"0402": "Capacitor_SMD:C_0402_1005Metric", "0603": "Capacitor_SMD:C_0603_1608Metric",
        "0805": "Capacitor_SMD:C_0805_2012Metric", "1206": "Capacitor_SMD:C_1206_3216Metric"}


def _yageo_code(value):
    """'33.2k' -> '33K2', '100' -> '100R', '1.8' -> '1R8', '2.2M' -> '2M2', '0' -> '0R'."""
    v = value.strip().replace("Ω", "").replace("R", "")
    mult = ""
    if v[-1] in "kKmM":
        mult, v = v[-1].upper(), v[:-1]
    if not mult:
        mult = "R"
    if "." in v:
        a, b = v.split(".")
        return f"{a}{mult}{b}"
    return f"{v}{mult}"


# Yageo RC0603 values DigiKey had none of (2026-11-30), same 1 % 0603 from a second maker. Minimum passive size 0603 (Chris 2026-11-30, B25).
R_ALT = {("100k", "0603"): ("CRCW0603100KFKEA", "Vishay Dale"), ("15k", "0603"): ("ERJ-3EKF1502V", "Panasonic")}


def r_mpn(value, size="0603", tol="F"):
    """Yageo RC-series thick film, 1 % (tol F) or 5 % (J, used for 0 Ω)."""
    code = _yageo_code(value)
    if value.strip() in ("0", "0R"):
        tol = "J"
    return f"RC{size}{tol}R-07{code}L"


# Capacitors used on this board: (value, voltage, dielectric, size) -> (MPN, manufacturer)
CAPS = {
    ("100n", "50V", "X7R", "0603"): ("CC0603KRX7R9BB104", "Yageo"),
    ("10n", "50V", "X7R", "0603"): ("CC0603KRX7R9BB103", "Yageo"),
    ("1n", "50V", "C0G", "0603"): ("GRM1885C1H102JA01D", "Murata"),
    ("47n", "50V", "X7R", "0603"): ("CC0603KRX7R9BB473", "Yageo"),
    ("1u", "25V", "X7R", "0603"): ("CC0603KRX7R8BB105", "Yageo"),
    ("2.2u", "25V", "X7R", "0603"): ("CC0603KRX7R8BB225", "Yageo"),  # ⚠️ check availability
    ("4.7u", "16V", "X7R", "0805"): ("CL21B475KOFNNNE", "Samsung"),
    ("4.7u", "50V", "X7R", "1206"): ("C3216X7R1H475K160AE", "TDK"),
    ("10u", "16V", "X7R", "0805"): ("CL21B106KOQNNNE", "Samsung"),  # ⚠️ check
    ("22u", "16V", "X7R", "1206"): ("GRM31CZ71C226ME15L", "Murata"),
}


class SheetSpec:
    def __init__(self, mod):
        self.mod = mod
        self.num = mod.NUM
        self.title = mod.TITLE
        self.ports = dict(getattr(mod, "PORTS", {}))
        self.parts = {}            # ref -> dict
        self.nets = defaultdict(list)
        self.nc = []
        self._count = defaultdict(int)
        self.notes = []

    # ---- designators ------------------------------------------------------
    def ref(self, prefix):
        self._count[prefix] += 1
        n = self._count[prefix]
        if n > 99:
            raise ValueError(f"sheet {self.num}: more than 99 {prefix} parts")
        return f"{prefix}{self.num * 100 + n}"

    # ---- parts ------------------------------------------------------------
    def part(self, prefix, lib_id, value, footprint, mpn="", mfr="", datasheet=None,
             dnp=False, **fields):
        ref = self.ref(prefix)
        if datasheet is None:
            datasheet = ds(mpn)
        self.parts[ref] = dict(lib_id=lib_id, value=value, footprint=footprint, mpn=mpn,
                               mfr=mfr, datasheet=datasheet, dnp=dnp, fields=fields)
        return ref

    def R(self, value, size="0603", mpn=None, mfr=None, note=None, **fields):
        """Resistor. value like '10k', '33.2k', '100', '2.2M'. Shown value gets the unit style
        KiCad readers expect ('10k', '100R')."""
        shown = value if value[-1] in "kKMR" else value + "R"
        if mpn is None:
            mpn, mfr = R_ALT.get((value, size)) or (r_mpn(value, size), "Yageo")
        return self.part("R", "Device:R", shown, FP_R[size], mpn, mfr or "", **fields)

    def C(self, value, voltage="50V", diel="X7R", size="0603", mpn=None, mfr=None, **fields):
        if mpn is None:
            key = (value, voltage, diel, size)
            if key not in CAPS:
                raise KeyError(f"no capacitor MPN for {key}; add it to common.CAPS")
            mpn, mfr = CAPS[key]
        shown = f"{value} {voltage}"
        return self.part("C", "Device:C", shown, FP_C[size], mpn, mfr or "",
                         Dielectric=diel, **fields)

    def TP(self, name):
        """Bring-up test pad (1.5 mm round SMD pad, no part to buy)."""
        return self.part("TP", "Connector:TestPoint", name, "TestPoint:TestPoint_Pad_D1.5mm",
                         "", "", datasheet="~", **{"Exclude from BOM": "yes"})

    # ---- nets ---------------------------------------------------------------
    def conn(self, net, *pins):
        """conn("GND", (ref, pin), ...). Pin = number string or int."""
        for ref, pin in pins:
            if ref not in self.parts:
                raise KeyError(f"sheet {self.num}: unknown ref {ref}")
            self.nets[net].append((ref, str(pin)))

    def nc_pins(self, ref, *pins):
        self.nc += [(ref, str(p)) for p in pins]

    def global_name(self, net):
        if net in RAILS or net in self.ports:
            return net
        return f"{self.num}/{net}"


def place(sh, s, ref, x, y, rot=0, mirror=None, unit=1):
    """Place a part from the sheet spec onto schlib sheet `s`."""
    p = sh.parts[ref]
    props = {"Footprint": p["footprint"], "Datasheet": p["datasheet"] or "~"}
    if p["mpn"]:
        props["MPN"] = p["mpn"]
    if p["mfr"]:
        props["Manufacturer"] = p["mfr"]
    in_bom = True
    for k, v in p["fields"].items():
        if k == "Exclude from BOM":
            in_bom = False
            continue
        props[k] = v
    s.place(ref, p["lib_id"], p["value"], snap(x), snap(y), rot, mirror, unit=unit,
            props=props, dnp=p["dnp"], in_bom=in_bom)
    return ref


def place_pin(sh, s, ref, pin, at, rot=0, mirror=None, unit=1):
    """Place `ref` so that its pin `pin` lands exactly on `at`."""
    place(sh, s, ref, 0, 0, rot, mirror, unit)
    px, py = s.pin(ref, pin)
    sym = [q for q in s.symbols if q["ref"] == ref and q["unit"] == unit][0]
    sym["x"], sym["y"] = round(at[0] - px, 4), round(at[1] - py, 4)
    s._pin_pts = s._fields = s._items = None
    return ref


# ---------------------------------------------------------------------------
# Geometry helpers (sheet coordinates, mm, Y down; keep everything on 2.54)
# ---------------------------------------------------------------------------
G = 2.54


def gnd(s, pt, drop=G):
    """Short wire straight down from pt, ending in a GND symbol."""
    x, y = pt
    end = (x, round(y + drop, 4))
    if drop:
        s.wire(pt, end)
    s.power("GND", *end)
    return end


def rail(s, pt, name, rise=G):
    """Short wire straight up from pt, ending in a supply port `name`."""
    x, y = pt
    end = (x, round(y - rise, 4))
    if rise:
        s.wire(pt, end)
    s.power(name, *end)
    return end


def down(sh, s, ref, top, to_gnd=True, gap=0.0):
    """Two-pin part hanging vertically with pin 1 at `top`; pin 2 to GND (default).
    Returns pin 2's position."""
    place_pin(sh, s, ref, 1, top)
    p2 = s.pin(ref, 2)
    if to_gnd:
        gnd(s, p2, gap if gap else 0)
    return p2


def series(sh, s, ref, a, flip=False):
    """Two-pin part drawn horizontally with pin 1 at `a` (pin 2 to the right);
    flip=True puts pin 2 at `a` and pin 1 to the right. Returns the far pin."""
    if not flip:
        place_pin(sh, s, ref, 1, a, rot=90)
        return s.pin(ref, 2)
    place_pin(sh, s, ref, 2, a, rot=270)
    return s.pin(ref, 1)


def at(pt, dx=0.0, dy=0.0):
    return (round(pt[0] + dx, 4), round(pt[1] + dy, 4))

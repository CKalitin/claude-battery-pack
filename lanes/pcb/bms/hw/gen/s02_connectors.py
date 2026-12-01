"""Sheet 2: CONNECTORS. Harness headers: Molex Mini-Fit Jr 5569 right-angle, TIN (mates tin crimps 39-00-0038; never mix gold and tin), with pegs
(Chris 2026-11-29: "mini fits for everything"); the sense flex stays an FPC. One connector per destination, each titled by what it connects to
(Chris's HVC style). Audit: design/parts/connectors.md; pin maps: intent.md §3.
J10 (USB-C) is drawn on sheet 6 with its protection."""
from common import G, at, place

NUM = 2
TITLE = "2. CONNECTORS"
PAPER = "A4"

PORTS = {
    "CELL0_TAP": "passive", "CELL1_TAP": "passive", "CELL2_TAP": "passive",
    "CELL3_TAP": "passive", "CELL4_TAP": "passive",
    "FLEX_NTC1": "passive", "FLEX_NTC2": "passive", "FLEX_NTC3": "passive",
    "FLEX_NTC4": "passive", "FLEX_NTC5": "passive",
    "SH_NSS_5V": "passive", "SH_SCK_5V": "passive", "SH_MOSI_5V": "passive",
    "SH_MISO_5V": "passive", "SH_OC_5V": "passive",
    "LOAD_P": "passive", "CHASSIS": "passive",
    "GV14_X2": "passive",
    "LED_5V_SW": "passive", "LED_DATA_5V": "passive",
    "CHG_RLY_X": "passive", "AC_SENSE": "passive",
    "INV_CN301_A": "passive", "INV_CN301_B": "passive",
    "BTN_IN": "passive",
}
# root block: the connector sheet's ports all face the board (right side)
PORT_SIDES = {p: "right" for p in PORTS}

MJ = "Connector_Molex:Molex_Mini-Fit_Jr_5569-{}_P4.20mm_Horizontal"
MF_DS = "https://www.molex.com/en-us/products/part-detail/{}"

# (title, MPN, symbol, footprint, [pin nets], current note)
CONNS = [
    ("SENSE FLEX (cell taps + NTCs)", "FH12-12S-0.5SH(55)", "Connector_Generic_MountingPin:Conn_01x12_MountingPin",
     "bms:Hirose_FH12-12S-0.5SH_1x12-1MP_P0.50mm_Horizontal_BlackMask",
     ["CELL4_TAP", "CELL3_TAP", "CELL2_TAP", "CELL1_TAP", "CELL0_TAP", "GND",
      "FLEX_NTC1", "FLEX_NTC2", "FLEX_NTC3", "FLEX_NTC4", "FLEX_NTC5", "GND"],
     "Taps descend so the only neighbour of GND is CELL0 (~0 V apart); NTCs sit between\n"
     "the two GND returns. Flex fusible necks protect adjacent-pin shorts. Contacts down.\n"
     "<= 0.5 A/contact, 20 mating cycles. MP (metal tabs) to GND."),
    ("TESLA SHUNT 1016792-00-C (Chris's 8-pin harness)", "0039300080", "Connector_Generic:Conn_02x04_Top_Bottom",
     MJ.format("08A2_2x04"),
     ["+5V", None, "SH_MISO_5V", "SH_SCK_5V", "GND", "SH_NSS_5V", "SH_MOSI_5V", "SH_OC_5V"],
     "Pin map: Chris 2026-11-30, plug's mating face, latch up (confirmed):\n"
     "latch row 5-8 = VSS NSS MOSI OC; row 1-4 = VDD, PIN8, MISO, SCK.\n"
     "Pin 2 = STM8 PC4, function unknown: left open. 5 V 30-50 mA (!)."),
    ("POWER TAPS (B+, LOAD+, GND node A)", "0039300060", "Connector_Generic:Conn_02x03_Top_Bottom",
     MJ.format("06A2_2x03"),
     [None, "BATT_IN", None, "LOAD_IN", None, "GND"],
     "Pin 2 B+: 6.5 A pk for 75 ms (GV14 pick-up + buck + relay), <= 1.8 A cont.\n"
     "Pin 4 LOAD+: <= 1.46 A for <= 0.5 s (precharge). 18 AWG <= 178 mm, unfused: the fuses are\n"
     "on this board (Chris 2026-12-01). F201 5 A T, F202 2 A T, Schurter SPT 5x20, 1500 A DC,\n"
     "in Keystone 3517 clips. Copper from pins 2 and 4 to the fuses is unfused: keep it short.\n"
     "Pin 6 = pack- at node A. B+ and GND share this plug so the board can't be live without\n"
     "its return. Swapped with J206 (live 1, 3, 5), every contact lands on an open cavity."),
    ("GV14 CONTACTOR COIL", "0039300020", "Connector_Generic:Conn_01x02",
     MJ.format("02A2_2x01"),
     ["+BATT", "GV14_X2"],
     "X1 (+, red) = B+; X2 (-, black) to the low-side FETs.\n"
     "5.2 A pk 75 ms (cold coil, 14.6 V), 0.23 A hold. X2 kicks to B+ + 55 V."),
    ("LED BOARD (front panel)", "0039300040", "Connector_Generic:Conn_02x02_Top_Bottom",
     MJ.format("04A2_2x02"),
     ["LED_5V_SW", "LED_DATA_5V", "GND", "GND"],
     "5 V switched by the eFuse: <= 2 A (10 W firmware cap), 2.58 A limit.\n"
     "Two GND pins: return current and a ground beside DATA."),
    ("CHARGER RELAY + AC PRESENT", "0039300060", "Connector_Generic:Conn_02x03_Top_Bottom",
     MJ.format("06A2_2x03"),
     ["+BATT", None, "CHG_RLY_X", None, "AC_SENSE", None],
     "Pins 2, 4, 6 open: a J203 power plug here lands on open cavities.\n"
     "Pin 1 coil 86 = B+, pin 3 coil 85 (0.16-0.20 A, kicks to ~150 V: spare pin 2 between).\n"
     "Pin 5 AC_SENSE: relay pin 30 side (behind the 30 A MRBF, no fuse: 100k + 100k on the board), uA. Pins 2, 4, 6 unused."),
    ("INVERTER REMOTE (NTS-400P CN301)", "0039300020", "Connector_Generic:Conn_01x02",
     MJ.format("02A2_2x01"),
     ["INV_CN301_A", "INV_CN301_B"],
     "Dry contact: short = inverter OFF. Levels unpublished (!) (bench)."),
    ("LID BUTTON", "0039300020", "Connector_Generic:Conn_01x02",
     MJ.format("02A2_2x01"),
     ["BTN_IN", "GND"],
     "Momentary to GND: wake (BQ TS2) / long press = off."),
]


FUSED = {"BATT_IN": ("5A T 5x20", "0001.2511", "+BATT"), "LOAD_IN": ("2A T 5x20", "0001.2507", "LOAD_P")}     # net at the connector -> fuse, net after it
FUSE_FP = "Fuse:Fuseholder_Clip-5x20mm_Keystone_3517_Inline_P23.11x6.76mm_D1.70mm_Horizontal"


def spec(sh):
    sh.fuses = {}
    for net, (val, mpn, after) in FUSED.items():
        f = sh.part("F", "Device:Fuse", val, FUSE_FP, mpn, "Schurter", datasheet="https://www.schurter.com/en/datasheet/typ_SPT_5x20.pdf",
                    Description="5x20 ceramic time-lag fuse in two Keystone 3517 clips", Clip="3517", ClipQty="2")
        sh.conn(net, (f, 1))
        sh.conn(after, (f, 2))
        sh.fuses[net] = (f, after)
    sh.conns = []
    for title, mpn, sym, fp, pins, note in CONNS:
        mfr = "Hirose" if mpn.startswith("FH12") else "Molex"
        ds = ("https://www.hirose.com/en/product/p/CL0586-0526-6-55" if mfr == "Hirose"
              else MF_DS.format(mpn))
        r = sh.part("J", sym, mpn, fp, mpn, mfr, datasheet=ds, Description=title)
        for i, net in enumerate(pins, 1):
            if net is None:
                sh.nc_pins(r, i)
            else:
                sh.conn(net, (r, i))
        if sym.endswith("MountingPin"):
            sh.conn("GND", (r, "MP"))          # FPC metal tabs to GND: ESD at the flex entry
        sh.conns.append((r, title, pins, note))
    sh.holes = []
    for i in range(4):
        pad = i == 0        # H201: chassis contact for the IMD
        h = sh.part("H", "Mechanical:MountingHole_Pad" if pad else "Mechanical:MountingHole", "M3",
                    "MountingHole:MountingHole_3.2mm_M3" + ("_Pad" if pad else ""),
                    "", "", datasheet="~", **{"Exclude from BOM": "yes"})
        if pad:
            sh.conn("CHASSIS", (h, 1))
        sh.holes.append(h)


def _fused(sh, s, ref, pin, net):
    """Connector pin -> fuse (pin 1 first) -> rail or hierarchical label, on one line."""
    f, after = sh.fuses[net]
    p = s.pin(ref, pin)
    dx, _dy = s.pin_dir(ref, pin)
    place(sh, s, f, p[0] + dx * 15.24, p[1], rot=90 if dx > 0 else 270)
    if abs(s.pin(f, 1)[0] - p[0]) > abs(s.pin(f, 2)[0] - p[0]):
        s.symbols[-1]["rot"] = 270 if dx > 0 else 90
    s.wire(p, s.pin(f, 1))
    if after == "+BATT":
        s.stub(f, 2, length=2.54, power=after)
    else:
        e = at(s.pin(f, 2), 7.62 * dx, 0)
        s.wire(s.pin(f, 2), e)
        s.hlabel(after, *e, angle=0 if dx > 0 else 180, shape="passive")


def _pin_out(s, ref, pin, net, length=10.16, stagger=False):
    """Wire from a (mirrored) connector pin to the right, ending in a rail port or a
    hierarchical label. stagger: a longer stub, so two adjacent rail symbols don't overlap."""
    p = s.pin(ref, pin)
    if net in ("+BATT", "+5V", "GND"):
        s.stub(ref, pin, length=7.62 if stagger else 2.54, power=net)
        return
    dx, _dy = s.pin_dir(ref, pin)
    end = at(p, length * dx, 0)
    s.wire(p, end)
    s.hlabel(net, *end, angle=0 if dx > 0 else 180, shape="passive")


def draw(sh, s):
    for k, (r, title, pins, note) in enumerate(sh.conns):
        ox = 50.8 + 152.4 * k        # own spot per block until arrange() (shared spots merge wires)
        with s.block(f"{r}: {title}"):
            place(sh, s, r, ox, 50.8, mirror="y")
            prev = None
            for i, net in enumerate(pins, 1):
                if net is None:
                    s.nc(r, i)
                    prev = None
                elif net in FUSED:
                    _fused(sh, s, r, i, net)
                    prev = None
                else:
                    stg = net == prev and net in ("+BATT", "+5V", "GND")
                    _pin_out(s, r, i, net, stagger=stg)
                    prev = None if stg else net
            if title.startswith("SENSE FLEX"):
                s.stub(r, "MP", length=2.54, power="GND")
            ys = [s.pin(r, i)[1] for i in range(1, len(pins) + 1)]
            s.note(note, ox - 17.78, max(ys) + (17.78 if title.startswith("SENSE FLEX") else 15.24 if title.startswith("POWER TAPS") else 10.16), 1.0)
    with s.block("MOUNTING: 4 x M3 on 45 mm posts (the board is the bridge over the inverter)"):
        for i, h in enumerate(sh.holes):
            place(sh, s, h, 1524 + 15.24 * i, 50.8)
            if i == 0:
                p = s.pin(h, 1)
                s.wire(p, at(p, 0, 5.08), at(p, -7.62, 5.08))
                s.hlabel("CHASSIS", *at(p, -7.62, 5.08), angle=180, shape="passive")
        s.note("H202-H204 unplated, no net: nylon posts on G10 deck 2. H201 is plated = CHASSIS:\n"
               "M3 ring lug (<= 7.5 mm) under its screw, 22 AWG lead to the rear-plate ring (IMD).\n"
               "CHASSIS >= 1 mm from B+ / LOAD+ copper.", 1518.92, 63.5, 1.0)
    s.arrange(relieve=False)
    s._relieved = True   # keep the label column aligned (relief staggers it)

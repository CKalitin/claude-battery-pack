"""Sheet 2: CONNECTORS. Harness headers: Molex Mini-Fit Jr 5569 right-angle, gold, with pegs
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
    "BTN_IN": "passive", "BOX_NTC": "passive",
}
# root block: the connector sheet's ports all face the board (right side)
PORT_SIDES = {p: "right" for p in PORTS}

MJ = "Connector_Molex:Molex_Mini-Fit_Jr_5569-{}_P4.20mm_Horizontal"
MF_DS = "https://www.molex.com/en-us/products/part-detail/{}"

# (title, MPN, symbol, footprint, [pin nets], current note)
CONNS = [
    ("SENSE FLEX (cell taps + NTCs)", "FH12-12S-0.5SH(55)", "Connector_Generic_MountingPin:Conn_01x12_MountingPin",
     "Connector_FFC-FPC:Hirose_FH12-12S-0.5SH_1x12-1MP_P0.50mm_Horizontal",
     ["CELL4_TAP", "CELL3_TAP", "CELL2_TAP", "CELL1_TAP", "CELL0_TAP", "GND",
      "FLEX_NTC1", "FLEX_NTC2", "FLEX_NTC3", "FLEX_NTC4", "FLEX_NTC5", "GND"],
     "Taps descend so the only neighbour of GND is CELL0 (~0 V apart); NTCs sit between\n"
     "the two GND returns. Flex fusible necks protect adjacent-pin shorts. Contacts down.\n"
     "<= 0.5 A/contact, 20 mating cycles. MP (metal tabs) not connected."),
    ("TESLA SHUNT 1016792-00-C (takes its pigtail directly)", "39-30-1102", "Connector_Generic:Conn_02x05_Top_Bottom",
     MJ.format("10A2_2x05"),
     ["+5V", None, "SH_MISO_5V", "SH_SCK_5V", "SH_OC_5V", "GND", "SH_NSS_5V", "SH_MOSI_5V", None, None],
     "Pin map = the shunt pigtail's (connectors.md 3a, tesla-shunt.md 3a): 1 VDD, 2 PC4 (unused),\n"
     "3 MISO, 4 SCK, 5 OC, 6 GND, 7 NSS, 8 MOSI, 9-10 empty. 5 V 30-50 mA ⚠️.\n"
     "⚠️ Pigtail housing is not catalog: test-fit before release (circuits 6-7, 9-10)."),
    ("POWER TAPS + CHASSIS (B+, LOAD+, node A, IMD ring lug)", "39-30-1042", "Connector_Generic:Conn_02x02_Top_Bottom",
     MJ.format("04A2_2x02"),
     ["+BATT", "LOAD_P", "GND", "CHASSIS"],
     "Pin 1 B+: 6.5 A pk for 75 ms (GV14 pick-up + buck + relay), <= 1.8 A cont.\n"
     "Pin 2 LOAD+: <= 1.46 A for <= 0.5 s (precharge). 18 AWG, 5 A / 2 A ATM off-board.\n"
     "Pin 3 = pack- at node A (cell side of the shunt). Pin 4: chassis, >= 1 mm from B+/LOAD+."),
    ("GV14 CONTACTOR COIL", "39-30-1022", "Connector_Generic:Conn_01x02",
     MJ.format("02A2_2x01"),
     ["+BATT", "GV14_X2"],
     "X1 (+, red) = B+; X2 (-, black) to the low-side FETs.\n"
     "5.2 A pk 75 ms (cold coil, 14.6 V), 0.23 A hold. X2 kicks to B+ + 55 V."),
    ("LED BOARD (front panel)", "39-30-1042", "Connector_Generic:Conn_02x02_Top_Bottom",
     MJ.format("04A2_2x02"),
     ["LED_5V_SW", "LED_DATA_5V", "GND", "GND"],
     "5 V switched by the eFuse: <= 2 A (10 W firmware cap), 2.58 A limit.\n"
     "Two GND pins: return current and a ground beside DATA."),
    ("CHARGER RELAY + AC PRESENT", "39-30-1042", "Connector_Generic:Conn_02x02_Top_Bottom",
     MJ.format("04A2_2x02"),
     ["+BATT", "CHG_RLY_X", "AC_SENSE", None],
     "Pin 1 coil 86 = B+, pin 2 coil 85 (0.16-0.20 A).\n"
     "Pin 3 AC_SENSE: charger output side, uA. Pin 4 unused."),
    ("INVERTER REMOTE (NTS-400P CN301)", "39-30-1022", "Connector_Generic:Conn_01x02",
     MJ.format("02A2_2x01"),
     ["INV_CN301_A", "INV_CN301_B"],
     "Dry contact: short = inverter OFF. Levels unpublished ⚠️ (bench)."),
    ("LID BUTTON", "39-30-1022", "Connector_Generic:Conn_01x02",
     MJ.format("02A2_2x01"),
     ["BTN_IN", "GND"],
     "Momentary to GND: wake (BQ TS2) / long press = off."),
    ("BOX-AIR NTC (NTCLE413E2103F102L)", "39-30-1022", "Connector_Generic:Conn_01x02",
     MJ.format("02A2_2x01"),
     ["BOX_NTC", "GND"],
     "10 k 3435 K bead on AWG30 leads."),
]


def spec(sh):
    sh.conns = []
    for title, mpn, sym, fp, pins, note in CONNS:
        mfr = "Hirose" if mpn.startswith("FH12") else "Molex"
        ds = ("https://www.hirose.com/en/product/p/CL0586-0526-6-55" if mfr == "Hirose"
              else MF_DS.format("00" + mpn.replace("-", "")))
        r = sh.part("J", sym, mpn, fp, mpn, mfr, datasheet=ds, Description=title)
        for i, net in enumerate(pins, 1):
            if net is None:
                sh.nc_pins(r, i)
            else:
                sh.conn(net, (r, i))
        if sym.endswith("MountingPin"):
            sh.nc_pins(r, "MP")
        sh.conns.append((r, title, pins, note))
    sh.holes = []
    for i in range(4):
        h = sh.part("H", "Mechanical:MountingHole", "M3", "MountingHole:MountingHole_3.2mm_M3",
                    "", "", datasheet="~", **{"Exclude from BOM": "yes"})
        sh.holes.append(h)


def _pin_out(s, ref, pin, net, length=10.16):
    """Wire from a (mirrored) connector pin to the right, ending in a rail port or a
    hierarchical label."""
    p = s.pin(ref, pin)
    if net in ("+BATT", "+5V", "GND"):
        s.stub(ref, pin, length=2.54, power=net)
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
            for i, net in enumerate(pins, 1):
                if net is None:
                    s.nc(r, i)
                else:
                    _pin_out(s, r, i, net)
            if title.startswith("SENSE FLEX"):
                s.nc(r, "MP")
            ys = [s.pin(r, i)[1] for i in range(1, len(pins) + 1)]
            s.note(note, ox - 17.78, max(ys) + 10.16, 1.0)
    with s.block("MOUNTING: 4 x M3, 5 mm from the edges, on 3 mm standoffs (G10 bridge)"):
        for i, h in enumerate(sh.holes):
            place(sh, s, h, 1524 + 15.24 * i, 50.8)
        s.note("Unplated, no net: the board floats on the G10 bridge; chassis is reached\n"
               "only through J3 pin 4 (IMD).", 1518.92, 60.96, 1.0)
    s.arrange(relieve=False)
    s._relieved = True   # keep the label column aligned (relief staggers it)

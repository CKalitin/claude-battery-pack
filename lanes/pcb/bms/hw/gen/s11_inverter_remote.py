"""Sheet 11: INVERTER REMOTE. KEMET EE2-5TNUH-L double-coil latching relay: pole A is the
dry contact on the NTS-400P CN301, pole B reads the state back. Two DMN61D8L-7 pulse
drivers. Audit: design/parts/inverter-remote.md; pins checked against KEMET R7002_EC2_EE2
(2026-07-15) p. 3 (bottom view) and p. 6 (EE2 land pattern)."""
from common import at, down, gnd, place, place_pin, rail
from s08_contactor import FLAG, done, para, table

NUM = 11
TITLE = "11. INVERTER REMOTE"
PAPER = "A4"
PORTS = {"INV_SET": "input", "INV_RESET": "input", "INV_STATE": "output",
         "INV_CN301_A": "passive", "INV_CN301_B": "passive"}


def spec(sh):
    k = sh.k = sh.part("K", "Relay:EE2-5TNUH", "EE2-5TNUH-L",
                       "Relay_SMD:Relay_DPDT_Kemet_EE2_NUH_DoubleCoil", "EE2-5TNUH-L",
                       "KEMET", Description="5 V double-coil latching DPDT, 178 R per coil")
    sh.ch = []
    for sig, coil_pin, net in (("INV_SET", 12, "SET_COIL"), ("INV_RESET", 7, "RST_COIL")):
        q = sh.part("Q", "Transistor_FET:DMN61D8LQ", "DMN61D8L-7",
                    "Package_TO_SOT_SMD:SOT-23", "DMN61D8L-7", "Diodes Inc.")
        r = sh.R("100k")
        sh.ch.append((sig, q, r, coil_pin))
        sh.conn(sig, (r, 1), (q, 1))
        sh.conn(net, (q, 3), (k, coil_pin))
        sh.conn("GND", (r, 2), (q, 2))
    sh.r_pu = sh.R("10k")
    sh.conn("+5V", (k, 1), (k, 6))
    sh.conn("INV_CN301_A", (k, 4))
    sh.conn("INV_CN301_B", (k, 5))
    sh.conn("GND", (k, 9))
    sh.conn("INV_STATE", (k, 8), (sh.r_pu, 2))
    sh.conn("+3V3", (sh.r_pu, 1))
    sh.nc_pins(k, 3, 10)


def draw(sh, s):
    k = sh.k
    with s.block("LATCHING RELAY: CN301 DRY CONTACT + STATE READBACK"):
        xk, yk = 127.0, 71.12
        place(sh, s, k, xk, yk, rot=270)
        s.nc(k, 3, 10)
        col = xk - 55.88
        for sig, q, r, coil_pin in sh.ch:
            cp = s.pin(k, coil_pin)
            yq = cp[1] + 10.16
            place_pin(sh, s, q, 3, (col, yq - 5.08))
            s.wire(s.pin(q, 3), (col, cp[1]), cp)
            gnd(s, s.pin(q, 2), 2.54)
            g = s.pin(q, 1)
            n = (g[0] - 7.62, g[1])
            down(sh, s, r, n)
            s.wire(g, n, at(n, -10.16, 0))
            s.hlabel(sig, *at(n, -10.16, 0), angle=180, shape="input")
        # coil supplies
        for pin in (1, 6):
            p = s.pin(k, pin)
            e = at(p, 7.62, 0)
            s.wire(p, e)
            rail(s, e, "+5V", 2.54)
        # pole A: the dry contact
        a = s.pin(k, 4)
        s.wire(a, at(a, -10.16, 0))
        s.hlabel("INV_CN301_A", *at(a, -10.16, 0), angle=180, shape="passive")
        b = s.pin(k, 5)
        s.wire(b, at(b, 15.24, 0))
        s.hlabel("INV_CN301_B", *at(b, 15.24, 0), angle=0, shape="passive")
        # pole B: readback
        c = s.pin(k, 9)
        s.wire(c, at(c, -5.08, 0))
        gnd(s, at(c, -5.08, 0), 2.54)
        st = s.pin(k, 8)
        n = at(st, 43.18, 0)
        end = at(n, 7.62, 0)
        s.wire(st, n, end)
        place_pin(sh, s, sh.r_pu, 2, at(n, 0, -2.54))
        s.wire(n, at(n, 0, -2.54))
        rail(s, s.pin(sh.r_pu, 1), "+3V3", 2.54)
        s.hlabel("INV_STATE", *end, angle=0, shape="output")

        para(s, xk + 22.86, yk - 22.86,
             "+5V: 28 mA per coil, pulsed (5 V buck only,\n"
             "not on USB power).")
        para(s, xk + 15.24, yk + 20.32,
             "CN301 (J7): pins shorted = inverter remote OFF,\n"
             "open = ON (MEAN WELL NTS-400P). Isolated dry\n"
             "contact, no holding current in either state.\n"
             "INV_STATE (GPIO39): LOW = set, HIGH = reset.\n"
             "10k: 0.33 mA wets the pole-B contact.")

        yt = yk + 40.64
        table(s, col - 25.4, yt,
              [("COMMAND", "CONTACT 4-5 (CN301)", "INVERTER", "INV_STATE"),
               ("pulse INV_SET", "closed", "OFF (0 mA)", "LOW"),
               ("pulse INV_RESET", "open", "ON (when it has DC)", "HIGH"),
               ("none / no firmware", "unchanged", "unchanged", "unchanged")],
              (33.02, 33.02, 33.02, 15.24))
        para(s, col - 25.4, yt + 11.43,
             "Pulse 20-50 ms from a hardware timer (> 10 ms). NEVER both coils together. Firmware sets\n"
             "the relay at every boot (transport shock may flip it) and checks INV_STATE after each pulse.\n"
             "Coil 4.81 V at a 4.90 V rail (within 5 %). Stuck-on GPIO: 140 mW, +18 K: harmless.\n"
             "NO FLYBACK DIODES: the windings are coupled, so the idle FET's body diode clamps the\n"
             "switched drain at ~11 V (<= 28 mA), below the DMN61D8L clamp. Gate resistor is inside the\n"
             "DMN61D8L (10k); the external 100k holds it off while the GPIO floats.\n"
             "Pins vs KEMET R7002 (2026-07-15) p.3 bottom view and p.6 land pattern: set 1(+) / 12(-),\n"
             "reset 6(+) / 7(-), COM 4 and 9, NO 5 and 8, NC 3 and 10 (reset position): symbol and\n"
             f"EE2_NUH_DoubleCoil footprint match. {FLAG} Bench: CN301 open voltage and short current.")
    done(s)

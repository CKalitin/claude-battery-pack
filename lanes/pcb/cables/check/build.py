"""Chris's drawing check (PCB-30): one page per cable (job, ends, what to look at, render), each followed by its sheet.
Text here; numbers are compared with the sheets' own text before building. Renders: main-battery's cad/render_harness17.py
on its model of 25 Dec, saved to check/fig. Run: ~/.venvs/cad/bin/python check/build.py"""
import os, re, subprocess, sys
from pypdf import PdfReader, PdfWriter
H = os.path.dirname(os.path.abspath(__file__)); SHEETS = os.path.join(H, "..", "all_cables.pdf")
OUT = os.path.join(H, "harness-drawing-check.pdf")
# id: (claim, job, rows (from, to, wire, mm), look at, renders)
C = {
"C02": ("C02 powers the BMS board from the pack",
 "Three separate wires leave the BMS board's J3 plug. Red powers the board, orange lets it charge the inverter's input gently before the contactor closes, and black is its ground.",
 [("J3 pin 2", "main fuse block (5191), M8 stud", "red 18 AWG, heat-rated", "162"), ("J3 pin 4", "inverter fuse stud (2151), M8", "orange 18 AWG", "150"), ("J3 pin 6", "battery side of the shunt, M8", "black 18 AWG", "380")],
 "Red and orange have no fuse until they reach the board, so they are short on purpose. The red one gets different wire and a bare ring because it sits on the hot main fuse. Are you happy with that?", ["C02_power_taps"]),
"C03": ("C03 gives the insulation monitor its earth",
 "One green/yellow wire from the BMS board to the metal case. The board uses it to notice if a pack wire ever touches the case.",
 [("BMS hole H201, M3", "rear plate nut, M3", "green/yellow 22 AWG", "140")],
 "It must go to hole H201, never to the J3 plug: a J3 pin would put pack voltage on the case.", ["C03_imd_chassis"]),
"C04": ("C04 switches the main contactor",
 "A twisted pair from the BMS board to the contactor's coil. It ends in bare wire because the contactor comes with its own leads.",
 [("J4 pin 1", "coil lead X1 (+)", "red 22 AWG", "130"), ("J4 pin 2", "coil lead X2 (−)", "black 22 AWG", "130")],
 "You join these two ends to the contactor's leads with solder sleeves. That joint is yours, not the supplier's.", ["C04_gv14_coil"]),
"C05": ("C05 switches the charger relay and senses the charger",
 "Two wires drive the relay's coil. The third tells the board that the charger has power.",
 [("J6 pin 1", "relay pin 86", "red 22 AWG", "140"), ("J6 pin 3", "relay pin 85", "blue 22 AWG", "170"), ("J6 pin 5", "relay pin 30, bare end", "white 22 AWG", "160")],
 "The white wire is crimped into the same push-on as C10. So C05 is only complete once C10 is made: either one supplier makes both, or you crimp that end.", ["C05_relay_coil"]),
"C06": ("C06 lets the board turn the inverter off",
 "Two wires to the inverter's remote on/off input. The board closes a switch across them to hold the inverter off.",
 [("J7 pin 1", "inverter CN301 pin 1", "white 22 AWG", "170"), ("J7 pin 2", "inverter CN301 pin 2", "brown 22 AWG", "170")],
 "It is a plain switch contact, so swapping the two wires does no harm.", ["C06_inverter_remote"]),
"C07": ("C07 is the button in the lid",
 "The pack's one button, wired to the BMS board. The supplier buys the button and solders the wires to it.",
 [("J8 pin 1", "button lug 1", "blue 22 AWG", "300"), ("J8 pin 2", "button lug 2", "black 22 AWG", "300")],
 "The button is an E-Switch PV1F240SS, 19 mm. Is it the one you want? The 300 mm includes 150 mm of slack so the lid can lift with the button still wired.", ["C07_lid_button"]),
"C08": ("C08 feeds the LED board",
 "5 V, data and two grounds from the BMS board to the LED board, pin 1 to pin 1.",
 [("J5 pin 1", "LED board J1 pin 1", "red 22 AWG, 5 V", "160"), ("J5 pin 2", "LED board J1 pin 2", "orange 22 AWG, data", "160"), ("J5 pins 3, 4", "LED board J1 pins 3, 4", "black 22 AWG, ground", "160")],
 "Both ends are the same plug with the same pin numbers, checked against the files of the boards you have. Orange labels mark both ends.", ["C08_led_link"]),
"C09": ("C09 plugs the rear fan into the inverter",
 "The fan's own two wires, cut short and fitted with a plug for the inverter's fan socket. The supplier buys the fan.",
 [("fan, red", "inverter CN100 pin 1", "red 26 AWG", "110"), ("fan, black", "inverter CN100 pin 2", "black 26 AWG", "110")],
 "The inverter runs this fan, not the BMS board. Pin 3 stays empty because this fan has no speed input. The fan is a SameSky CFM-8015CF-130-301, 80 mm.", ["C09_inverter_fan"]),
"C10": ("C10 carries the charger's 20 A to the relay",
 "The charger's positive output to the charger relay.",
 [("charger V+ screw terminal", "relay pin 30, push-on", "red 10 AWG", "130")],
 "**The one to look at hardest.** One push-on holds this wire and C05's thin white wire. Its maker doesn't list that pair, and gives no current rating for the push-on. The sheet asks for two test crimps, pulled apart first, and a heat check at the first charge.", ["C10_charger_pos_relay"]),
"C11": ("C11 carries the charger's 20 A from the relay to its fuse",
 "The longest heavy wire: from the relay, along the inverter, to the charger fuse stud.",
 [("relay pin 87, push-on", "charger fuse stud (2151), M8", "red 10 AWG", "390")],
 "Same kind of push-on as C10, but with one wire in it. Look at the path: it crosses the pack next to the inverter.", ["C11b_stud_end"]),
"C12": ("C12 is the charger's negative",
 "The charger's negative output to the shunt, so the board measures the charging current.",
 [("charger V− screw terminal", "load side of the shunt, M8", "black 10 AWG", "280")],
 "It must land on the load side of the shunt. On the battery side, charging would not be counted.", ["C12_charger_neg"]),
"C13": ("C13 feeds the inverter's positive with two wires",
 "The inverter has two red contacts, each with its own 40 A fuse inside. Each gets its own wire: 41 A in total.",
 [("inverter red contact, lower", "inverter fuse stud (2151), M8", "red 10 AWG", "340"), ("inverter red contact, upper", "same stud", "red 10 AWG", "280")],
 "**Not settled:** the Anderson contact's maker lists wire with finer strands than ours. Both suppliers were asked. The sheet allows a finer wire, and asks for a test crimp.", ["C13_inverter_pos"]),
"C14": ("C14 is the inverter's negative, also two wires",
 "The same as C13 for the two black contacts. The wires land in two places because two heavy rings don't fit together at the shunt.",
 [("inverter black contact, lower", "load side of the shunt, M8", "black 10 AWG", "170"), ("inverter black contact, upper", "negative busbar, M4 screw", "black 10 AWG", "290")],
 "Same strand question as C13. Both ends must be on the load side of the shunt, and they are.", ["C14_inverter_neg"]),
"C15": ("C15 brings 120 V in, from the lid to the charger",
 "From the power inlet in the lid to a right-angle plug on the charger.",
 [("inlet L", "charger plug L", "black 18 AWG", "350"), ("inlet N", "charger plug N", "white 18 AWG", "350"), ("lid earth stud, M4", "charger plug earth", "green/yellow 18 AWG", "460")],
 "Mains. Black is live, white is neutral. On this drawing \"C13\" is the type of the charger's plug, not cable C13. The earth wire is longest on purpose, so it is the last to pull tight. L and N include 150 mm of slack for lifting the lid.", ["C15_mains_in"]),
"C16": ("C16 brings 120 V out, from the inverter to the lid outlet",
 "From the inverter's AC socket to the outlet in the lid.",
 [("inverter CN500 pin 6", "outlet L", "black 18 AWG", "280"), ("inverter CN500 pin 4", "outlet N", "white 18 AWG", "280"), ("inverter CN500 pin 1", "outlet earth", "green/yellow 18 AWG", "300")],
 "Mains. As drawn, the supplier leaves three bare ends and you solder them to the outlet. If you buy C17 too, the supplier solders and tests the outlet.", ["C16_mains_out"]),
"C17": ("C17 ties all the metal to earth",
 "Six separate green/yellow wires, so a fault to the case trips the breaker.",
 [("lid earth stud", "front plate stud", "18 AWG", "400"), ("lid earth stud", "outlet earth lug", "18 AWG", "130"), ("lid earth stud", "inlet earth lug", "18 AWG", "130"), ("side wall, front", "front plate stud", "18 AWG", "125"), ("two side walls, rear", "rear plate nuts", "18 AWG", "120 each")],
 "Every metal panel should have a path to earth: lid, front plate, rear plate and both side walls. One side wall has one earth wire and the other has two, so both are covered.", ["C17a_pe_bonds_front", "C17b_pe_bonds_rear"]),
}

def main():
    rd = PdfReader(SHEETS); sheet = {}
    for p in rd.pages:
        t = p.extract_text(); sheet[re.search(r"\b(C\d\d)\b", t).group(1)] = (p, t)
    assert list(sheet) == list(C), (list(sheet), list(C))
    for k, v in C.items():
        for r in v[2]:
            n = r[3].split()[0]
            assert re.search(rf"\b{n} (\+10/-0|-0/\+5)", sheet[k][1]), (k, "length not on the sheet", n)
    md = [open(os.path.join(H, "intro.md")).read()]
    for k, (claim, job, rows, look, figs) in C.items():
        w = 5.2 if len(figs) == 1 else 3.4
        md.append('\n<div style="break-before:page"></div>\n\n## ' + claim + "\n\n" + job + "\n\n| From | To | Wire | Length, mm |\n|---|---|---|---|\n"
                  + "\n".join("| " + " | ".join(r) + " |" for r in rows) + "\n\n**Look at:** " + look + "\n\n"
                  + " ".join(f"![](fig/{f}.jpg)" for f in figs) + "\n")
    open(os.path.join(H, "harness-drawing-check.md"), "w").write("\n".join(md))
    tmp = os.path.join(H, "_t.pdf")
    subprocess.run(["md2pdf", tmp, os.path.join(H, "harness-drawing-check.md")], check=True)
    g = PdfReader(tmp); w = PdfWriter(); cur = None
    for p in g.pages:                                       # a cable's own pages, then its sheet
        t = re.sub(r"\s", "", p.extract_text())
        k = next((k for k in C if re.sub(r"\s", "", C[k][0])[:12] in t[:60]), None)
        if k:
            if cur: w.add_page(sheet[cur][0])
            cur = k; w.add_page(p); w.add_outline_item(title=C[k][0], page_number=len(w.pages) - 1); print(k, len(w.pages))
        else:
            w.add_page(p)
    w.add_page(sheet[cur][0])
    w.write(OUT); os.remove(tmp); print(OUT, len(w.pages))
main()

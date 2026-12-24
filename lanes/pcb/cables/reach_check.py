"""Which BMS header can each cable's plug physically reach, once its far end is fixed? Straight line, so 'no' is certain and 'yes' only means possible.
Ends from the pack model (cad/harness17_paths.json, mm, pack coordinates); lengths are the rev AH sheet lengths. Run: python reach_check.py"""
import json, math, os
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../cad/harness17_paths.json")))
def pts(n):
    v = P[n]
    while isinstance(v, dict): v = v.get("path") or v.get("pts") or v.get("points") or v[[k for k in v if isinstance(v[k], list)][0]]
    return v
E = lambda n, i: pts(n)[i]
HDR = dict(J202=E("w_h1_shunt", -1), J203=E("w_h2_gnd", -1), J204=E("w_h3_coil", -1), J205=E("w_h4_led", 0), J206=E("w_h5_acsense_a", 0), J207=E("w_h3_cn301", 0), J208=E("w_h4_btn", -1))
TOL = 15        # cutting tolerance + crimp and plug depth; generous on purpose
FAR = {"C01 to the shunt": (E("w_h1_shunt", 0), 170), "C02 red B+ on 5191": (E("w_h2_bplus_a", 0), 162), "C02 orange LOAD+ on 2151": (E("w_h2_load_a", 0), 150),
       "C02 black GND on node A": (E("w_h2_gnd", 0), 380), "C04 with GV14 leads cut to 175": (E("w_h3_coil", 0), 130 + 175), "C05 red on relay 86": (E("w_h3_relay_86", -1), 140),
       "C05 blue on relay 85": (E("w_h3_relay_85", -1), 170), "C05 white on relay 30": (E("w_h5_acsense_a", -1), 160), "C06 on CN301": (E("w_h3_cn301", -1), 170), "C08 on the LED board": (E("w_h4_led", -1), 160)}
if __name__ == "__main__":
    for k, (p, l) in FAR.items():
        d = {h: round(math.dist(p, q)) for h, q in HDR.items()}
        print(f"{k:32s} {l:4d} mm  reaches {', '.join(h for h in d if d[h] <= l + TOL):40s} {d}")
    s = {"5191 stud": E("w_h2_bplus_a", 0), "2151 inverter stud": E("w_h2_load_a", 0), "node A": E("w_h2_gnd", 0)}
    print("From J203 to each C02 ring place:", {k: round(math.dist(HDR["J203"], v)) for k, v in s.items()})

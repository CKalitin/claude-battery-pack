#!/usr/bin/env python3
"""5 V buck U301 = TI TPS62933DRLR (rev C1, PCB-23). Every value in parts/buck-5v.md §C1 comes from here.
Source: TI SLUSEA4D (Jun 2021, rev Aug 2022); section / equation / table cited per line.
Run: python3 buck_5v_tps62933.py"""
E96 = [1.00,1.02,1.05,1.07,1.10,1.13,1.15,1.18,1.21,1.24,1.27,1.30,1.33,1.37,1.40,1.43,1.47,1.50,1.54,1.58,1.62,1.65,1.69,1.74,
       1.78,1.82,1.87,1.91,1.96,2.00,2.05,2.10,2.15,2.21,2.26,2.32,2.37,2.43,2.49,2.55,2.61,2.67,2.74,2.80,2.87,2.94,3.01,3.09,
       3.16,3.24,3.32,3.40,3.48,3.57,3.65,3.74,3.83,3.92,4.02,4.12,4.22,4.32,4.42,4.53,4.64,4.75,4.87,4.99,5.11,5.23,5.36,5.49,
       5.62,5.76,5.90,6.04,6.19,6.34,6.49,6.65,6.81,6.98,7.15,7.32,7.50,7.68,7.87,8.06,8.25,8.45,8.66,8.87,9.09,9.31,9.53,9.76]
p = print
# ---- inputs -------------------------------------------------------------------------------
VIN_MIN, VIN_NOM, VIN_MAX, VIN_CLAMP = 10.0, 12.8, 14.6, 24.4   # intent §2; SMAJ15A clamp (input-protection.md)
VOUT, IOUT_RATED, IOUT_PEAK, IOUT_TYP = 5.0, 3.0, 2.45, 1.2      # buck-5v.md R4 and load budget
F_SW = 1.2e6          # RT tied to GND: 1000/1200/1350 kHz min/typ/max (§8.5 OSCILLATOR, Table 9-1)
F_MIN, F_MAX = 1.0e6, 1.35e6
L = 3.3e-6            # Bourns SRP5030TA-3R3M (kept from rev C): ±20 %, Isat 8 A (-20 %), DCR max 38 mΩ, Irms 5 A
L_TOL = 0.20
I_HS_LIM_MAX = 5.8    # §8.5 IHS_LIMIT max
I_LS_LIM_MIN = 2.9    # §8.5 ILS_LIMIT (valley) min
T_ON_MIN, T_OFF_MIN = 70e-9, 140e-9   # §8.5 typ
VREF_MIN, VREF_TYP, VREF_MAX = 0.784, 0.800, 0.816   # §8.5 VFB, TJ -40..150 °C
I_FB = 0.15e-6        # §8.5 IFB max
CIN_EFF = 2 * 3.3e-6  # 2 × TDK C3216X7R1H475K160AE at 14.6 V (TDK DC-bias curve, as rev C buck-5v.md §5)
COUT_EFF = 2 * 14e-6  # 2 × Murata GRM31CZ71C226ME15L at 5 V (≈ -27..-36 %, Murata char. data) ⚠️ by eye
C_SS = 47e-9          # existing BOM value CC0603KRX7R9BB473; min 6.8 nF (pin table)
I_SS_MIN, I_SS_TYP, I_SS_MAX = 4.5e-6, 5.5e-6, 6.5e-6  # §8.5 ISS
EN_RISE_MAX, EN_FALL_MIN = 1.28, 1.10   # §8.5
I_EN_PU = 0.7e-6 + 1.4e-6               # Ip + Ih (worst: both), §8.5
R_EN_SER, R_EN_PD, V_REG1 = 10e3, 100e3, 3.3  # REG1 -> 10k -> EN, 100k EN -> GND (rev C, kept)
EN_ABS_MAX, EN_REC_MAX = 6.0, 5.5       # §8.1, §8.3
RDS_HS, RDS_LS = 0.076, 0.032           # §8.5 typ at 25 °C
RDS_HOT = 1.4                           # ⚠️ assumed ×1.4 at TJ 100 °C (no curve read)
T_SW_EDGE = 10e-9                       # ⚠️ assumed rise+fall for switching loss (TI gives none)
TH_EVM, TH_JEDEC = 60.2, 112.2          # §8.4 RθJA EVM (2-layer 2 oz) / JEDEC
T_AMB = 60.0                            # board air in the closed pack (rev C buck-5v.md §5)

# ---- frequency / duty limits (§9.3.9 Eq 7, 8) -----------------------------------------------
dmin = VOUT / VIN_CLAMP; dmax = VOUT / VIN_MIN
p(f"D range {dmin:.3f}..{dmax:.3f}; tON at {VIN_CLAMP} V, {F_MAX/1e3:.0f} kHz = {dmin/F_MAX*1e9:.0f} ns (min {T_ON_MIN*1e9:.0f} ns) -> {'OK' if dmin/F_MAX > T_ON_MIN else 'FOLDBACK'}")
p(f"tOFF at {VIN_MIN} V = {(1-dmax)/F_MAX*1e9:.0f} ns (min {T_OFF_MIN*1e9:.0f} ns) -> {'OK' if (1-dmax)/F_MAX > T_OFF_MIN else 'FOLDBACK'}")
# ---- FB divider (Eq 14, Table 10-2: 52.5k/10k for 5 V) --------------------------------------
best = []
for rb in (10.0,):
    for dec in (10, 100):
        for e in E96:
            rt = e * dec
            v = VREF_TYP * (1 + rt / rb); best.append((abs(v - VOUT), rt, rb, v))
best.sort(); _, R_TOP, R_BOT, v = best[0]
R_TOP *= 1e3; R_BOT *= 1e3
vlo = VREF_MIN * (1 + R_TOP * 0.99 / (R_BOT * 1.01)) - I_FB * R_TOP
vhi = VREF_MAX * (1 + R_TOP * 1.01 / (R_BOT * 0.99)) + I_FB * R_TOP
p(f"FB: R_top {R_TOP/1e3:.1f}k, R_bot {R_BOT/1e3:.1f}k -> {v:.3f} V nominal; worst {vlo:.3f}..{vhi:.3f} V (req 4.7..5.3, R5) -> {'OK' if 4.7<=vlo and vhi<=5.3 else 'FAIL'}")
p(f"   divider draw while on: {VOUT/(R_TOP+R_BOT)*1e6:.0f} uA (off in sleep: buck disabled, +5V at 0 V)")
# ---- inductor (Eq 15, 17, 18) ---------------------------------------------------------------
def ripple(vin, l=L, f=F_SW): return VOUT * (vin - VOUT) / (vin * l * f)
for vin in (VIN_MIN, VIN_NOM, VIN_MAX, VIN_CLAMP):
    p(f"dIL at {vin:5.1f} V: {ripple(vin):.2f} A p-p (K = {ripple(vin)/IOUT_RATED:.2f}; TI 0.2-0.6, 0.4 best)")
worst = ripple(VIN_CLAMP, L * (1 - L_TOL), F_MIN)
p(f"dIL worst (24.4 V, L -20 %, f 1.0 MHz): {worst:.2f} A")
ipk = IOUT_RATED + ripple(VIN_MAX) / 2
irms = (IOUT_RATED**2 + ripple(VIN_MAX)**2 / 12) ** 0.5
p(f"IL_PEAK at 3 A, 14.6 V: {ipk:.2f} A; IL_RMS {irms:.2f} A (L Irms 5 A)")
p(f"Isat 8 A x 0.8 = 6.4 A >= IHS_LIMIT max {I_HS_LIM_MAX} A -> {'OK' if 6.4 >= I_HS_LIM_MAX else 'FAIL'} (§10.2.2.7)")
p(f"Subharmonic floor: dIL min {ripple(VIN_MIN, L*(1+L_TOL), F_MAX):.2f} A >= 10 % of 3 A = 0.30 A -> {'OK' if ripple(VIN_MIN, L*(1+L_TOL), F_MAX) >= 0.3 else 'FAIL'}")
p(f"Max DC out before valley limit (ILS min {I_LS_LIM_MIN} A): {I_LS_LIM_MIN + ripple(VIN_MIN)/2:.2f} A at 10 V (need 3.0)")
p(f"Table 10-2 (5 V, 1200 kHz): L 3.3 uH typ, COUT eff 20 uF typ / 10 uF min -> ours {COUT_EFF*1e6:.0f} uF")
# ---- output ripple (Eq 19, 20) and transient (Eq 21) ---------------------------------------
dv = ripple(VIN_MAX) / (8 * F_SW * COUT_EFF)
p(f"VOUT ripple (C part) at 14.6 V: {dv*1e3:.1f} mV")
D = VOUT / VIN_NOM; K = ripple(VIN_NOM) / IOUT_RATED; dI = 1.5; dV = 0.25
cmin = dI / (F_SW * dV * K) * ((1 - D) * (1 + K) + K**2 / 12 * (2 - D))
p(f"Eq 21: COUT >= {cmin*1e6:.1f} uF for 1.5 A step, 250 mV -> ours {COUT_EFF*1e6:.0f} uF {'OK' if COUT_EFF>=cmin else 'FAIL'}")
# ---- input (Eq 22, 23) ----------------------------------------------------------------------
icin = IOUT_RATED * (VOUT / VIN_MIN * (VIN_MIN - VOUT) / VIN_MIN) ** 0.5
dvin = IOUT_RATED * 0.25 / (CIN_EFF * F_SW)
p(f"CIN RMS {icin:.2f} A (2 x 1206 share); VIN ripple {dvin*1e3:.0f} mV at 3 A (TI example 222 mV)")
# ---- soft start (Eq 6) ----------------------------------------------------------------------
p(f"tSS = {C_SS*VREF_TYP/I_SS_MAX*1e3:.1f}..{C_SS*VREF_TYP/I_SS_MIN*1e3:.1f} ms (47 nF; >= 6.8 nF required)")
iinrush = COUT_EFF * VOUT / (C_SS * VREF_TYP / I_SS_MAX)
p(f"   COUT charge current {iinrush*1e3:.0f} mA during SS")
# ---- EN -------------------------------------------------------------------------------------
v_on = V_REG1 * R_EN_PD / (R_EN_SER + R_EN_PD) + I_EN_PU * (R_EN_SER * R_EN_PD / (R_EN_SER + R_EN_PD))
v_off = I_EN_PU * R_EN_PD     # REG1 off: ~10 MΩ to VSS in SHUTDOWN (bq76952 §12.3.2) -> pull-down alone
p(f"EN on {v_on:.2f} V (>{EN_RISE_MAX} V, <= rec {EN_REC_MAX} V, abs {EN_ABS_MAX} V) -> {'OK' if EN_RISE_MAX < v_on <= EN_REC_MAX else 'FAIL'}")
p(f"EN off {v_off*1e3:.0f} mV with Ip+Ih worst {I_EN_PU*1e6:.1f} uA (< {EN_FALL_MIN} V) -> {'OK' if v_off < EN_FALL_MIN else 'FAIL'}")
p(f"   EN abs max if REG1 failed to its 5 V max setting: {5.0*R_EN_PD/(R_EN_SER+R_EN_PD):.2f} V < {EN_ABS_MAX} V")
# ---- losses / thermal (review M1: the first model, 10 ns edges and x1.4 RDS, gave 0.87 W at 3 A and was low) ---
# TI measured efficiency, SLUSEA4D Fig 8-19 (3.3 V out, 1.2 MHz, 12 V in, 3 A): ~89.5 % -> ~1.16 W total incl. inductor.
# RDS(on) at TJ ~125 C from Fig 8-3/8-4: HS ~110 mΩ, LS ~42 mΩ. 5 V out from 14.6 V: conduction + switching/gate.
HS_HOT, LS_HOT = 0.110, 0.042
K_SW = 0.6 / (14.6 * 3.0)        # switching+gate share fitted to ~0.6 W at 14.6 V / 3 A (reviewer's reading of Fig 8-19) ⚠️
def loss(i, vin):
    d = VOUT / vin
    return i**2 * (d * HS_HOT + (1 - d) * LS_HOT) + K_SW * vin * i
for name, i in (("rated", IOUT_RATED), ("LED cap", IOUT_PEAK), ("typical", IOUT_TYP)):
    pw = loss(i, VIN_MAX)
    p(f"{name:8s} {i:.2f} A at 14.6 V: IC {pw:.2f} W; TJ {T_AMB+pw*TH_EVM:.0f} C (EVM 60.2, 2-layer 2 oz) .. {T_AMB+pw*TH_JEDEC:.0f} C (JEDEC 112.2, pessimistic); limit 150, TSD 165")
p("   -> 3 A continuous at 60 C board air is NOT shown (B38): bench case temperature at 2.5 A and 3 A in the closed box.")
p("   board copper (rev C1 after review): pin 4 full pour + 3 GND vias, pin-1 island + 1 GND via, 0.3 mm GND link under the body, 2 +BATT vias at C301")
# ---- whole +5V rail capacitance and load step (review m4, m5) ------------------------------------------
C_RAIL = COUT_EFF + 14e-6        # + C1202 22 µF 1206 at the LED eFuse input, ~14 µF at 5 V
dv_step = dI / (F_SW * C_RAIL * K) * ((1 - D) * (1 + K) + K**2 / 12 * (2 - D))
p(f"+5V rail eff C ~{C_RAIL*1e6:.0f} uF (2x TI typical 20 uF: start-up and loop to be bench-checked ⚠️); 1.5 A step dip ~{dv_step*1e3:.0f} mV (Eq 21 inverted)")
p(f"   worst DC low {vlo:.3f} V - {dv_step*1e3:.0f} mV = {vlo-dv_step:.3f} V vs 4.7 V shunt minimum ({'OK' if vlo-dv_step>=4.7 else 'MARGINAL'}); real steps are the LED PWM ramp (slow) ⚠️")
# ---- sleep ----------------------------------------------------------------------------------
p("Sleep: ISHDN 2 uA typ, no max (§8.5); Fig 8-2 reads ~2.2-2.35 uA at 25 C (review N). Rev C part LMR604305: 0.7 typ / 1 max.")
p(f"   board typ budget 4.6 uA (rev C) -> {4.6-0.7+2.0:.1f}-{4.6-0.7+2.35:.1f} uA typ with TPS62933 (intent §4 <= 10 uA typ)")
p(f"   sum of 25 C maxima 10.6 uA (rev C) -> {10.6-1.0:.1f} uA + TPS62933 (no max given) ⚠️ bench-measure")

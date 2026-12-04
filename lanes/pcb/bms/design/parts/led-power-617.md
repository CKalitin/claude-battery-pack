# LED power for 617 pixels: where the 5 V for the front board comes from (study, 2026-12-04)

**Pick: option 2, a dedicated 5 A buck on the LED board (Diodes AP64500SP-13, SO-8EP, leaded), fed with switched, current-limited B+ by a TPS27S100A high-side switch on the BMS in place of the 5 V eFuse U1201.** It keeps today's per-LED brightness (2× the light, 4.0 A at the 10 W-equivalent level), delivers a regulated 5.0 V at the pixels instead of ≈ 4.5 V, halves the harness current, keeps J5/C08 a 2×2 Mini-Fit, takes the LED load off U301 (closes the open thermal MAJOR on the 3 A buck) and adds ≤ 0.5 µA typ to sleep. Status: study only; no board edited. ⚠️ Independent review below (§10).

## 0. Decision for tonight: does BMS rev C1 (in the NextPCB cart) have to change?
**Yes, if the LEDs are to keep today's per-LED brightness.** C1 as built gives the LED board ≤ 2.0 A (firmware cap) through a 4 A-max eFuse (U1201) and a thermally limited 3 A buck (U301); 617 px at today's brightness need 4.0 A. Firmware-only (option 3) means 0.41× brightness at peak and 0.28× typical.

| | Option 1: bigger buck on the BMS | Option 2: buck on the LED board |
|---|---|---|
| BMS change | U301 block (5 A buck + 10 mm inductor), U1201 → 2 eFuses or a QFN eFuse, J5 2×2 → 2×3 | U1201 (5 V eFuse) → TPS27S100A B+ switch (same function, B+ instead of 5 V); data buffer moves to the LED board |
| Harness C08 | 2×3, re-quote | unchanged 2×2 |
| Volts at pixels at 4 A | ≈ 4.5 V nom, 4.3 V worst (SK6805 spec min 4.5 V ✗) | 5.0 V ✓ |
| Fixes U301 thermal MAJOR | yes (replaced) | yes (U301 left with 0.45 A) |
| Δ parts | ≈ USD 3-4 | ≈ USD 4 + LED back-side assembly |
| BMS re-upload | ≈ Dec 7 | ≈ Dec 6 |

**BMS-unchanged variant of option 2:** keep C1 as is, use J5's switched 5 V only as the enable for the LED-board buck, and bring B+ to the LED board on a separate fused lead from the pack. Saves the BMS respin but adds a harness lead and a fuse outside the BMS (Chris B34: "I don't want anything on the wire") and is main-battery's routing ⚠️ not studied. Not recommended unless the BMS order can't wait a day.

Chris (MB-34, 2026-12-04): "Decision: Yes" to 617 LEDs; "If we need more power, we need a slight redesign of the BMS board, which is ok if we're doing it to get the buck anyway."

## 1. Requirements
| # | Requirement | From |
|---|---|---|
| R1 | 617 pixels at **no less than today's per-LED light**: today 309 px, 10 W cap = 1.69 A of light (5.47 mA/px), 5 W typical = 0.69 A (2.23 mA/px) | team lead; led.md "Firmware cap" |
| R2 | → light 3.38 A (10 W-equivalent level) / 1.38 A (typical) + idle 617 × 1 mA = 0.62 A → **LED load 4.0 A peak, 2.0 A typical** at 5 V | SK6805-EC20 spec A2 p. 10: IDD 1 mA typ; 5 mA per colour |
| R3 | Pixel supply: SK6805 §8 (absolute maximum) VDD 3.7-5.5 V, so **5.5 V is an abs max**; §10 electrical table tested at 4.5-5.5 V (a test condition, not a hard minimum) | SK6805-EC20 spec A2 §8, §10 (review M1, m8) |
| R4 | A short on the LED cable or board must not drop the BMS +5V (ESP32, BQ shunt, Tesla shunt 4.7 V min) | led-link.md R3; tesla-shunt.md §3 |
| R5 | Board sleep ≤ 10 µA typ (today 5.9-6.2 µA typ) | intent §4; buck-5v.md §C1.5 |
| R6 | TJ < 150 °C at continuous load in 60 °C air, with margin; LED board ≤ 70 °C TA (SK6805 table range) | team lead; SK6805 §10 |
| R7 | Hand-solderable (leaded) where the swap is easy; LCSC/NextPCB stock ≤ 7 days | Chris 2026-12-03/04 (PCB-23) |
| R8 | B+ tap fuse F201 (Schurter SPT 5 A T) not overloaded; GV14 pick-up 3.9 A / 75 ms rides on top | decisions B34; gv14-driver.md |
| R9 | Power-up: pixels may light before the first frame (Inolux lit blue at power-up; ⚠️ SK6805 behaviour not stated) → **617 × 6 mA = 3.7 A** at rail-up must not trip the supply | led.md |

## 2. Load and energy numbers (all options)
| Case | LED light [A] | LED idle [A] | LED total [A] | LED [W] at 5 V | per-LED light vs today |
|---|---|---|---|---|---|
| Today 309 px, 10 W cap | 1.69 | 0.31 | 2.00 | 10.0 | 1.00 |
| Today 309 px, 5 W typ | 0.69 | 0.31 | 1.00 | 5.0 | 1.00 |
| 617 px, same per-LED, peak | 3.38 | 0.62 | **4.00** | **20.0** | 1.00 |
| 617 px, same per-LED, typical | 1.38 | 0.62 | **2.00** | **10.0** | 1.00 |
| 617 px on today's supply (option 3), peak (2.0 A cap) | 1.38 | 0.62 | 2.00 | 10.0 | **0.41** |
| 617 px on today's supply, typical (1.0 A) | 0.38 | 0.62 | 1.00 | 5.0 | **0.28** |
| 617 px, rail on, all black | 0 | 0.62 | 0.62 | 3.1 | — |

Pack energy (2.69 kWh, 4S2P LF105; logic ≈ 1.0 W typ / 2.25 W peak at 5 V; buck η ≈ 0.90 at load, ⚠️ from curves, not measured):
| Case | From pack [W] | Wh per hour | % of pack per hour | Pack-days on LEDs alone |
|---|---|---|---|---|
| Today typ (5 W) | ≈ 6.7 | 6.7 | 0.25 % | 17 |
| Today peak (10 W) | ≈ 13.6 | 13.6 | 0.51 % | 8 |
| 617 px typ (10 W), options 1/2 | ≈ 12.3 | 12.3 | 0.46 % | 9 |
| 617 px peak (20 W), options 1/2 | ≈ 25.5 | 25.5 | 0.95 % | 4.4 |
| 617 px black, rail on | ≈ 4.6 | 4.6 | 0.17 % | 24 |
| Option 3 typ / peak | ≈ 6.7 / 13.6 | | 0.25 / 0.51 % | |

Consequence: the LED rail must be switched off when the display is dark (pixel idle 3.1 W alone is ≈ 83 Wh/day; ≈ 110 Wh/day with the logic). The pack-days column includes the logic load. Firmware owner ⚠️.

## 3. Candidates
### 3.1 Option 1: bigger 5 V buck on the BMS (single +5V rail, 5 A)
- U301 TPS62933 (3 A) → **AP64500SP-13** (5 A sync, SO-8EP) with a ≈ 4.7 µH ≥ 7 A inductor, comp network; total +5V load 4.45 A peak.
- eFuse: TPS259530 tops out at 4 A (SLVSE57C p. 1 "Current Range: 0.5 A to 4 A"); 4.0 A LED needs ILIM min ≥ 4.0 → nominal ≥ 4.33 A: **out of range**. Either two TPS259530 channels (2 A each, one per half of the board, which pairs with two data lines) or a 5-6 A eFuse (TPS25947/TPS25982: QFN, ✗ R7).
- J5/C08: 4.0 A on one 22 AWG Mini-Fit circuit ⚠️ (Molex PS-5556 derating chart not read; repo uses ≈ 7.5 A only for 18 AWG) → 2 × 5 V pins → **2×3 (0039300060) both ends, C08 re-released**.
- LED GND fuse F1 (Bel 0680H5000, 5 A): 4.0 A = 80 % continuous; Bel's 100-200 % band rule makes 5 A marginal → **0680H7000** ⚠️ stock not checked.
- **Drop to the pixels at 4.0 A** (one eFuse): rail 4.98 V − eFuse 47 mΩ (0.19 V) − cable 160 mm 22 AWG, one 5 V and two GND wires (12.7 mΩ, 0.05 V) − 4 Mini-Fit contacts ⚠️ ≈ 30 mΩ (0.12 V) − F1 26 mΩ cold (0.10 V) = **≈ 4.52 V at J1 nominal, ≈ 4.3 V worst (4.795 V rail corner)**, then board copper. **Below the SK6805 4.5 V table minimum (R3 ✗)** at peak; ✓ at typical (2 A: ≈ 4.75 V).
- Thermal (BMS, 60 °C air): AP64500 conduction at 4.45 A, hot RDS (45/20 mΩ ×1.4, DS41979 Fig 9): 19.8 A² × (0.42 × 63 + 0.58 × 28 mΩ) = 0.85 W + switching 0.5 × 14.6 × 4.45 × 10 ns × 500 kHz ≈ 0.16 W → **≈ 1.0 W, TJ ≈ 105 °C** at θJA 45 °C/W (DS41979 p. 6, maker's board) ⚠️; the BMS has less copper round U301 than a maker board (review pcb23 M1 found the same for the SOT-583).
- Sleep: AP64500 ISHDN 1 µA typ / 3 µA max (DS41979 p. 7) vs TPS62933 2 µA typ / no max: **board ≈ 4.9-5.2 µA typ** (better), max-sum gains a 3 µA term.

### 3.2 Option 2 (pick): LED buck on the LED board, switched B+ from the BMS
- **BMS:** U1201 TPS259530 (5 V eFuse, WSON) → **TPS27S100APWPR** (40 V, 4 A, 80 mΩ high-side switch, HTSSOP-14 leaded, adjustable ILIM, FLT open drain; SLVSE42B) from +BATT (after F201) to J5.1. LED_EN (GPIO45, strap pull-down) → EN (500 k internal pull-down, VIH 2 V); LED_FLT (GPIO39) ← FLT. **DIAG_EN tied to EN** (DIAG_EN low makes FLT high-Z, SLVSE42B Table 2; review M2); FLT 10 kΩ pull-up to 3.3 V; 10-15 kΩ series R on EN and FLT (SLVSE42B §8.2.2). Firmware ignores FLT for ≈ 1 ms after enable: inrush into the buck's input caps hits ILIM (review m4).
- **ILIM:** R = 1.233 V × 2000 / I (Eq 2/4) → **768 Ω 1 % → 3.21 A**, ±15 % (≥ 1.6 A, 25-150 °C; ±18 % below 25 °C) → 2.63-3.79 A. LED buck input at peak: 20 W / 0.90 / 10.0 V = **2.22 A** (1.71 A at 13 V) ; with the switch (0.166 Ω) and cable drop the buck sees ≈ 9.5 V → 2.34 A → **≈ 12 % margin** at the worst corner, 10 V cold ⚠️ tight (review m1): firmware holds the 20 W level only above 11 V or derates (cheap); or 698 Ω → 3.53 A (min 2.89 A at < 25 °C) with F201 then at ≈ 4.8 A worst in a short (review m2).
- **Short on the cable or LED board:** TPS27S100 limits to ≤ 3.79 A, thermal-swings (limit falls to 50 % in TSD, p. 7), FLT → firmware drops EN. B+ sees ≤ 3.79 + 0.65 A = 4.4 A for ms: F201 5 A T holds; **+5V for the logic is untouched (R4 ✓, better than today: the fault is on another rail)**.
- **Loss:** 2.22² × 0.166 Ω (max, 150 °C) = 0.82 W worst; ≈ 0.69 W at ≈ 140 mΩ (100 °C, interpolated) → TJ ≈ **90 °C** (RθJA 41-42.7 JEDEC, SLVSE42B §6.4; ⚠️ BMS copper is not JEDEC, as pcb23 M1).
- **Sleep:** I(off) 2 µA max / ≈ 0.5 µA typ ("< 0.5 µA", p. 1) + output leakage 0.5 µA max (25 °C): **board ≈ 6.4-6.7 µA typ ✓ R5**; max-sum +2.5 µA (25 °C) ⚠️ bench.
- **J5 / C08 stay 2×2 Mini-Fit:** 1 LED_BATT_SW (≤ 2.22 A, ✓ 22 AWG), 2 DATA1, 3 DATA2 (or GND), 4 GND. Harness unchanged in parts; with DATA2 on pin 3 one wire changes meaning and colour (re-release C08 drawing only).
- **Data buffer moves to the LED board:** today SN74LV1T34 sits on the BMS, powered by the switched LED 5 V (led-link §5). With no switched 5 V on the BMS, put the LV1T34 (one per data line) on the LED board, powered by the LED buck output: input tolerates 3.3 V with VCC = 0 (VI abs 7 V, Ioff), so the unpowered LED board can't be back-fed. The BMS sends 3.3 V ESP32 data through its 100 Ω + TSD05C ESD; cable 160 mm, 800 kHz ✓. **On the LED board: 820 Ω at each LV1T34 input + pull-down** (a raised LED GND at 14.6 V must stay ≤ 15-20 mA into the input clamp, as R1 today, fuse.md; review M3).
- **LED board (REV C, 4 layers, 160 × 264.9 mm):** AP64500SP-13 + **Bourns SRP1038A-4R7M** (4.7 µH, DCR 15/15.5 mΩ typ/max, Irms 10 A, Isat 17 A ≥ IPEAK max 9.2 A, 10.0 × 10.0 × 3.8 mm; Bourns SRP1038A REV. 08/21 ✓; DigiKey USD 1.08; LCSC stock ⚠️ not found by the search API) + CIN 2 × 10 µF 50 V 1206 + 100 nF + COUT 3 × 22 µF 10 V + Rc/Cc comp + RT + FB divider + BST: **≈ 12 parts, ≈ 25 × 18 mm**. (SRP7050TA-4R7M: 30.8 mΩ max ✗ DCR.) Front side has a 3.0 mm diffuser gap and no free area between 617 pixels; **back side has 7 mm** (intent "Heights") → place on the back near J1 (y −72.96, z ≈ 287). Second-side assembly at NextPCB (fee ⚠️ not quoted) or Chris hand-solders it (leaded SO-8EP: the exposed pad needs hot air or a through-via from the front ⚠️).
- **Regulation:** 5.0 V ±2 % at the buck (FB 0.8 V ±1 % + 1 % R) → R3 ✓; plane drop to the far pixel at 4 A ⚠️ needs a led_drop run on REV C.
- Buck sizing: 500 kHz (RT 200 k, DS41979 p. 6), 14.6 V → 5 V: L = 5 × 9.6 / (14.6 × 1.6 A × 0.5 MHz) = 4.1 µH → 4.7 µH, ΔIL 1.40 A, peak 4.70 A at 4 A; tON at 14.6 V (24.4 V clamp) 0.68 µs (0.41 µs) ≫ 100 ns ✓; VIN abs 42 V vs TVS 24.4 V ✓ (the BMS SMAJ15A clamps J5.1 too: it is on +BATT).
- **Thermal (LED board, 60 °C air):** at 4.0 A, 12 V: 16 × (0.42 × 63 + 0.58 × 28 mΩ) = 0.68 W + switching ≈ 0.13 W → **≈ 0.8 W, TJ ≈ 96 °C** (θJA 45) ✓; inductor ≈ 0.24 W at 15 mΩ. Spreads into a 4-layer board that already carries 20 W of LEDs.
- **Power-up flash (R9):** 3.7 A < AP64500 5 A ✓; input 3.7 × 5 / 0.9 / 10 = 2.06 A < ILIM min 2.63 A ✓.
- **Risk (new, review M1):** a shorted high-side FET, or an open FB top resistor (output → VIN; the AP64500 OVP works through FB and won't see it), puts B+ (≤ 14.6 V) on 617 pixels (abs max 5.5 V). A TVS (SMBJ5.0A, ≥ 6.4 V) does **not** protect them; the TPS259530's 5.7 V OVP in option 1 doesn't fully either. **Required:** a ≈ 5.4 V comparator pulling the AP64500 EN low (covers FB/control faults) plus an SCR crowbar on LED 5 V that drives the TPS27S100 into current limit → FLT → EN off (covers a shorted FET) ⚠️ to design. Bring-up: first power from a current-limited 5.4 V bench supply on the LED rail to prove the FB divider.
- **Input stability (review m5):** the buck is a constant-power load behind a current limit: set AP64500 EN/UVLO divider to ≈ 8 V and add bulk/damping capacitance at the buck input (cable L vs ceramics) ⚠️.
- **B+ on the front board:** LED_BATT_SW copper (14.6 V) now sits on the front panel next to metal standoffs. It is switched (dead in sleep), current-limited by TPS27S100 and fused by F201. Keep ≥ 1 mm to GND and the standoff keep-outs as for GND_IN ⚠️ main-battery to accept.

### 3.3 Option 3: firmware only (617 px on today's supply)
- No hardware change. Per-LED light **0.41× at the 10 W cap, 0.28× at 5 W typical** (idle eats 0.62 A of the 2.0 A).
- U301 thermal MAJOR (pcb23 M1) stays: 2.45 A peak load continuous is not shown safe; the firmware 5 W default stays.
- **Power-up:** 617 × 6 mA = 3.7 A at rail-up **> eFuse 2.39-2.78 A** → U1201 latches off at every enable if SK6805 lights at power-up like the Inolux ⚠️ unknown; firmware can't send black before VDD is up. Would need a bench check or ILIM to 4 A (> U301 limit).
- Sleep, cost, schedule: unchanged.

### 3.4 Variants considered and dropped
| Variant | Why dropped |
|---|---|
| 2a: B+ always live to the LED board, buck EN through the cable | AP64500 ISHDN 1 typ / 3 max µA from B+ in sleep and an extra pin; live B+ on the front panel in sleep |
| 1b: keep U301 3 A for logic, add a second 5 A buck for LEDs on the BMS | BMS 160 × 65 board is full (B26), adds an inductor and ≈ 12 parts there; still 4 A through J5 and the ≈ 4.5 V drop problem |
| Two TPS259530 + 5 A BMS buck | fixes the eFuse range only; drop and connector problems remain |
| 5 A non-synchronous leaded bucks: LMR14050 (SNVSAA6B, 1/3 µA), TPS54540/TPS54560B (SLVSBX7B/SLVSF00, 2.25/4.5 µA), RT6365 (DS6365-02), TPS5450, TPS54531 | external Schottky: ≈ 0.45 V × 4 A × 0.6 ≈ 1.1 W extra in the diode at 5 V out; more parts |
| LMR33640 (sync, 4 A, SOIC-8-EP) | 4 A < 4.45 A (option 1) and no margin for option 2 |
| SY8205 (Silergy, sync 5 A, SOIC-8-EP) | datasheet quality (same reason SY8303 lost in buck-5v.md §C1.2) |
| TPS56637, LM73605, LMR51450, TPS54620, MP9943 | QFN/WSON ✗ R7 |
| TPS1H100-Q1 (switch) | LCSC stock 1 |
| P-FET + fuse (DMP4065S) as the B+ switch | no current limit: a cable short is cleared only by F201, which takes the BMS down with it |

### 3.5 Option D: 617 LEDs, ≤ 50 % lit (rev C1 as built + LED_IMON firmware cap, 2026-12-04)
No supply change: rev C1's eFuse U1201 (2.58 A, min 2.39 A) and buck U301 stay; firmware keeps the frame at ≤ 50 % of pixels lit and caps the current it reads on `LED_IMON` (GPIO5, led-link.md §4a).
| Quantity | Value | Working |
|---|---|---|
| Light, typical | 0.69 A | today's 5 W typical light (309 px × 2.23 mA), now spread over ≤ 309 of 617 px |
| Pixel idle | 0.62 A | 617 × 1 mA (SK6805 IDD typ) |
| BMS logic | 0.45 A | on +5V before the eFuse |
| **U301 load, typical** | **1.76 A** | 0.69 + 0.62 + 0.45 (eFuse carries 1.31 A of it) |
| Burst ceiling (hardware) | eFuse min **2.39 A** LED current | light ≤ 2.39 − 0.62 = 1.77 A before it can current-limit |
| **Firmware cap, continuous** | **1.3 A on LED_IMON** | = typical LED load (0.69 + 0.62); U301 1.75 A |
| **Firmware cap, bursts** | **1.9 A on LED_IMON** | a reading 10 % low (G_IMON 249 µA/A at 1 A) is ≤ 2.11 A real < 2.39 A ✓; U301 2.35 A |
| Per-LED light, bursts | **0.76× today's peak** | (1.9 − 0.62) A / 308.5 px = 4.15 mA vs 5.47 mA (10 W cap today) |
| Per-LED light, typical | 1.00× today's typical | 0.69 A / 308.5 px = 2.24 mA |
| U301 loss and TJ at 1.76 A, 60 °C air | **≈ 0.53 W, TJ ≈ 92-120 °C** (EVM 60.2 … JEDEC 112.2 °C/W) | P = 0.156 + 0.1205 × I² fitted through the review points 0.33 W at 1.2 A and 0.88 W at 2.45 A (buck-5v.md §C1, pcb23-c1-buck-review M1); linear interpolation gives 95-125 °C ✓ < 150 °C |
| U301 in a burst (2.35 A) | ≈ 0.82 W, TJ ≈ 109-152 °C at steady state ⚠️ | bursts must stay short (seconds) until the bench case-temperature test |

- What it gives up: 0.76× per-LED light at peak (option 2 keeps 1.0×); bursts only.
- Still open from §3.3: the power-up flash (617 × 6 mA = 3.7 A > 2.39 A) would latch U1201 off at every enable if SK6805 lights at power-up ⚠️ bench; firmware retries (toggle LED_EN).
- LED_IMON has τ ≈ 1 ms: firmware averages it; the eFuse remains the fast protection.

## 4. Comparison
| | Option 1: 5 A buck on BMS | **Option 2: buck on LED board** | Option 3: firmware only |
|---|---|---|---|
| Per-LED light vs today | 1.0× (supply allows) | **1.0×** | 0.41× peak / 0.28× typ |
| Voltage at pixels, 4 A | ≈ 4.52 V nom, ≈ 4.3 V worst ✗ R3 | **5.0 V ±2 %** ✓ | ≈ 4.7 V (2 A) |
| Hot part, TJ at 60 °C | AP64500 ≈ 105 °C (BMS copper ⚠️) | AP64500 ≈ 96 °C; TPS27S100 ≈ 84 °C | U301 113-159 °C at 2.45 A (open MAJOR) |
| U301 (3 A buck) load | replaced | ≤ 0.45 A: M1 closed | 2.45 A peak |
| J5 / C08 current | 4.0 A at 5 V: 2×3 both ends ⚠️ | **2.22 A at B+**, 2×2 kept (one data line) | 2.0 A |
| LED GND fuse F1 | 5 A → 7 A | 5 A kept (≤ 2.2 A) | 5 A |
| B+ / F201 at 10 V, peak | ≈ 2.9 A (57 %) | ≈ 2.9 A (57 %) | ≈ 1.75 A |
| Sleep, typ | ≈ 4.9-5.2 µA | ≈ 6.4-6.7 µA | 5.9-6.2 µA |
| Cable short | eFuse(s) | TPS27S100 3.2 A, logic rail untouched | eFuse |
| Buck HS-FET short or open FB | eFuse OVP 5.7 V (above the 5.5 V abs max: partial) | needs comparator + SCR crowbar (≈ 6 parts) ⚠️ | eFuse OVP (partial) |
| Parts cost per set, Δ (LCSC/DigiKey qty 1, 2026-12-04) | ≈ +USD 3-4 (AP64500 1.20, L ≈ 1, 2nd eFuse ≈ 1, 2×3 headers) + C08 re-quote | ≈ +USD 4 (TPS27S100A 1.98 − TPS259530; AP64500 1.20, L ≈ 1, caps 0.5, LV1T34 ×2 0.3) + LED 2nd-side assembly fee ⚠️ | 0 |
| BMS change | U301 block redone (+ inductor 7 × 7), eFuse ×2 or QFN, J5 2×3, copper | U1201 block swapped (WSON → HTSSOP-14), buffer removed, J5 nets | none |
| LED REV C change | J1 2×3, F1 7 A | buck block on the back, 1-2 buffers, J1 nets | none |
| Time to reviewed upload ⚠️ estimate | BMS ≈ Dec 7, LED with REV C | **BMS rev C2 ≈ Dec 6** (1 day + review), LED REV C + ≈ 1 day (≈ Dec 7-8) | now (C1 in cart) |

## 5. Second data line
| Item | Value |
|---|---|
| Frame time | 617 × 24 bit × 1.25 µs = 18.5 ms (+ 80 µs reset) → 54 fps; two chains 9.3 ms → 108 fps |
| Fault isolation | one dead pixel blanks everything after it (led.md); two chains halve the worst case |
| GPIO | spare GPIO5, 40, 42 (esp32-pinmap.md; 3 is a strap). **GPIO42** (MTMS, no ROM print, glitch-free at power-up per DS v2.2 Table 2-2). RMT: S3 has 4 TX channels; LED_DATA + PRE_PUMP use 2 |
| Pins | 2×2 with DATA2 leaves **one GND pin** for the 2.2 A return and the data reference: a backed-out contact raises LED GND into the data inputs (review M4). So DATA2 needs **2×3 Mini-Fit (0039300060) both ends: 1 B+_SW, 2 DATA1, 3 DATA2, 4-5 GND, 6 spare**, and a C08 re-quote |
| Parts | + 1 LV1T34 on the LED board, + 100 Ω and a TSD05C on the BMS |
| Verdict | **Optional, not tonight's decision**: worth it only with a 2×3 J5/J1 and a C08 re-quote; otherwise keep 2×2 with one data line and two GND pins. Cost: one GPIO, one buffer, the connector change; the gain is 2× frame rate and half the blast radius of a dead pixel. Splitting the chain on the LED board is one net change (pixel 309 DIN from DATA2 instead of DOUT 308) ⚠️ pcb-led-618 to confirm |

## 6. Path taken
- Started from the team lead's question (MB-34): 617 px at today's brightness = 2× light.
- Option 1 looked simplest (one bigger buck). Numbers killed it: the eFuse range ends at 4 A, the harness needs a 2×3, the LED GND fuse goes to 7 A, and 4 A at 5 V over 160 mm, an eFuse and a GND fuse leaves ≈ 4.5 V at the pixels, under SK6805's 4.5 V table minimum.
- Option 2 moves regulation to the load: current through J5 halves, the 5 V tolerance chain disappears, and U301's open thermal MAJOR closes by itself.
- Leaded 5 A synchronous bucks are rare: AP64500 is the only one found (search limited to the list in §3.4 ⚠️; AP64500QSP-13 is a second source) with a maker datasheet of full quality and stock; LMR14050/TPS5454x/RT6365 are non-synchronous.

## 7. Sources (✓ read, ⚠️ not read or estimated)
| Value | Source |
|---|---|
| AP64500: 3.8-40 V (abs 42/45 V 400 ms), 5 A, 45/20 mΩ, ISHDN 1/3 µA, IPEAK 6.8-9.2 A, θJA 45, TSD 160 | Diodes DS41979 Rev. 5-2 (2024) ✓ |
| TPS27S100: 40 V (48 V < 400 ms), 80/100 mΩ (166 at 150 °C), I(off) 2 µA max 25 °C, ILIM Eq 2, ±15/18 %, RθJA 41-42.7, EN 500 k pull-down | TI SLVSE42B (Sep 2019) ✓ |
| TPS259530 range 0.5-4 A | TI SLVSE57C ✓ |
| LMR14050 ISHDN 1/3 µA, async | TI SNVSAA6B (Dec 2024) ✓ |
| TPS54540 / TPS54560B 2.25/4.5 µA, async | TI SLVSBX7B, SLVSF00 ✓ |
| LMR33640 4 A sync | TI datasheet ✓ (title page) |
| RT6365 5 A async 2.25 µA | Richtek DS6365-02 (Mar 2020) ✓ |
| SK6805-EC20 VDD 3.7-5.5 / table 4.5-5.5 V, IDD 1 mA, 5 mA | OPSCO spec A2 (2021-01-20) ✓ |
| Stock/price: AP64500SP-13 LCSC C2070920 660 pcs USD 1.20; TPS27S100APWPR C2879389 611 pcs USD 1.98 (B: C2680365, 1,970); LMR14050SDDAR C155484 8,126; RT6365GSP C3024482 13,271 | jlcsearch API 2026-12-04 ✓; DigiKey API: AP64500SP-13, TPS27S100APWPR active, priced ✓ |
| Mini-Fit Jr 22 AWG current | ⚠️ Molex PS-5556 not read |
| Buck efficiencies | ⚠️ computed from RDS(on), not from a measured curve at 14.6 → 5 V |
| NextPCB second-side assembly fee | ⚠️ not quoted |

## 8. Traps found
- The eFuse's 4 A range ceiling is easy to miss when scaling "just the buck".
- At 5 V, the drop chain (eFuse, cable, contacts, GND fuse) eats ≈ 10 % at 4 A; SK6805 is specified only from 4.5 V.
- Power-up flash: 617 × 6 mA = 3.7 A exceeds today's eFuse limit. Any option must survive rail-up before the first frame.
- Leaded "5 A" bucks are mostly non-synchronous: check for an external diode before comparing efficiency.

## 9. Open items
- ⚠️ LED-buck inductor SRP1038A-4R7M: confirm LCSC/NextPCB stock or a second source (Würth 74439346047: 7.4 A, 13 mΩ, USD 4.05).
- ⚠️ Overvoltage protection of the pixels against a shorted LED-buck FET (crowbar TVS or IMON check).
- ⚠️ ILIM 768 Ω margin at 10 V cold (18 %): firmware derate below 11 V, or 698 Ω.
- ⚠️ NextPCB second-side assembly fee vs hand-soldering the buck block.
- ⚠️ LED board heat: 20 W peak over 160 × 265 mm is ≈ 2× today's flux; LED TA limit 70 °C. 10 W typical continuous, 20 W in bursts until measured.
- ⚠️ SK6805 power-up state (lit or dark) — bench, first board.
- ⚠️ main-battery: accept switched B+ copper on the front board.

## 10. Review
Fresh reviewer pcb-led-power-review (2026-12-04): **0 BLOCKER, 4 MAJOR, 8 MINOR**; option 2 over option 1 confirmed; load, ILIM, inductor, AP64500 loss/TJ, option 1 drop, energy re-derived and correct. All fixed in the text above: M1 pixel OVP (5.5 V is abs max; comparator + SCR crowbar required, bench bring-up step), M2 DIAG_EN to EN + FLT pull-up and series R, M3 820 Ω at the LED-board buffer inputs, M4 single-GND pin → DATA2 only with 2×3; m1 ILIM margin 12 %, m2 F201 4.8 A, m3 TPS27S100 TJ 90 °C ⚠️, m4 FLT blanking 1 ms, m5 UVLO 8 V + input damping, m6 Isat ≥ 9.2 A (SRP1038A 17 A ✓), m7 energy wording, m8 R3 wording. Notes kept as open: 47 kΩ bleed on B+_SW at J1, GPIO42 glitch claim unverified, led_drop at 4 A.

## Mechanical constraint for option A (main-battery, 2026-12-04)
- LED board back faces the module end plate across a 10 mm gap; M6 rod ends stick 7.0 mm into it (about 3 mm left). Buck parts must sit outside the rod-end zones; anything over about 8 mm tall needs a check against tower17 rods and the J1 body. SRP1038A is about 3.8 mm tall ⚠️ (check the Bourns drawing). Send main-battery the placed position and height.

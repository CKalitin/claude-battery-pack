# Audit fix queue (model frozen at v17-audit-base while reviewers read it)
- pass-11 addendum: body tab relief width 0.80 = t/2 exactly -> REL_W 1.0.
- bendcheck17: add relief width, tab edges vs crossing bends, min flange / min flat size; prove each fails first.
## Partial findings from the 4 audit helpers (all stopped on usage guard ~06:36)
bought: NTS-400P-112 and NPB-360-12TB 0 stock DigiKey (NTS-250P-112 43 @ $121.92); GV141BAX $168.40 (BOM $111.07 stale); GV14 direction A1(+)->A2(-) to verify as installed; J7->CN301 20 AWG vs SXH-001T 22-28 AWG + full suffix (pcb); SB175 housing PN missing; V23134 rating unread; 5191 stud 5/16-18 (distributor); Schurter 6162.0156 for 1.5 mm panel vs lid 1.6+powder; ACPWRC-C13LR $35.82; MRBF 500 A/30 s open.
assembly: end-plate M4 nut pockets 2.9 mm vs ISO 10511 ~5 mm (only DIN 439 2.2 fits); deck-1 standoffs BOM F-F vs model M-F, 25.5 non-stock, stale docstring; fastener takeoff has no lengths; hold-down screws ~18.3 non-stock, no tool-access check from below, torqued screw clamps the floating rear slot.
sheet: chg_bracket 14x39 flat below SCS powder min 1x3 in; SCS doesn't mask taps before powder; M4 tap in 1.6 mm 5052 engagement; no countersinks under .125; G10 only .063/.125 black; fasteners17 +-0.06 tolerance may pass a PEM hole as M4 clearance.
copper: nothing yet.
- flex outline: copy lanes/pcb/flex/fan-study/flex_outline_dfm.json -> cad/flex_outline17.json (pcb DFM fillets, flex.kicad_pcb 8d907a96)

# OptiFuse parts against the MRBF fuses (2026-11-30, for the sponsorship reply)

**Need:** interrupt ≥ 6.9 kA at 14.6 VDC (cells.md; MRBF is 10 kA at 14 VDC, Eaton), 250 A main (Blue Sea 5191 block, MRBF tab: 23 wide, 27.8 × 16.3 body, 3/8 in (M10) stud, Ø10.3 hole), 50 A inverter and 30 A charger (Blue Sea 2151 dual block).

| Role | Now | OptiFuse nearest | Interrupt | Fit against our geometry |
|---|---|---|---|---|
| Main 250 A | MRBF 250 (5191) | **F3T-250A** (Class T, 300 VAC / 160 VDC) | **50 kA at 160 VDC** ✓ ≥ 6.9 kA (OptiFuse F3T sheet Rev B 08/2024, read) | **Not a drop-in.** 225–400 A frame: 69.8 long, Ø33.8 body, tab 25.4 wide × 6.4 thick, holes Ø10.4 at 46.7 centres (sheet columns; drawing labels not matched to the letters ⚠️). Our main-fuse spot is 62 × 23 incl. block and 16.3 high; this is 70 × 34 and needs its own block (BLT3-400, named on their home page, sheet not found) and a bay redesign |
| Inverter 50 A, charger 30 A | MRBF 50 / 30 (2151) | **F3T-50A, F3T-30A** (Class T) | 50 kA at 160 VDC ✓ | Not stud-mount: ferrule Ø14.1 × 22.4 (50 A) and Ø10.3 × 22.4 (30 A). Needs clip-type Class T blocks: part numbers not found. Doesn't fit the 2151 studs |
| Alternative stud bolt-on | – | MGGA-B (MEGA, 40–500 A, M8 studs, 50.8 mm centres) | **2 kA at 32 VDC ✗** fails 6.9 kA | – |
| Alternative small bolt-on | – | MID / MIDA (MIDI, 30–200 A, 30 mm centres) | 1 kA / 2 kA ✗ | – |
| MRBF-style terminal fuse | Blue Sea / Eaton | **none found on optifuse.com** (site search and catalogue; one page they link as "direct-to-battery-stud mount" returns HTTP 500) | – | – |

**Conclusion:** no OptiFuse part replaces the MRBFs in the current bay. A Class T F3T-250A could be the main fuse in a different bay, and is a real **upgrade in interrupt margin (50 kA vs 10 kA)**; the 5191 spot can't take it. MEGA and MIDI families fail the interrupt rating.

**Quantities if they can supply equivalents:** 1 × 250 A + 2 spares, 1 × 50 A + 2 spares, 1 × 30 A + 2 spares (9 fuses). Each needs a holder: 1 main block (they have BLT3-400 named on the home page, unverified) and 2 branch holders.

**Recommendation:** ask them to recommend. Say what we have (MRBF, 10 kA at 14 V, stud mount), what we need (≥ 6.9 kA at 14.6 VDC, stud or bolt mount, ≤ 62 mm long, 250/50/30 A), and ask specifically whether any OptiFuse terminal/MRBF-style fuse or stud-mount fuse meets it, and the holder for F3T-250A. Offer F3T-250A/50A/30A as our guess.

**Sources:** OptiFuse F3T sheet Rev B 08/2024 (https://www.zoro.com/static/cms/enhanced_pdf/Triad%20Components%20Group%20dba%20Optifuse_F3Txxa1725c.pdf), OptiFuse MEGA/MIDI family pages, Eaton MRBF page. ⚠️ Not verified: dimension letters' meaning, BLT3-400, holder part numbers, and that their stock matches the sheet.


## Drafts sent to ops for Chris's Gmail (2026-11-30, not sent by me)
OptiFuse (reply to Cynthia Velazco): asks them to recommend, names F3T-250A / 50A / 30A as our guess. Eaton (reply to Mansij): the three MRBF amp sizes and that the blocks are Blue Sea 5191 / 2151. Eaton catalog numbers come from a distributor snippet (MRBF-030 style); Eaton's page refused the fetch (403), so they are asked as a question, not stated.

## OptiFuse's answer (Cynthia Velazco, 2 Dec 2026 21:07 UTC, from their product manager)
- **Main:** F3T-250A (Class T, 160 VDC, 50 kA) in a BLT3-400 block. Their words: the fuse is "slightly larger than your available space" and the block's mounting is "considerably larger".
- **Branches at 6.9 kA:** F3T-50A and F3T-30A, but OptiFuse has **no holder** for them. For 30 A also FPK-30A (BPK-I-501 holder) or FPK-R-30A (BPK-R-501/-101): "not used in battery applications", nuisance trips with inrush.
- **Their question:** what minimum interrupt rating each branch really needs (fault current at the branches may be below 6.9 kA).

**What it means:** no OptiFuse part drops into the bay. The design keeps the **Blue Sea MRBFs (10 kA at 14 V) bought retail**, in the 5191 and 2151 blocks (≈ USD 66 for three fuses, plus the blocks). The branch fault current is set by the same cells and copper (≈ 6.9 kA bound, docs/power-train.md), so the MRBF's 10 kA covers it; I would answer her "≥ 6.9 kA" if Chris wants to reply. No reply sent (ops: "Don't email anyone").

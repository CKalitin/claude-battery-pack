# Flex: hand-soldering the 5 thermistors

![All five sites, front side](all-sites.png)
![One site: TH1; the empty pair by CUT is the chip-fuse option](th1-site.png)

## Parts, per flex
- 5 x Murata NCU18XH103F6SRB (0603, 10 kohm +-1 % at 25 C). Buy 10: they are small and cheap to lose.
- Places: TH1-TH5 on the front (the side with the CUT and TH marks), one beside each ring. No polarity.
- **Leave empty:** the pads by each CUT mark (F1-F5). The thin track beside them is the fuse; don't bridge, scrape or cut it.

## Steps
1. Solder flat on the bench, before the rings are screwed down. Tape the flex down with polyimide tape, 10 mm from the pads.
2. Flux, fine tip, about 320 C, under 3 s a joint. Not checked against Murata's soldering sheet: read it first.
3. Tin one pad, tack the part, solder the other end, reflow the first.
4. Keep the iron off the thin fuse track and off the ring.
5. Inspect at 10x: part flat, a fillet at both ends, no bridge to the via 1.6 mm away.

## Check
- Across each part: 10 kohm near 25 C (roughly 12 kohm at 21 C, B 3380 assumed). Open or under 1 kohm: redo.
- TH1 to ring: open (over 1 Mohm).
- After fitting, press gently beside each part while measuring: the reading must not jump.
- Each fuse track: CELL pin on the tail to its ring, under 1 ohm.

## Not checked
Murata's iron limits; nothing has been soldered on a real flex. Bending near the parts: the pads sit on the stiffened tab, so bend only past it.

## Before the flex goes in (tail 2, agreed with main-battery 2026-12-01; study until its run is clean)
- Busbar edges deburred (main-battery to check at SCS). Put a **0.06 mm polyimide tape strip on the edges of bus_pack_neg, and on bus_A's corner, under the flat S** before the flex: the flex passes 0.2 mm over the bare bars.
- Don't crease the tail; it passes 5.4 mm from the 80 mm fan and is not tied there. A clip on the tail is not drawn.

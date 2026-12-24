## 2. Safety

Read this once in full, then the box in 2.1 at the start of every session with cells in the room. The emergency page is separate, right behind the front page.

The cells arrive charged and can't be switched off. A single cell gives about 3.2 V, the finished module about 13 V. Neither can shock you through dry skin. The danger is current: a tool across the module's two ends would carry about 16 kA (an estimate), <!-- src: versions/v17-option-d/README.md "Before you touch the cells" --> which welds the tool, throws molten metal and burns. There is no fuse in front of the cells' own bars, so nothing stops it.

The second danger is mains. With the wall cord in, or with the inverter running, 120 V AC is inside the pack, and that can kill.

### 2.1 Before every session with cells in the room
*every session · 3 min · live: the cells, always*

**Why:** a ring or a bare spanner is the easiest way to join two studs.

1. Rings, watch, bracelets and any chain come off. Empty your chest pocket.
2. Safety glasses on, and they stay on.
3. Look at every tool you'll use: shaft taped, only the tip bare. Put the untaped ones on another table.
4. Clear the bench. Tools lie on a tray beside the module, never on it.
5. Cover all studs except the ones you're working on: a dry sheet of cardboard or Mylar.
6. Phone charged and beside you, the way to the door clear.
7. Tired? Not tonight. Every sitting in this plan ends in a state you can leave alone.

**Check:** hold your hands and tools up and look: no bare metal except tool tips.

### 2.2 What is live, and when

| From this point | Live, with no switch | What limits the current |
|---|---|---|
| Cells unpacked | each cell's two studs, 3.2 V | nothing |
| Cells clamped, no bars yet | the same: eight separate cells | nothing |
| Series bars on (section 10) | all bars and studs, up to about 13 V end to end | **nothing** |
| Pack bars on | both pack bars and their flanges as well | **nothing** |
| Flex on the bars | its copper too | five narrow copper necks that act as fuses, one per tap |
| Power bay in | the joint of the pack's plus bar and the main fuse block's stud | **nothing** up to the 250 A fuse |
| Fuse and Z-strap in | everything up to the contactor | the 250 A fuse |
| B+ ring on | the control board's supply | its 5 A fuse on the board |
| Contactor closed | DC outlet, inverter, charger lead | the 250 A fuse, then 50 A for the inverter and 30 A for the charger |
| Contactor closed, inverter running | **120 V AC** at the outlet, its lead and the inverter's open plug strip | the inverter itself |
| Wall cord in | **120 V AC** at the lid inlet, its lead and the charger | the breaker in your wall |

<!-- src: README v17 steps 1, 5, 6, 8, 15, 15-J1, "Fuses and live parts"; docs/fuses.md; lanes/pcb/flex (5 copper-neck fuses); hand-fit-digikey.md F201 5 A -->

Three things that surprise people:

- **Taking the Z-strap out doesn't make the pack dead.** The two pack bars, the main fuse block's stud and the B+ ring stay live. <!-- src: README "Fuses and live parts" -->
- **The inverter can stay charged.** With the strap out and the contactor open, its input capacitor can still hold voltage on the load side. Measure before you touch. <!-- src: README "Fuses and live parts": LOAD+ and F202 -->
- **The inverter runs whenever the contactor is closed.** Closing the contactor puts 120 V on the outlet. <!-- src: README step 15-J1 -->

### 2.3 What must never touch

| Never together | What happens |
|---|---|
| The module's two pack bars | full short, no fuse |
| Two neighbouring bars | a short through two or more cells, no fuse |
| Any bar or stud and the metal case or end plate, twice in different places | a short through the case |
| Plus and minus sides of the power bay | full short; behind the main fuse it may exceed what the fuse can break (about 11.9 kA against 10 kA, an estimate), so the copper there is insulated <!-- src: docs/fuses.md section 7 --> |
| A 120 V wire and anything on the 13 V side | the 13 V side and the case can become dangerous to touch |

### 2.4 Rules that hold in every section

- **One hand is enough where it's possible.** At 13 V this isn't about shock. It keeps your second hand from bridging something with a tool. On 120 V it is about shock: one hand, cord unplugged first, always.
- **One bar at a time.** Uncover it, fit it, tighten it, cover it.
- **Measure before you connect.** Every joint in this plan has an expected voltage. If the meter disagrees, the meter is right until you've found out why.
- **The meter's leads:** the red lead sits in the V socket, never in the A socket, when you measure voltage. In the A socket the meter is a piece of wire across the cells.
- **Order of the flex plug (J1).** It comes out before the Z-strap or the B+ ring goes back on, and goes in after them. Taking the strap out with J1 in is safe; putting it back isn't, because the first touch can pull the board's cell inputs below their limit. <!-- src: README step 15-J1; pcb simulation 24 Dec, estimated inductance -->
- **Never plug or unplug a connector with the pack connected.** Two exceptions, J1 as above and J8 (the lid button) with the contactor open. <!-- src: README "Lid off, pack isolated" -->
- **Mains work is done unplugged.** The cord lies on the table where you can see both ends. The first time the wall cord goes in is a numbered step in section 13, not before.
- **A dropped pack is out of service** until it has been opened and checked (section 14). It is designed for about a hard set-down, not for a fall of 100 mm. <!-- src: README "A dropped pack is out of service" -->

### 2.5 Tools: tape and reach
*before sitting D · 20 min · live: nothing*

**Have ready:** all sockets, extension, hex keys, screwdrivers and spanners you'll use above the cells; black electrical tape.

1. Wrap each shaft in two layers of tape, overlapped by half, from the handle to about 5 mm from the working end.
2. On sockets, tape the outside and leave only the mouth bare.
3. The two click torque screwdrivers aren't insulated tools. Tape the bit and adaptor, not the clutch ring. <!-- src: other-shops.md, docs/torque.md -->
4. Pull at the tape's end. If it slides, wipe the tool with alcohol and do it again.

**Check:** meter on continuity, one probe on the tool's tip, the other dragged along the tape: no beep anywhere.
**If it's wrong:** a beep means a gap or a nick. Add a layer.

Tape is protection against a slip, not against leaning a tool on two bars. No insulated tool set is in the orders, because the design asks for taped tools. <!-- src: other-shops.md -->

### 2.6 When a second person must be there

Someone who knows where the breaker is, can call 911 and has read the emergency page:

- the first busbars and the flex on the cells (10.8 to 10.10): in the room,
- lifting and lowering the cell module into the case (they also lift),
- laying the open lid beside the pack and bolting its earth rings, with the main fuse block live under cardboard (12.13 and 12.14): in the room,
- the first closing of the contactor,
- the first time the wall cord goes in,
- the first charge, at least for its first hour,
- the load test, and
- turning the lid over, on or off (they hold it).

⚠️ This is my judgement, not a rule from a maker.

### 2.7 Stop for tonight if

- a cell is warm, swollen, wet, or smells sweet or like solvent,
- a reading is outside its limit and you don't know why after 15 minutes,
- a tool has touched two bars, even if nothing seemed to happen,
- something was dropped into the module and you can't see it, or
- you notice you're skipping checks.

Cover the studs, note the last finished step on the record sheet, and leave the pack in the state the sitting's last line describes.

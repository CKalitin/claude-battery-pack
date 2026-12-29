# Starship launch and catch, a film for the LED board

A simulated flight, not footage: trajectory, steam and light are computed here, then averaged down to the 617 LEDs. It follows Flight 16 (21 and 22 December 2026, Starbase Pad 2): launch, hot staging, booster catch, and the ship's re-entry, flip and catch the next day.

## Make it again
```
W=~/pcb-work/led-demo/starship
python story.py $W                                   # flight (flight.py) and camera -> frames.txt, events.json
g++ -O3 -march=native -ffast-math -fopenmp -o $W/render render.cpp
for s in 0 1 2 3 4; do OMP_NUM_THREADS=2,3 $W/render $W $s; done   # about 12 min on 7 cores; add " 8" for every 8th frame only
python pack.py $W ../starship.bin                    # rounding and packing
g++ -O2 -o $W/check check.cpp -lz && $W/check ../starship.bin $W/packed.raw
python preview.py $W ~/pcb-work/led-demo/out         # contact sheet, mp4, measured sizes
```
`look.py` draws any frames as the board shows them, next to the fine picture. `frame.py $W` checks that the whole vehicle is inside the picture in every frame.

## How it works
- **Flight** (`flight.py`): point mass in a vertical plane, 0.04 s steps; thrust falls with air pressure, propellant burns off, drag depends on Mach number, gravity falls with height. The unknowns (throttle, pitch at staging, boostback throttle and direction, braking of the 13 engines) are solved so that the event times below come out.
- **Steam** (`render.cpp`): air as an incompressible flow on 512 x 320 cells of 1.5 m, two independent layers (behind and in front of the vehicle). Water and heat are carried along; cloud is the water above saturation, so the white appears where hot steam mixes with 16 °C air, and it rises by its own warmth. Extra small eddies are stirred in, because a flat simulation makes too few.
- **Vehicle** (`vehicle.h`): booster, hot-stage ring, ship, flaps, grid fins and engines as a solid 3-D model with its own shadows; roll and flap angles come from `story.py`. The heat shield faces the way the ship moves until the flip, and the flaps point away from the flow. The glow of the re-entry wraps around this model.
- **Light**: engines, lamps and twilight shine through the cloud with absorption, so it shadows itself and glows from inside. 8 x 8 samples per LED, averaged in linear light.
- **Exhaust in thin air** opens by the Prandtl-Meyer angle for the pressure at that height; above the Earth's shadow the sun lights it.
- **Time**: real speed for liftoff, staging, and both catches; faster in between.

## Numbers
✓ from a source, ⚠️ my estimate.

| What | Used | Source |
|---|---|---|
| Stack, booster, diameter | 124.4 m, 72.3 m, 9 m ✓ | [Starship](https://en.wikipedia.org/wiki/SpaceX_Starship), [Super Heavy](https://en.wikipedia.org/wiki/SpaceX_Super_Heavy) |
| Ship | 52.1 m ✓ | difference of the two |
| Booster propellant, ship propellant | 3650 t, 1600 t ✓ | same |
| Raptor 3 | 250 tf at sea level, 275 tf in vacuum ✓, 350 s | [Raptor](https://en.wikipedia.org/wiki/SpaceX_Raptor) |
| Ship thrust | 26.48 MN ✓ | Starship |
| Booster dry mass | 275 t ⚠️ (Block 1 and 2 figure; none published for Block 3) | Super Heavy |
| Ship dry mass, payload | 130 t, 48 t ⚠️ | estimate |
| Staging height | 64 km ✓ | Starship |
| Grid fins, flaps | three fins ✓; sizes and places ⚠️ | Super Heavy |
| Tower | 146 m ✓ ([Guinness](https://www.guinnessworldrecords.com/world-records/694843-tallest-launch-tower), for the first tower; a fan wiki gives 144.5 m for Pad 2) | |
| Launch mount deck | 14.1 m, engine end at 15.4 m ⚠️ | hobby model from aerial photos, [starship-blender](https://github.com/CBL17/starship-blender/pull/45) |
| Tower axis to vehicle axis | 30 m as seen from the camera ⚠️ | no source found |
| Tower width, arm height at the catch, arm length | 12 m, 95 m, 34 m ⚠️ | no source found |
| Water | up to 422,000 gallons (1600 t) an operation ✓ | [NASASpaceFlight](https://www.nasaspaceflight.com/2025/08/starbase-pad-2-advancements-pad-1/) (read through a search summary) |

Event times (flight plan of [Flight 16](https://en.wikipedia.org/wiki/Starship_flight_16)): deluge T-17 s, engine start T-3 s, main engines off 2:18, staging 2:20, boostback 2:25 to 3:02, landing burn 6:04, catch 6:29; ship: entry 22:10:01, landing burn 22:31:51, flip :52, three to two engines 22:32:01, two to one :08, catch :09.

What the simulation gives by itself, as a check: liftoff at 4.5 m/s², tower cleared (engine end above 146 m) after 7.5 s, max Q at T+51 s (plan 58 s), 1.7 km/s at staging, apogee 101 km, the booster comes back at up to 1.16 km/s, 330 t of propellant after staging are enough for boostback and landing. The ship needs 1302 s from 100 km to the ground (plan: 1310 s to the landing burn); greatest heat at 68 km and 6.5 km/s.

## Not as it was
- The real launch was in daylight (15:13 local time) and the ship catch too (13:45). The film is set in twilight, because light needs a dark sky on an LED board. The sun that lights the vehicle above 15 to 25 km follows from that.
- Engines in the landing burn: 13, then 5, then 3. The sources disagree (13 to 3, or 13 to 5 to 3).
- The view is a flat picture from the side. The steam is a flat simulation too: real cloud also spreads towards and away from the viewer, so its height and width are plausible, not measured.
- The cloud before the engines start is bigger than cold water would make: the spray is thrown up harder and is 11 °C warmer than in a first, plain version. A choice for the picture. From engine start on, the engines make the steam.
- Sky and steam are darker in the two catches than at the launch, and the vehicle, arms and tower brighter, so that they stand out on the board.
- Which side the heat shield faces on the pad, the side the ship comes from, the direction of the trench as seen here, and the flap angles are assumptions.
- Brightness is set for the eye, not true: flame, steel and sky differ far more in reality.

## File and player
`../src/cfilm.h`: `cfilmTo(bin, frame, px)` fills `px[617]` in chain order; `cfilmFrames(bin)`, `CFILM_FPS` (25), `cfilmEnd()` frees the 44 KB of working memory. Blocks of 50 frames, differences between frames, deflate; the inflater is the one in the ESP32-C6's ROM. A value changes only when the picture has clearly moved past it, so dim areas don't flicker.

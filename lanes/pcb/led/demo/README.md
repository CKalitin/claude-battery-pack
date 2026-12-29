# LED board demo: fire, Pac-Man, Bad Apple

For the ESP32-C6, wired as in [../test](../test/README.md) (data GPIO 2). Chris asked for it on 28 Dec 2026, after the LED test passed. It plays fire (25 s), one game of Pac-Man (about 1.5 min) and Bad Apple (3 min 39 s, after a 3-2-1), then starts again. The BOOT button jumps to the next one.

- **Which way up:** fire and Pac-Man with the wire end at the top; Bad Apple with the board on its side, wire end left.
- **Pac-Man is a real game that plays itself** (`src/pacman.h`; Chris: "i want pac mac actually running a real game with a pacman being chased by ghosts, not just icons"). One LED is one cell; the maze's corridors avoid the board's gaps. Four ghosts with the original's aims, dots, power pellets, three lives (bottom left), faster ghosts from level 2. 300 simulated games: 49 to 230 s, mean 92 s, 10.6 ghosts eaten and 0.21 levels cleared a game.
- **Current:** light is limited to 0.9 A in total, plus 0.3 to 0.6 A that the pixels draw when dark. Calculated peaks for light: fire 0.27 A, Pac-Man 0.11 A, Bad Apple 0.79 A.
- **Build:** `python make.py FILM.mp4 OUTDIR` makes `src/led_map.h`, `badapple.bin` and the raw preview; `python look.py OUTDIR video` draws it; then `pio run -e esp32c6`. The film and `badapple.bin` (6,569 frames, 4-bit grey, 30 a second) are not in this public repo because the film isn't ours: archive.org item `TouhouBadApple`.
- **Checked:** preview drawn on a PC by the same code, looked at; maze checked by program (no corridor on a gap, no dead end, all reachable); ESP32-C6 build compiles, 73 % of the program space. **Not yet run on the board.**

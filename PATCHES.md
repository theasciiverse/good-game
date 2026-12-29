# Changes from upstream

This is the Asciiverse packaging of
[Good Game](https://github.com/loumalouomega/gg) by Vicente Mataix Ferrándiz, a
boss-fight game for the terminal in C (MIT, `LICENSE`). Upstream is the
`upstream` remote; this build is `master` at 00b7a46 (December 23, 2026), which
is v0.2.1 and a change to its roadmap. The `asciiverse` branch carries the
changes below. The bosses, the classes, all numbers and the 30 frames a second
are upstream's.

## Code

- **Held keys** (`src/keys.c`, `include/gg/keys.h`, new; `src/term.c`; a line in
  `src/player.c`, two in `src/game.c`): in an ordinary terminal, holding a
  direction was taken for double taps, so the player dashed again and again and
  ran out of stamina. Presses less than 110 ms apart count as auto-repeat now. Terminals
  with the kitty keyboard protocol and the Windows console say when a key is let
  go: there a direction, a jump or a duck lasts as long as its key. The class
  menu moves one step per press.
- **Arrow keys cut in two** (`src/keys.c`): an arrow key that arrived in two
  parts, as happens over slow connections, was taken for Esc and quit the game.
- **Results** (`src/game.c`): from the second fight on, the game showed the result
  of the fight before, so a win after a defeat was a defeat. Every fight has its
  own now.
- **Pace** (`src/game.c`): the game slept for the rest of every frame and never made
  up for sleeping too long, so it ran at 21 to 27 frames a second on Windows and
  15 to 18 on GitHub's Macs, fights and all. Frames are due at fixed times now.
- **Session log** (`src/session.c`, `include/gg/session.h`, new; `src/game.c`):
  `LOG_LEVEL=info gg 2>gg.log` has the fights, hits taken and results; `debug`
  adds keys and the state twice a second.
- **Narrow windows** (`src/render.c`): the seed is left out of the top line where
  it would cover the flasks.
- **Flask key** (`src/render.c`): the line of keys under the arena has `[E]Heal`;
  below 84 columns it says `Hvy` for `Hvy/Plg` to make room.
- `tests/test_gg.c`: tests for the keys.

## Texts

- The banner after a defeat says DEFEAT, to match VICTORY, and the line below
  VICTORY says WELL FOUGHT (`src/render.c`).
- The third boss is called Oracle (`src/boss_catalog.c`; the code keeps its old
  name).
- The opening line is "ENTER THE FOG", as in the menu (`src/world.c`), and one
  taunt says "fool" for "hollow" (`src/boss_catalog.c`).
- `--help` calls it a "2D ASCII Terminal Boss Rush" (`src/main.c`).

The game saves nothing, opens no connections and looks for no updates.

## Packaging

- Upstream's workflows are removed on this branch (its release workflow starts on
  tags like ours, and one publishes its website).
- `.github/workflows/asciiverse-release.yml`, `asciiverse/build.sh` (new): av
  archives for Linux (static), macOS and Windows, on x86-64 and ARM64, plus
  SHA256SUMS, on a `*-av.*` tag.
- `.github/workflows/asciiverse-smoke.yml`, `asciiverse/smoke-local.py`,
  `asciiverse/play-check.py`, `asciiverse/gg.py` (new): hub's smoke test against
  this repo's own release, then whole fights by script.
- `asciiverse/record-preview.py` (new): the catalog preview.
- `asciiverse/good-game.toml`, `.md`, `.cast` (new): the catalog manifest, store
  page and preview.
- `README.md` is about this edition; `CLAUDE.md`, `PATCHES.md` and `UPSTREAM.md`
  are new.

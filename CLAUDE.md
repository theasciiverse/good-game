# Good Game (Asciiverse packaging)

Vicente Mataix Ferrándiz's boss-fight game (C99, no libraries, MIT), packaged for
the Asciiverse catalog (id `good-game`, binary `gg`, kind `game`, genre `action`).
Not our code: keep our changes small and separate, and list every one in
PATCHES.md. The fighting stays as upstream made it. Upstream's own notes are in
AGENTS.md.

- `upstream` is github.com/loumalouomega/gg (branch `master`; its tags are not
  fetched or pushed); ours is branch `asciiverse`, `origin`
  github.com/theasciiverse/good-game.
- Build: `make`; test: `make test`. After a change to a header, `make clean` first:
  the Makefile doesn't track headers. `asciiverse/build.sh` lays out the archive in
  `out/`.
- Play it by script: `python3 asciiverse/play-check.py gg` (one to two minutes, its
  own scratch folders). `asciiverse/gg.py` reads the warnings off the screen and
  fights; it knows the moves' timing from `src/boss_catalog.c`, so update its table
  when upstream changes that.
- Nothing is saved.
- Release: tag `v<version>+<date of upstream's last commit>-av.<n>`, push it, then
  run `asciiverse-smoke.yml` with that tag.
- Preview: `python3 asciiverse/record-preview.py out/gg`.
- Catalog drafts: `asciiverse/good-game.toml` and `.md`, copied to hub. Never name
  the games it takes after on the page. After an upstream merge read the taunts and
  boss names again (`src/boss_catalog.c`, `src/boss_gen.c`).

#!/usr/bin/env python3
"""Records the catalog preview, asciiverse/good-game.cast (hub/RECORDING.md):
the classes, then two bosses beaten in a row at 100x30, fought by
asciiverse/gg.py.

    python3 asciiverse/record-preview.py out/gg [out.cast]

Fights until a take is right. Needs pyte and ptyprocess.
"""
import json
import os
import re
import sys
import tempfile
import time

import pyte

from gg import Game

LONGEST = 58
CLASSES = {"knight": 130, "rogue": 95, "pyromancer": 100}
program = os.path.abspath(sys.argv[1])
here = os.path.dirname(os.path.abspath(__file__))
target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "good-game.cast")
NAMES = {"black": 0, "red": 1, "green": 2, "brown": 3, "blue": 4, "magenta": 5, "cyan": 6, "white": 7}


def style(cell):
    """The escape code for a cell; the game uses the 16 basic colors."""
    codes = ["0"]
    if cell.bold:
        codes.append("1")
    if cell.fg != "default":
        bright = cell.fg.startswith("bright")
        codes.append(str((90 if bright else 30) + NAMES[cell.fg.removeprefix("bright")]))
    return "\x1b[" + ";".join(codes) + "m"


def lean(output):
    """The same pictures, sending only the cells that changed."""
    screen = pyte.Screen(100, 30)
    stream = pyte.Stream(screen)
    shown = {}
    yield 0.0, "\x1b[?25l\x1b[2J"
    rest = ""
    for at, text in output:
        # frames start at the top left corner; whole ones only
        frames = re.split(r"(?=\x1b\[1;1H)", rest + text)
        rest = frames.pop()
        if rest.endswith("\x1b[0m"):
            frames.append(rest)
            rest = ""
        for frame in frames:
            stream.feed(re.sub(r"\x1b\[[<>?][0-9]*u", "", frame))
        if not frames:
            continue
        out, last, pen = [], None, None
        for y in range(30):
            for x in range(100):
                cell = screen.buffer[y][x]
                now = (cell.data, "" if cell.data == " " else style(cell))
                if shown.get((y, x), (" ", "")) == now:
                    continue
                shown[y, x] = now
                if last != (y, x - 1):
                    out.append(f"\x1b[{y + 1};{x + 1}H")
                if now[1] and now[1] != pen:
                    pen = now[1]
                    out.append(pen)
                out.append(now[0])
                last = (y, x)
        if out:
            yield at, "".join(out)


for take in range(1, 60):
    game = Game(program, tempfile.mkdtemp(), kitty=True)
    game.wait("the classes", lambda: game.shows("[3] Pyromancer"))
    time.sleep(1.2)
    name = list(CLASSES)[take % 3]
    for _ in range(take % 3):
        game.key("d")
        time.sleep(0.7)
    time.sleep(0.4)
    game.key("enter")
    game.wait("the arena", lambda: game.logged("fight"))
    results = [game.fight(full=CLASSES[name])]
    if results[0] == "victory":
        time.sleep(2.2)
        game.key("n")
        game.wait("the next boss", lambda: len(game.logged("fight")) == 2)
        results.append(game.fight(full=CLASSES[name]))
        time.sleep(2.5)
    end = time.time() - game.started
    game.stop()
    print(f"take {take}: {name}, {end:.0f} s, {results}", flush=True)
    if results == ["victory"] * 2 and end <= LONGEST:
        break
else:
    sys.exit("none of the takes was right")

for line in game.logged("fight"):
    print(line)
header = {"version": 3, "term": {"cols": 100, "rows": 30, "type": "xterm-256color"},
          "timestamp": int(time.time()), "idle_time_limit": 2.0,
          "command": "good-game", "title": "Good Game",
          "env": {"TERM": "xterm-256color", "COLORTERM": "truecolor", "LANG": "C.UTF-8"}}
check = pyte.Screen(100, 30)
feed = pyte.Stream(check)
with open(target, "w", encoding="utf-8") as file:
    file.write(json.dumps(header) + "\n")
    before = 0.0
    for at, text in lean([o for o in list(game.output) if o[0] <= end]):
        file.write(json.dumps([round(at - before, 3), "o", text], ensure_ascii=False) + "\n")
        before = at
        feed.feed(text)
    # the last picture stands still for a while
    file.write(json.dumps([round(end - before, 3), "o", "\x1b[?25l"]) + "\n")
assert check.display == list(game.screen.display), "the lean pictures look different"
print(f"{target}: {end:.0f} s, {os.path.getsize(target) / 1e6:.1f} MB")

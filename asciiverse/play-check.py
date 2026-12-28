"""Plays Good Game on any system: picks a class, holds a key, fights, starts
the next or the same fight, goes back to the classes and leaves; then once more
as a terminal that says when keys are let go. Fails when something is not what
it should be. For the smoke workflow.

    python play-check.py PATH/TO/gg
    (pip install pyte ptyprocess; on Windows pyte pywinpty)
"""
import os
import re
import sys
import tempfile
import time

from gg import WINDOWS, Game

sys.stdout.reconfigure(line_buffering=True)

program = os.path.abspath(sys.argv[1])


def number(line, name):
    return float(re.search(rf"\b{name}=([\d.]+)", line)[1])


print("--- a fight at 100x30")
game = Game(program, tempfile.mkdtemp(), args=["-s", "2"])
game.wait("the classes", lambda: game.shows("[3] Pyromancer"))
game.key("d")
game.wait("the Rogue chosen", lambda: game.shows("twin daggers, extended roll"))
game.key("enter")
game.wait("the arena", lambda: game.logged("fight") and game.shows("[Rogue]"))
game.hold("d")
time.sleep(1.0)
game.hold(None)
states = [int(number(line, "state")) for line in game.logged("playing")]
assert 5 not in states, "holding D dashes"
assert number(game.logged("playing")[-1], "x") > 20, "holding D does not walk"
first = game.fight(full=95)
print(f"         {first}:{game.logged(first)[-1]}")
assert number(game.logged(first)[-1], "bosshp") < 200, "the boss was hardly hit"

print("--- the next one")
game.key("r")
game.wait("another fight", lambda: len(game.logged("fight")) == 2)
seeds = [re.search(r"seed=(\d+)", line)[1] for line in game.logged("fight")]
assert (seeds[0] == seeds[1]) == (first == "defeat"), seeds
second = game.fight(full=95)
print(f"         {second}:{game.logged(second)[-1]}")
game.key("c")
game.wait("the classes again", lambda: game.shows("[3] Pyromancer"))
game.key("q")
game.leaves()

print("--- 80x24" + ("" if WINDOWS else ", with key releases"))
game = Game(program, tempfile.mkdtemp(), 80, 24, ["-c", "knight", "-s", "18446744073709551615"], not WINDOWS)
game.wait("the classes", lambda: game.shows("[Q] Quit"))
game.key("enter")
game.wait("the arena", lambda: game.shows("[Knight]"))
assert game.shows("FLASKS: [+] [+] [+]") and game.shows("[E]Heal"), game.lines()
if not WINDOWS:
    game.hold("d")
    time.sleep(0.6)
    game.hold(None)
    assert number(game.logged("playing")[-1], "x") > 24, "a key kept down does not walk"
print("\n".join(game.lines()))
last = game.fight(full=130)
print(f"         {last}:{game.logged(last)[-1]}")
game.key("esc")
game.leaves()
print("ok")

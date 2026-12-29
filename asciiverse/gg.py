"""Good Game in a pseudo-terminal on any system, and a fighter that reads the
warnings from the screen, for play-check.py and record-preview.py.
Needs pyte and ptyprocess (on Windows pywinpty).
"""
import os
import re
import signal
import subprocess
import sys
import threading
import time

import pyte

WINDOWS = sys.platform == "win32"
TICK = 1 / 30
KEYS = {"enter": "\r", "esc": "\x1b", "roll": " ", "dash": "f"}

# ticks from the first warning to the strike (boss_catalog.c), and how the
# modifiers and the second phase change them (boss_gen.c, boss_ai.c)
WARNINGS = {
    "Great Club Slam": 18, "Crushing Sweep": 16, "Cathedral Leap": 18, "Earthshatter Quake": 22,
    "Ruined Skyfall": 25, "Piercing Lunge": 15, "Hollow Crescent": 14, "Execution Strike": 17,
    "Horizon Razor Beam": 23, "Blade Tempest": 19, "Cinder Wave": 17, "Ember Volley": 16,
    "Blazing Nova": 19, "Ashen Skyfall": 24, "Cataclysm Beam": 24, "Belfry Dive": 17,
    "Iron Tail Sweep": 15, "Quake Stomp": 21, "Shard Volley": 16, "Spire Skyfall": 24}
HASTE = {"Frenzied": .86, "Armored": 1.12, "Ashen": .96, "Abyssal": .94, "Relentless": .90}
HEADS = ("[O]", "<o>", "/^\\", "[o>", "<o]", "(o)", "(@)", "(_)", "\\o/", " o ")
BODY = re.compile(r"\|#####\||\|##\||\|###\||\|####\|")


class Game:
    """kitty: a terminal that says when keys are let go; else only repeats."""

    def __init__(self, program, home, cols=100, rows=30, args=(), kitty=False, log="debug"):
        self.log = os.path.join(home, "gg.log")
        open(self.log, "w").close()
        self.kitty = kitty
        self.size = cols, rows
        self.screen = pyte.Screen(cols, rows)
        self.stream = pyte.Stream(self.screen)
        self.lock = threading.Lock()
        self.output = []  # (seconds since the start, text)
        self.started = time.time()
        self.held = None
        self.told = None
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("VTE_", "TERM_PROGRAM", "KITTY_", "WT_", "TMUX"))}
        env.update(HOME=home, USERPROFILE=home, XDG_STATE_HOME=os.path.join(home, "state"),
                   LOG_LEVEL=log, TERM="xterm-256color", COLORTERM="truecolor",
                   LANG="C.UTF-8", USER="player", LOGNAME="player")
        command = [program, *args]
        if WINDOWS:
            from winpty import PtyProcess
            script = os.path.join(home, "gg.cmd")
            with open(script, "w") as file:
                file.write(f"@{subprocess.list2cmdline(command)} 2>\"{self.log}\"\n@exit %errorlevel%\n")
            self.pty = PtyProcess.spawn(["cmd.exe", "/c", script], dimensions=(rows, cols), env=env)
        else:
            from ptyprocess import PtyProcessUnicode
            self.pty = PtyProcessUnicode.spawn(
                ["/bin/sh", "-c", 'log=$1; shift; exec "$@" 2>"$log"', "sh", self.log, *command],
                dimensions=(rows, cols), env=env)
        threading.Thread(target=self.read, daemon=True).start()
        threading.Thread(target=self.draw, daemon=True).start()
        threading.Thread(target=self.repeat, daemon=True).start()

    def read(self):
        while True:
            try:
                text = self.pty.read(65536)
            except Exception:
                return
            for query, answer in (("\x1b[6n", "\x1b[1;1R"), ("\x1b[c", "\x1b[?62;22c")):
                if query in text:
                    self.pty.write(answer)
            if self.kitty and "\x1b[?u" in text:
                self.pty.write("\x1b[?15u")
            self.output.append((time.time() - self.started, text))

    def draw(self):
        """Interprets the output beside the reading, so that a slow machine
        falls behind here and doesn't hold up the game; then only the newest
        whole picture counts."""
        done, rest = 0, ""
        while True:
            new = len(self.output)
            if new == done:
                if not self.pty.isalive():
                    return
                time.sleep(0.002)
                continue
            # pyte doesn't know the kitty protocol's own sequences
            text = rest + "".join(text for _, text in self.output[done:new])
            done = new
            cut = text.rfind("\x1b")
            rest = text[cut:] if cut >= 0 and not re.match(r"\x1b\[[0-9;<>?]*[a-zA-Z]", text[cut:]) else ""
            text = text[:len(text) - len(rest)] if rest else text
            frames = [m.start() for m in re.finditer(r"\x1b\[1;1H", text)]
            if len(frames) > 2:
                text = text[:frames[0]] + text[frames[-2]:]
            with self.lock:
                self.stream.feed(re.sub(r"\x1b\[[<>?][0-9]*u", "", text))

    def repeat(self):
        """The auto-repeat of an ordinary terminal, 25 a second."""
        while self.pty.isalive():
            time.sleep(0.04)
            if self.held and not self.kitty:
                try:
                    self.pty.write(self.held)
                except Exception:
                    return

    def key(self, name):
        text = KEYS.get(name, name)
        if self.kitty and text != "\x1b":
            code = ord(text)
            text = f"\x1b[{code}u\x1b[{code};1:3u"
        self.pty.write(text)

    def hold(self, key):
        """Holds a, d, s or nothing (None)."""
        if key == self.held:
            return
        if self.kitty:
            if self.held:
                self.pty.write(f"\x1b[{ord(self.held)};1:3u")
            if key:
                self.pty.write(f"\x1b[{ord(key)}u")
        elif key:
            self.pty.write(key)
        self.held = key

    def lines(self):
        with self.lock:
            return list(self.screen.display)

    def shows(self, text):
        return any(text in line for line in self.lines())

    def logged(self, what):
        with open(self.log, encoding="utf-8", errors="replace") as file:
            return re.findall(rf"^[\d.]+ {what}\b(.*)$", file.read(), re.M)

    def pace(self):
        """Pictures a second in the arena: the log has every 15th."""
        with open(self.log, encoding="utf-8", errors="replace") as file:
            at = [float(line.split()[0]) for line in file if " playing " in line]
        return 15 * (len(at) - 1) / (at[-1] - at[0]) if len(at) > 2 else 0

    def wait(self, what, ready, seconds=20):
        end = time.time() + seconds
        while not ready():
            if time.time() > end or not self.pty.isalive():
                print("\n".join(self.lines()))
                self.stop()
                sys.exit(f"MISSING: {what}")
            time.sleep(0.05)
        print(f"{time.time() - self.started:5.1f} s  {what}", flush=True)

    def look(self):
        """What a player sees: own column, boss columns, the warning."""
        lines = self.lines()
        floor = self.size[1] - 6
        me = None
        for row in range(floor - 1, 1, -1):
            for head in HEADS:
                at = lines[row].find(head)
                if at >= 0 and not (head == "(_)" and row < 8):
                    me = at + 1
                    break
            if me is not None:
                break
        body = [m for row in range(floor - 9, floor) for m in BODY.finditer(lines[row])]
        boss = (body[0].start() + body[0].end()) // 2 if body else None
        text = "\n".join(lines)
        if boss is None:
            boss = self.size[0] + 10 if "BOSS >>>" in text else -10 if "<<< BOSS" in text else None
        move = next((name for name in WARNINGS if f": {name} *" in text), None)
        numbers = re.search(r"(\d+)/\d+", lines[0])
        return {"me": me, "boss": boss, "move": move, "duck": "DUCK/ROLL" in text,
                "hp": int(numbers[1]) if numbers else 0,
                "stamina": lines[0].split("ST [")[-1].split("]")[0].count("#"),
                "flasks": lines[1].count("[+]"), "art": "[ART:RDY]" in lines[0],
                "enraged": "ENRAGED *" in text, "floor": lines[floor],
                "haste": next((v for k, v in HASTE.items() if k in lines[self.size[1] - 4]), 1)}

    def fight(self, seconds=120, near=True, full=100):
        """Fights until somebody has won: "victory" or "defeat"."""
        before = {what: len(self.logged(what)) for what in ("victory", "defeat")}
        end = time.time() + seconds
        warned = None  # (move, strike time)
        done = False   # answered it
        acted = 0.0
        seen = time.time()
        while time.time() < end and self.pty.isalive():
            time.sleep(0.012)
            now = time.time()
            if self.shows("[C] Change Class"):
                self.hold(None)
                for what in before:
                    if len(self.logged(what)) > before[what]:
                        return what
            see = self.look()
            me, boss = see["me"], see["boss"]
            if me is None or boss is None:
                # lost inside the boss: roll out
                if boss is not None and now - seen > .6:
                    self.hold("a" if int(now) % 2 else "d")
                    self.key("roll")
                    seen = now
                continue
            seen = now
            toward, away = ("d", "a") if boss > me else ("a", "d")
            gap = abs(boss - me)
            if see["move"] and (warned is None or warned[0] != see["move"] or now > warned[1] + .5):
                ticks = max(18 if any(w in see["move"] for w in ("Quake", "Skyfall", "Beam")) else 11,
                            int(WARNINGS[see["move"]] * see["haste"] + .5))
                if see["enraged"]:
                    ticks = max(10, ticks * 84 // 100)
                warned, done = (see["move"], now + ticks * TICK), False
            if warned and now < warned[1] + .35:
                move, strike = warned
                if "Beam" in move and see["duck"] and not done:
                    if now > strike - .25:
                        done = True
                        self.hold("s")
                elif "Beam" in move and done and self.held == "s":
                    pass
                elif "Skyfall" in move:
                    columns = [m.start() + 1 for m in re.finditer(r"\*\*\*", see["floor"])]
                    danger = min((c - me for c in columns), key=abs, default=99)
                    self.hold(None if abs(danger) > 4 else "a" if danger > 0 else "d")
                elif any(w in move for w in ("Beam", "Wave", "Quake", "Stomp")):
                    self.hold(None)
                    # waves need time to arrive
                    reach = 0 if "Beam" in move else max(gap - 8, 0) / 55
                    if not done and now > strike + reach - .13:
                        done = True
                        self.key("w")
                elif "Volley" in move:
                    if not done and now > strike + max(gap - 12, 0) / 50 - .05:
                        done = True
                        self.hold(toward)
                        self.key("roll")
                else:  # clubs, sweeps, lunges, leaps, novas: roll through them
                    late = .42 if any(w in move for w in ("Leap", "Dive")) else 0
                    if not done and now > strike + late - .075:
                        done = True
                        self.hold(toward if gap < 9 else away)
                        self.key("roll")
                    elif not done:
                        self.hold(None)
                if not done or now < warned[1] + .3:
                    continue
            if self.held == "s":
                self.hold(None)
            if see["hp"] < full * .45 and see["flasks"] and not see["move"]:
                self.hold(None)
                if now - acted > .3:
                    self.key("e")
                    acted = now
                continue
            reach = 9 if near else 30
            if gap > reach:
                self.hold(toward)
                if gap > 14 and see["stamina"] > 7 and now - acted > .5 and gap < 55:
                    self.key("u")
                    acted = now
                continue
            self.hold(None)
            if now - acted > .12 and not see["move"]:
                self.hold(toward)
                if see["art"] and see["stamina"] > 6:
                    self.key("i")
                elif see["stamina"] > 6:
                    self.key("k" if near and int(now * 2) % 3 == 0 else "j" if near else "u")
                acted = now
        self.stop()
        sys.exit("THE FIGHT NEVER ENDED")

    def leaves(self, seconds=10):
        end = time.time() + seconds
        while self.pty.isalive() and time.time() < end:
            time.sleep(0.1)
        if self.pty.isalive():
            self.stop()
            sys.exit("DOES NOT EXIT")
        if self.pty.exitstatus:
            sys.exit(f"exit status {self.pty.exitstatus}")

    def stop(self):
        if self.pty.isalive():
            self.pty.terminate(force=True) if WINDOWS else self.pty.kill(signal.SIGKILL)

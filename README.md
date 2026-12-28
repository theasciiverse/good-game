# Good Game

One arena, one giant with a health bar as wide as the window, and you: three
characters tall, with a sword, three flasks and a dodge roll. Every blow is
announced before it lands. Read the warning, answer it, hit back.

This is the Asciiverse edition: `PATCHES.md` lists what it changes. The game is
Vicente Mataix Ferrándiz's, from https://github.com/loumalouomega/gg

## Play

    av install good-game
    av play good-game

It runs on Linux, macOS and Windows, in a window of **80x24 or larger**; a wider
one shows more of the arena. It is one small program, `gg`: a release archive
from this repository works on its own too. Nothing is saved and nothing is sent.

## Controls

| Key | Action |
| --- | --- |
| `A` / `D` or Left / Right | Walk |
| `W` or Up | Jump, and again in the air |
| `S` or Down | Duck; in the air, fall faster |
| `Space` or `L` | Roll through a blow; in the air, dash |
| `F`, `;` or a direction twice | Dash |
| `P` or `V` | Parry |
| `J` or `Z` | Fast attack, three in a row make a combo |
| `K` or `X` | Strong attack; in the air, plunge |
| `U` or `C` | Javelin, daggers or fireball |
| `I` or `B` | Your class's own art |
| `E` or `H` | Drink a flask |
| `R` / `N` | Again, or the next boss |
| `C` | Back to the classes, after a fight |
| `Q` or `Esc` | Quit |

kitty, Ghostty, foot, WezTerm and other terminals with the kitty keyboard
protocol, and the Windows console, tell the game when a key is let go: there you
can walk, jump and strike with the keys held together. Elsewhere a held key
pauses for a moment before it repeats, as it does when typing.

## Options

    gg --class rogue --seed 77 --play

- `--class knight|rogue|pyromancer`, `--seed NUMBER` (the same number, the same
  boss), `--play` (straight into the arena), `--single` (one fight), `--help`

If something goes wrong, `LOG_LEVEL=debug gg 2>gg.log` keeps a log of the fights.

## Build from source

With a C compiler and make:

    git clone https://github.com/theasciiverse/good-game.git
    cd good-game
    make && ./gg

`make test` runs the unit tests.

## License

MIT, see [LICENSE](LICENSE).

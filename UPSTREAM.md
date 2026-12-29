# For upstream

What could go back to [loumalouomega/gg](https://github.com/loumalouomega/gg).
Nothing has been sent; David decides.

1. `outcome_ticks` in `src/game.c` is not reset when a new fight starts from the
   outcome screen, so `last_outcome` keeps the result of the fight before.
2. The frame sleep in `gg_run` is relative, so every oversleep slows the game: 21 to
   27 frames a second on Windows (`Sleep` counts in steps of about 15 ms). Fixed
   times for the frames give 30.
3. Key repeat at 25 to 30 a second against 30 frames a second leaves frames
   without a key, and `detect_double_tap` takes the next one for a second tap.
4. An arrow key split over two reads ends in `in->quit = 1`.
5. A seed of 20 digits covers the flasks at 80 columns.
6. No line in the game names the flask key.
7. Not changed here: a player inside the boss's body is out of reach of its clubs
   and sweeps, and at the left fog gate a knight and a distant boss can throw
   things at each other for ever without hitting. Throwing the Rogue's daggers
   without a pause beats many bosses.
8. `C` is both the throw and "Change Class", so a throw too many after the last
   blow skips the outcome screen.

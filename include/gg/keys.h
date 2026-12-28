#ifndef GG_KEYS_H
#define GG_KEYS_H

#include <stddef.h>
#include <stdint.h>
#include "gg/term.h"

/*
 * Keys that are held down. Terminals with the kitty keyboard protocol and the
 * Windows console say when a key is let go: there a direction lasts exactly as
 * long as its key is down. Other terminals only repeat the last key pressed;
 * there the repeats are told apart from new presses, so that holding a
 * direction is not taken for a double tap (a dash).
 */

/* Presses closer together than this come from auto-repeat, not a finger */
#define GG_KEY_REPEAT_MS 110

enum gg_key_event {
	GG_KEV_PRESS = 1,
	GG_KEV_REPEAT = 2,
	GG_KEV_RELEASE = 3
};

struct gg_keys {
	int releases; /* the terminal reports keys let go */
	int left;
	int right;
	int up;
	int down;
	int last_dir;
	int new_press;
	uint64_t left_at;
	uint64_t right_at;
	unsigned char pending[64]; /* an escape sequence cut in two */
	size_t pending_len;
};

/* A direction (GG_KEY_LEFT, RIGHT, UP or DOWN) went down, repeats or went up */
void gg_keys_direction(struct gg_keys *k, enum gg_key key,
		       enum gg_key_event ev, uint64_t now_ms,
		       struct gg_input_state *in);
/* An ordinary character */
void gg_keys_char(struct gg_keys *k, unsigned char c, enum gg_key_event ev,
		  uint64_t now_ms, struct gg_input_state *in);
/* What a POSIX terminal sent since the last frame; n may be 0 */
void gg_keys_feed(struct gg_keys *k, const unsigned char *buf, size_t n,
		  uint64_t now_ms, struct gg_input_state *in);
/* All keys are up: the window lost the focus */
void gg_keys_let_go(struct gg_keys *k);
/* Once per frame, after the events: adds the keys still down */
void gg_keys_finish(struct gg_keys *k, struct gg_input_state *in);

#endif /* GG_KEYS_H */

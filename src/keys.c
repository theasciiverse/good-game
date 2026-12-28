#include "gg/keys.h"

#include <string.h>

void gg_keys_direction(struct gg_keys *k, enum gg_key key,
		       enum gg_key_event ev, uint64_t now_ms,
		       struct gg_input_state *in)
{
	int down = (ev != GG_KEV_RELEASE);
	int hold = down && k->releases;

	switch (key) {
	case GG_KEY_LEFT:
	case GG_KEY_RIGHT: {
		int left = (key == GG_KEY_LEFT);
		uint64_t *at = left ? &k->left_at : &k->right_at;

		if (left)
			k->left = hold;
		else
			k->right = hold;
		if (!down)
			break;
		if (left)
			in->move_left = 1;
		else
			in->move_right = 1;
		if (ev == GG_KEV_PRESS) {
			k->last_dir = left ? -1 : 1;
			if (*at == 0 || now_ms - *at >= GG_KEY_REPEAT_MS)
				k->new_press = 1;
			*at = now_ms;
		}
		break;
	}
	case GG_KEY_UP:
		k->up = hold;
		if (down)
			in->jump = 1;
		break;
	case GG_KEY_DOWN:
		k->down = hold;
		if (down)
			in->crouch = 1;
		break;
	default:
		break;
	}
}

void gg_keys_char(struct gg_keys *k, unsigned char c, enum gg_key_event ev,
		  uint64_t now_ms, struct gg_input_state *in)
{
	switch (c) {
	case 'a':
	case 'A':
		gg_keys_direction(k, GG_KEY_LEFT, ev, now_ms, in);
		break;
	case 'd':
	case 'D':
		gg_keys_direction(k, GG_KEY_RIGHT, ev, now_ms, in);
		break;
	case 'w':
	case 'W':
		gg_keys_direction(k, GG_KEY_UP, ev, now_ms, in);
		break;
	case 's':
	case 'S':
		gg_keys_direction(k, GG_KEY_DOWN, ev, now_ms, in);
		break;
	default:
		if (ev != GG_KEV_RELEASE)
			gg_term_map_key(c, in);
		break;
	}
}

/* The numbers of a CSI sequence: params[i][j] is the i-th, sub-number j */
static void read_params(const unsigned char *s, size_t n, unsigned params[3][3])
{
	size_t i;
	int p = 0;
	int q = 0;

	memset(params, 0, sizeof(unsigned) * 9U);
	for (i = 0; i < n; i++) {
		if (s[i] == ';') {
			p++;
			q = 0;
		} else if (s[i] == ':') {
			q++;
		} else if (s[i] >= '0' && s[i] <= '9' && p < 3 && q < 3 &&
			   params[p][q] < 1000000U) {
			params[p][q] = params[p][q] * 10U +
				       (unsigned)(s[i] - '0');
		}
	}
}

static void csi_key(struct gg_keys *k, const unsigned char *s, size_t n,
		    unsigned char final, uint64_t now_ms,
		    struct gg_input_state *in)
{
	unsigned params[3][3];
	unsigned code;
	unsigned mods;
	enum gg_key_event ev;

	if (n > 0 && s[0] == '?') {
		/* The kitty protocol's flags: releases (2) of all keys (8) */
		read_params(s + 1, n - 1, params);
		if (final == 'u')
			k->releases = (params[0][0] & 10U) == 10U;
		return;
	}
	read_params(s, n, params);
	mods = params[1][0] > 0 ? params[1][0] - 1U : 0;
	ev = params[1][1] == 3U ? GG_KEV_RELEASE :
	     params[1][1] == 2U ? GG_KEV_REPEAT : GG_KEV_PRESS;

	switch (final) {
	case 'A':
		gg_keys_direction(k, GG_KEY_UP, ev, now_ms, in);
		return;
	case 'B':
		gg_keys_direction(k, GG_KEY_DOWN, ev, now_ms, in);
		return;
	case 'C':
		gg_keys_direction(k, GG_KEY_RIGHT, ev, now_ms, in);
		return;
	case 'D':
		gg_keys_direction(k, GG_KEY_LEFT, ev, now_ms, in);
		return;
	case 'O': /* the window lost the focus */
		gg_keys_let_go(k);
		return;
	case 'u':
		break;
	default:
		return;
	}

	code = params[0][0];
	if ((mods & 1U) && params[0][1] != 0)
		code = params[0][1]; /* with Shift */
	if (code >= 57400U && code <= 57408U)
		code = '1' + (code - 57400U); /* number pad */
	else if (code == 57414U)
		code = '\r';

	if ((mods & 4U) && (code == 'c' || code == 'C'))
		code = 0x03;
	else if (ev != GG_KEV_RELEASE && (mods & (4U | 8U)))
		return; /* other Ctrl and Super keys */

	if (code == 27U || code == 0x03U) {
		if (ev != GG_KEV_RELEASE)
			in->quit = 1;
	} else if (code < 128U) {
		gg_keys_char(k, (unsigned char)code, ev, now_ms, in);
	}
}

void gg_keys_feed(struct gg_keys *k, const unsigned char *buf, size_t n,
		  uint64_t now_ms, struct gg_input_state *in)
{
	unsigned char all[256];
	size_t len = k->pending_len;
	size_t i = 0;

	if (n > sizeof(all) - sizeof(k->pending))
		n = sizeof(all) - sizeof(k->pending);
	memcpy(all, k->pending, len);
	if (n > 0)
		memcpy(all + len, buf, n);
	len += n;
	k->pending_len = 0;

	while (i < len) {
		unsigned char c = all[i];

		if (c == 0x03) { /* Ctrl-C */
			in->quit = 1;
			i++;
			continue;
		}
		if (c != 0x1b) {
			gg_keys_char(k, c, GG_KEV_PRESS, now_ms, in);
			i++;
			continue;
		}

		if (i + 1 < len && all[i + 1] == '[') {
			size_t end = i + 2;

			while (end < len && (all[end] < 0x40 || all[end] > 0x7e))
				end++;
			if (end < len) {
				csi_key(k, all + i + 2, end - i - 2, all[end],
					now_ms, in);
				i = end + 1;
				continue;
			}
		} else if (i + 2 < len && all[i + 1] == 'O') {
			csi_key(k, all, 0, all[i + 2], now_ms, in);
			i += 3;
			continue;
		} else if (i + 1 < len && all[i + 1] != 'O') {
			i++; /* Alt and a key: the key alone */
			continue;
		}

		/*
		 * The rest is still under way; when nothing more came by the
		 * next frame, it was the Esc key.
		 */
		if (n == 0) {
			if (len - i == 1)
				in->quit = 1;
		} else if (len - i <= sizeof(k->pending)) {
			k->pending_len = len - i;
			memcpy(k->pending, all + i, k->pending_len);
		}
		break;
	}
}

void gg_keys_let_go(struct gg_keys *k)
{
	k->left = 0;
	k->right = 0;
	k->up = 0;
	k->down = 0;
}

void gg_keys_finish(struct gg_keys *k, struct gg_input_state *in)
{
	if (k->left)
		in->move_left = 1;
	if (k->right)
		in->move_right = 1;
	if (k->left && k->right) { /* the last one pressed counts */
		in->move_left = (k->last_dir < 0);
		in->move_right = (k->last_dir > 0);
	}
	if (k->up)
		in->jump = 1;
	if (k->down)
		in->crouch = 1;
	in->move_repeat = (in->move_left || in->move_right) && !k->new_press;
	k->new_press = 0;
}

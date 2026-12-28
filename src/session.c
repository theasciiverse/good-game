#include "gg/session.h"

#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int log_level(void)
{
	static int level = -1;

	if (level < 0) {
		const char *v = getenv("LOG_LEVEL");

		level = !v ? 0 : strcmp(v, "info") == 0 ? 1 :
			(strcmp(v, "debug") == 0 || strcmp(v, "trace") == 0) ?
			2 : 0;
	}
	return level;
}

static void line(const char *what, const struct gg_world *w)
{
	static uint64_t start;

	if (start == 0)
		start = gg_term_now_ms();
	fprintf(stderr, "%.2f %s", (double)(gg_term_now_ms() - start) / 1000.0,
		what);
	if (w) {
		fprintf(stderr,
			" class=%s hp=%d st=%.0f flasks=%d x=%.0f state=%d"
			" boss=\"%s\" bosshp=%d/%d bossx=%.0f bossstate=%d"
			" phase=%d hits=%d seed=%" PRIu64,
			w->player.spec->name, w->player.hp, w->player.stamina,
			w->player.flasks, w->player.x, (int)w->player.state,
			w->boss.full_name, w->boss.hp, w->boss.max_hp,
			w->boss.x, (int)w->boss.state, w->boss.phase,
			w->player.hits_taken, w->seed);
	}
	fputc('\n', stderr);
	fflush(stderr);
}

void gg_session_event(const char *what, const struct gg_world *w)
{
	if (log_level() >= 1)
		line(what, w);
}

static void log_keys(const struct gg_input_state *in)
{
	char buf[96] = "keys";
	size_t i;
	const struct {
		int on;
		const char *name;
	} keys[] = {
		{ in->move_left, " left" }, { in->move_right, " right" },
		{ in->jump, " up" }, { in->crouch, " down" },
		{ in->light_atk, " fast" }, { in->heavy_atk, " strong" },
		{ in->ranged_atk, " ranged" }, { in->power_atk, " art" },
		{ in->roll, " roll" }, { in->dash, " dash" },
		{ in->parry, " parry" }, { in->heal, " heal" },
		{ in->confirm, " enter" }, { in->retry, " retry" },
		{ in->class_menu, " class" }, { in->quit, " quit" }
	};

	for (i = 0; i < sizeof(keys) / sizeof(keys[0]); i++) {
		if (keys[i].on)
			strncat(buf, keys[i].name, sizeof(buf) - strlen(buf) - 1);
	}
	if (strlen(buf) > 4)
		line(buf, NULL);
}

void gg_session_frame(const char *screen, const struct gg_input_state *in,
		      const struct gg_world *w)
{
	static int frame;
	static int hits;
	static int phase;

	if (log_level() < 1)
		return;
	if (w && w->player.hits_taken > hits)
		gg_session_event("hit", w);
	if (w && w->boss.phase > phase && w->boss.phase > 1)
		gg_session_event("enraged", w);
	hits = w ? w->player.hits_taken : 0;
	phase = w ? w->boss.phase : 0;
	if (log_level() < 2)
		return;
	log_keys(in);
	if (frame++ % 15 == 0)
		line(screen, w);
}

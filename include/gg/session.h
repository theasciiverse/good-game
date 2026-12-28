#ifndef GG_SESSION_H
#define GG_SESSION_H

#include "gg/term.h"
#include "gg/world.h"

/*
 * Session log on stderr. LOG_LEVEL=info has the fights and what happened in
 * them; debug adds the keys and the state twice a second. Without LOG_LEVEL
 * nothing is written.
 */
void gg_session_event(const char *what, const struct gg_world *w);
void gg_session_frame(const char *screen, const struct gg_input_state *in,
		      const struct gg_world *w);

#endif /* GG_SESSION_H */

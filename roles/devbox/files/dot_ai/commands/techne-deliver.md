---
description: Deliver a ticket from intake to acceptance with the ticket-delivery skill
argument-hint: "<TICKET-KEY>"
---

Load the `ticket-delivery` skill and run it for the ticket `$ARGUMENTS`.

1. If `$ARGUMENTS` is empty or is not a ticket key, ask for the key and stop.
2. Start or resume the run: `state.py init $ARGUMENTS`, then `stage_next.py $ARGUMENTS`, and
   follow the skill's loop from the action it reports. A refused step (a gate that is still
   closed, a single-file note, a duplicate note) is reported to the user with what it waits for.
3. Stop at every gate, wait and block with one self-contained message in the profile's chat
   language, after writing `next-session.md` and the note's `## Next step`.

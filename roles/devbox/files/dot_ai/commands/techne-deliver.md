---
description: Deliver a ticket from intake to acceptance with the ticket-delivery skill
argument-hint: "<TICKET-KEY>"
---

Load the `ticket-delivery` skill and run it for the ticket `$ARGUMENTS`.

1. If `$ARGUMENTS` is empty or is not a ticket key, ask for the key and stop.
2. Start or resume the run: `state.py init $ARGUMENTS`, then `state.py show $ARGUMENTS`, and
   continue from the stage it reports. A refused step (a gate that is still open, a single-file
   note, a duplicate note) is reported to the user with what it waits for.
3. Follow the skill's stages and gates. Stages it marks as pending are done by hand with the
   skill it names, or stop the run with a report.

"""Behaviour evals: run eval cases against the Claude Code rules deployed from a git ref.

Authentication: every run gets a throwaway HOME and CLAUDE_CONFIG_DIR, which cuts
Claude Code off from the operator's login. On macOS that login lives in the login
Keychain item ``Claude Code-credentials``; the Keychain search list is read from
``$HOME/Library/Preferences``, so under a throwaway HOME the login keychain is not
searched at all, and a set CLAUDE_CONFIG_DIR also renames the item it looks for.
The runner therefore hands Claude Code a credential through the environment, which
Claude Code ranks above any Keychain login: ``ANTHROPIC_API_KEY`` or
``CLAUDE_CODE_OAUTH_TOKEN`` when already exported, otherwise the long-lived token
printed by ``claude setup-token`` and stored once in the login Keychain item
``devbox-claude-eval-token`` (account ``$USER``). The runner reads that item under
the real HOME and passes it only to the child processes; nothing is written to disk.
"""

import sys
from pathlib import Path

# The throwaway-home guards live beside the live engine tests and are shared, not copied.
_LIVE_TESTS = str(Path(__file__).resolve().parents[2] / "tests" / "live")
if _LIVE_TESTS not in sys.path:
    sys.path.append(_LIVE_TESTS)

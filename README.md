# devbox-setup

Ansible-based developer workstation setup. Automates installation of packages, dotfiles, shell config, and Claude Code agent infrastructure.

## Supported OS

- macOS (Darwin) — primary
- Ubuntu (Linux)

## Quick Start

```bash
make init       # Bootstrap (macOS: Homebrew, Ansible, collections)
make personal   # Full run with the personal profile
make work       # Full run with the work profile
```

On the very first run, `make personal`/`make work` prompts once for the sudo/login password and once for the SSH key passphrase (both stored in the macOS login Keychain as `devbox-sudo` and `devbox-ssh-passphrase`). Subsequent runs are non-interactive.

A profile is mandatory: bare `make run` / `make check` fail with `PROFILE is required`. Use the per-profile wrappers below.

## Commands

| Command | Description |
|---------|-------------|
| `make personal` | Full setup with personal profile: installs and upgrades managed packages |
| `make work` | Full setup with work profile: installs and upgrades managed packages |
| `make dev-personal` | Deploy to `../debug/dotfiles` with personal profile |
| `make dev-work` | Deploy to `../debug/dotfiles` with work profile |
| `make check-personal` | Dry-run with personal profile |
| `make check-work` | Dry-run with work profile |
| `make check-dev` | Dry-run in dev_mode (override vars, no sudo/keychain) |
| `make lint` | Syntax-check + ansible-lint + semantics + typecheck |
| `make lint-ansible-semantics` | Static catch for set_fact intra-task self-references |
| `make validate-claude` | Validate agent/skill cross-references |
| `make eval-behaviour-compare` | Run the skill and rules behaviour eval cases as real Claude Code sessions against the rules of `EVAL_BASELINE` (`master`) and `EVAL_CANDIDATE` (`HEAD`), and fail when a case's pass rate drops; `make eval-behaviour EVAL_REF=<ref>` runs one ref. Opt-in; each case runs in a throwaway home with telemetry stripped, the agent under `acceptEdits` with an allowed-tools list. The credential is `CLAUDE_CODE_OAUTH_TOKEN` or `ANTHROPIC_API_KEY`, else the Keychain item `devbox-claude-eval-token` (see `scripts/behaviour_evals/__init__.py`); `scripts/behaviour-evals.py run --list` prints the cases |
| `make sync-upstream-docs` | Refresh the [FPF, Narrative and Engineering DPF bundle](roles/devbox/files/dot_ai/skills/fpf-thinking/references/bundle-index.md) from one upstream commit; use `ARGS='--check'` for a read-only comparison |
| `make otelbox-edge-config` | Set the edge collector's remote endpoint + ingestion token (`ONLY=endpoint\|token`) |
| `make otelbox-edge-test` | Liveness + delivery smoke for the edge collector (also runs after `make personal`/`work`) |
| `make langfuse-config` | Seed or rotate the Langfuse API keys for the personal profile's `langfuse` Claude Code skill (login Keychain) |
| `make go-proxy-verify` | Prove the private Go module proxy client end to end (needs an existing `tamias login`) |

Add `V=1` through `V=4` for verbosity. Pass extra Ansible variables via `EXTRA_VARS='-e foo=bar'` (e.g. `--tags`: `make personal EXTRA_VARS='--tags packages'`).

A provisioning run upgrades what it manages, not only installs it: Homebrew formulae and casks, npm globals, Go tools, uv tools, App Store apps, the Rust toolchains, the opam `default` switch and the SWI-Prolog `lsp_server` pack go to their latest release. Every outdated Homebrew formula is upgraded, not only the listed ones: upgrading a listed formula can upgrade a shared library under an unlisted one, and Homebrew rebuilds such dependents only when the whole installation is upgraded. Casks are not upgraded greedily, so apps that update themselves keep doing so. Pinned artefacts (kubectl, Weaver, js-debug, Rift, TLA+, Tamias, the otelbox edge) follow their pins; Renovate proposes bumps of the kubectl default, Weaver, js-debug, Rift and the otelbox edge. For an install-only run, switch upgrading off: `make personal EXTRA_VARS='-e devbox_upgrade_mode=false'`.

## Configuration

### Secrets (macOS Keychain)

`devbox-sudo` and `devbox-ssh-passphrase` are seeded automatically on first `make personal`/`make work`; the personal-only `devbox-langfuse` pair is seeded by `make langfuse-config`, and `make personal` fails at the Claude settings reconcile until it is:

| Slot | Contents | Consumers |
|---|---|---|
| `devbox-sudo` | Login/sudo password | `scripts/with_sudo_keepalive.sh` (primes `sudo -v`); `ansible.cfg` `become_password_file`; Homebrew cask `sudo_password:` (via `devbox_sudo_password` var) |
| `devbox-ssh-passphrase` | SSH key passphrase | `roles/devbox/tasks/prepare_user.yml` (key generation); `configure_ssh_keychain.yml` (writes `SSH: <path>` slot for `ssh-add --apple-load-keychain`) |
| `devbox-langfuse` (accounts `public-key`, `secret-key`) | Langfuse API key pair | `scripts/ai-config apply claude --profile personal` writes them into `~/.claude/settings.json` `env` for the `langfuse` skill |

Rotation:

```bash
make sudo-reseed              # after changing macOS login password
make ssh-passphrase-reseed    # after changing/regenerating SSH passphrase
make secrets-init             # reseed both (idempotent -U)
make langfuse-config          # seed or rotate the Langfuse key pair (personal)
```

Inspect existing slots via `security find-generic-password -s devbox-sudo` (or `-s devbox-ssh-passphrase`). The first read from any subprocess triggers a one-time Keychain ACL dialog — click "Always Allow" to grant `security` silent access thereafter.

### Profiles

Profiles select per-machine configuration:

```bash
make personal   # Personal laptop
make work       # Work laptop
```

Current per-profile differences:

| | `personal` | `work` |
|---|---|---|
| Projects dir | `$HOME/Projects` | `$HOME/Work` |
| Container runtime | `docker-desktop` | `orbstack` |
| Extra MCP servers | `clickstack` (HTTP, `https://clickstack.abrosimov.tech/api/mcp`; Pocket token from `tamias mcp-headers`) | `atlassian` (HTTP) |
| Langfuse skill access | `LANGFUSE_HOST`, Keychain API keys, sandbox domains for `langfuse.abrosimov.tech` and `langfuse.com` | none |
| Skills not deployed (`devbox_ai_profile_exclude`) | `schema-first-pydantic` | `schema-first-protobuf` |

`devbox_ai_profile_exclude` (`agents` and `skills` lists) names agents and skills a profile never deploys, independent of lean mode; Claude Code and Antigravity honour both lists, Codex skills only.

### System-Level macOS Tweaks

On Darwin, the playbook also codifies the manual steps previously kept in personal notes via `roles/devbox/tasks/darwin/configure_macos_basics.yml`:

- Touch ID for `sudo` (persisted in `/etc/pam.d/sudo_local` across system updates)
- `pmset -a disablesleep 1` — keeps the Mac awake when the lid is closed (clamshell workflow)
- `DevToolsSecurity --enable` — no password prompt when attaching a debugger

HiDPI for external displays is handled by installing [BetterDisplay](https://github.com/waydabber/BetterDisplay) as a Homebrew cask.

`tasks/darwin/configure_macos_defaults.yml` also moves the global menu shortcut for Minimise (`Minimize` and `Minimise`, `devbox_macos_menu_key_equivalents`) from `Cmd+M` to `Ctrl+Opt+Shift+Cmd+M`, so `Cmd+M` is free for apps. It writes `NSUserKeyEquivalents` with `defaults write -g … -dict-add`, keeping entries the repo does not own, and reads the value back; running apps pick it up when restarted. kitty no longer maps `Cmd+M`.

### Local Overlay

Laptop-only files that should not be committed go into `roles/devbox/local/`. This directory is gitignored and mirrors `roles/devbox/files/`. Files deploy **after** the main pass, so they override repo-managed ones.

```
roles/devbox/local/.config/fish/functions/kstg.fish
→ deployed to ~/.config/fish/functions/kstg.fish
```

### AI Engine CLIs

All three engine CLIs come from Homebrew casks declared in `devbox_brew_secondary_casks` — `claude-code@latest` (`claude`), `codex`, and `antigravity-cli` (`agy`) — so one mechanism installs them, `make personal` / `make work` keeps them current (`antigravity-cli` declares `auto_updates`, so brew leaves its updates to agy itself), brew verifies each download's checksum, and `make audit-brewfile-all` includes them in the CVE scan that `.github/workflows/brew-audit.yml` runs.

The `@latest` suffix selects upstream's latest release channel. The plain `claude-code` cask tracks the stable channel instead, which runs roughly a week behind and can be too old for a model that has just launched. Anthropic's own documentation calls its `curl | bash` native installer the recommended route, and its single advantage over a package manager is background auto-updates — which `devbox_shell.env` switches off anyway by setting `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` (confirm with `claude doctor`, which reports `Auto-updates: disabled (set by env: …)`). With auto-updates off, whoever installs the binary owns its version, so brew is the better owner here.

**Migrating a machine that still has the native install.** `devbox_shell.path_prepend` puts `~/.local/bin` ahead of `/opt/homebrew/bin`, so a leftover native launcher shadows the cask and the two versions drift apart. `install_from_brew_secondary.yml` removes it on the next run, but only once `/opt/homebrew/bin/claude` exists, so no machine is left without a `claude`. Only binaries are removed; settings and history in `~/.claude` are untouched. To do it by hand:

```bash
rm -f ~/.local/bin/claude && rm -rf ~/.local/share/claude
```

## Tool Documentation

Keybindings and usage for each tool:

- [Neovim](roles/devbox/files/.config/nvim/README.md) — LSP, completion, navigation, testing, debugging
- [Kitty](roles/devbox/files/.config/kitty/README.md) — layout-independent bindings, readline-on-cyrillic, smart Cmd+Q, session save/restore
- [Window manager](#window-manager-rift) — Rift, master-stack tiling with global workspaces
- [Fish](roles/devbox/files/.config/fish/README.md) — abbreviations, functions, plugins
- [Claude Config](roles/devbox/files/dot_claude/README.md) — Claude runtime, hooks, schemas, and templates
- [Codex Config](roles/devbox/files/dot_codex/README.md) — portable settings, global guidance, native agents, FPF references, and ownership boundaries

## Window Manager (Rift)

Rift ([acsandmann/rift](https://github.com/acsandmann/rift)) is the window
manager, installed and run by
`roles/devbox/tasks/darwin/configure_window_manager.yml`.

- **Install.** Rift.app goes to `~/Applications`, `rift-cli` to `~/.local/bin`,
  from the release pinned in `devbox_packages.rift` (version and the asset's
  sha256). Homebrew's Rift is refused: its upgrade hook restarts Rift without
  restoring the layout.
- **Service.** The LaunchAgent `local.rift` starts Rift with `--restore`, so the
  layout saved at the last clean exit comes back, and restarts it only after a
  crash. It exists only once Rift can run. An upgrade runs
  `rift-cli execute save-and-exit` before replacing the app.
- **Config.** `~/.config/rift/config.toml` is rendered from
  `roles/devbox/templates/darwin/.config/rift/config.toml.j2`: global
  workspaces 1–9, `master_stack` everywhere, workspaces 1–5 on the main display
  and 6–9 on the side one (`devbox_rift_display_main` / `_side`), every binding
  on one Super modifier (`devbox_rift_super`, default Ctrl+Opt, which
  Caps Lock sends through the Karabiner rule "Caps Lock → Control+Option"),
  except Cmd+Shift+Enter, which opens a new kitty window in the running instance
  (`--single-instance`, also set for Dock launches by kitty's
  `macos-launch-services-cmdline`). Super+Shift+B starts Zen with
  `MOZ_DISABLE_SAFE_MODE_KEY=1`, because the Option that Super holds would
  otherwise put it in troubleshoot mode. A running Rift
  is reloaded after a change; if it rejects the file, the previous one
  (`config.toml.prev`) is put back and the run fails.
- **Key help.** Super+/ opens a Hammerspoon overlay with tabs. Tab 1 lists the
  bindings of the deployed `config.toml`. Then comes one tab per app with a
  window on the current workspace (the active workspace on the display of the
  focused window, from `rift-cli query workspaces`), in Rift's window order
  with floating windows last. An app tab lists the app's windows there, with
  `[F]` on floating ones as in the bottom bar, above its menu shortcuts grouped
  by menu; kitty's tab shows the `map` lines of `kitty.conf` instead, grouped by
  its `#:` headings. The tab of the focused window's app opens first. If Rift
  does not answer within half a second, the frontmost app is the only app tab.
  While the overlay is open, ← / → and Tab / Shift+Tab switch tabs (wrapping
  round), 1–9 pick a tab, ↑ / ↓ and PgUp / PgDn scroll it, a click on a tab
  selects it, and Escape or Super+/ closes it. The Rift and kitty parts are
  rebuilt when their file changes. An app's menus are read in the background
  and cached per app version, in memory and under
  `~/.local/state/hammerspoon/keys-help/`, and warmed shortly after an app is
  activated, so a show is usually immediate; a tab that finds no cache says
  they are loading and fills them in when they arrive.
- **First start** takes two runs and one manual step, because Rift needs two
  things the playbook cannot give it in a running session:
  1. Run the playbook. It stores "Displays have separate Spaces" (Rift refuses
     to start without it) and prints that a new login is needed.
  2. Grant Accessibility to `~/Applications/Rift.app` in System Settings ›
     Privacy & Security › Accessibility (add it with "+"). Only the user (or
     MDM on a supervised Mac) can grant it. The grant survives Rift upgrades:
     every release is signed with the same certificate.
  3. Log out and back in, then run the playbook again. Rift is started. If it
     lacks the grant, it shows the system prompt and the playbook opens the
     Accessibility settings; turning Rift on within 30 s completes the start.
     If Rift does not answer within 40 s, its LaunchAgent is removed and the
     run prints why.
  While the start runs (up to about 45 s) no window manager is active, so run
  step 3 when that does not get in the way. Logs: `~/Library/Logs/rift.log`.
- **AeroSpace**, the window manager this repository used before Rift, is
  retired by the same task once Rift answers: it quits, its cask, its
  `~/.config/aerospace/` and `~/.local/state/aerospace-layouts/` and the
  `nikitabobko/tap` tap are removed. Until Rift answers it stays installed,
  and a failed first start of Rift puts it back, so a machine is not left
  without a window manager.

### Working with Rift by hand

Launch Rift with `open`, not by running its binary from a terminal: macOS
checks the permission of the app that launched the binary, which would be the
terminal.

```sh
open ~/Applications/Rift.app
~/.local/bin/rift-cli query displays    # display names for devbox_rift_display_*
~/.local/bin/rift-cli execute config reload   # after editing ~/.config/rift/config.toml
```

Edits to `~/.config/rift/config.toml` last until the next playbook run; keep
the ones worth having in the template.

## Keyboard Layouts (EN-Prog, RU-Prog)

The Kinesis Advantage360 firmware sends every symbol of its symbol layers as
Right Option (+ Shift, when the US symbol is on Shift) + the US key: `{` is
Right Option + Shift + `[`. EN-Prog and RU-Prog turn that into the US symbol in
both languages. They are copies of ABC and Russian – PC in which Option (+
Shift) + any of the 21 US symbol keys types the US symbol; every other key and
state, Command and Control included, types what the system layout types.

- **Source.** `roles/devbox/files/Library/Keyboard Layouts/Prog.bundle` is
  generated by `mechane-keylayout generate` (abrosimov/mechane, module
  `keylayout`) and committed, so every Mac gets the same layouts. Regenerate it
  after a macOS update changes ABC or Russian – PC.
- **Install.** `tasks/darwin/configure_keyboard_layouts.yml` copies the bundle to
  `~/Library/Keyboard Layouts/`, runs `mechane-keylayout enable` (installed from
  the `abrosimov/tap` tap), which enables EN-Prog and RU-Prog and disables the
  layouts in `devbox_keyboard_layouts_replaced` (ABC and Russian – PC; they stay
  installed), then `mechane-keylayout verify`. No administrator rights. If
  macOS has not seen the bundle yet, `enable` fails with "no installed input
  source": log out and back in, then run again.
  `make "$MNEMOSYNE_PERISTASEOS" EXTRA_VARS='--tags keyboard'` runs only this.
- **Switching.** The Karabiner rule "Tap Left/Right Command → English, Tap
  Left/Right Option → Russian" selects the layouts by input source ID
  (`tech.abrosimov.keylayout.enprog` / `.ruprog`). Import it from
  `assets/complex_modifications/` in Karabiner-Elements on each Mac:
  `karabiner.json` is seeded only when absent.
- **By hand on each Mac**, after the first run that installs the layouts:
  1. Karabiner-Elements › Complex Modifications: remove the rule "Tap
     Left/Right Command → English, Tap Left/Right Option → Russian", then Add
     rule and enable the same rule again; it now comes from the updated
     `assets/complex_modifications/macbook_keyboard_layout_select.json`.
  2. Hammerspoon › Reload Config: it remembers the layout of each open window
     and would otherwise switch those windows back to ABC or Russian – PC.
  3. If the run failed with "no installed input source", log out and back in,
     then run `make "$MNEMOSYNE_PERISTASEOS" EXTRA_VARS='--tags keyboard'`.
  4. `mechane-keylayout verify` prints `enabled` and `keys: ok` for both layouts.
- **kitty.** `macos_option_as_alt left`: left Option stays Alt, right Option
  reaches the layout and types the symbol.
- **Built-in keyboard.** Option + `[` types `[`, Option + Shift + `[` types `{`;
  the typographic characters macOS puts on Option are gone. Option + letter
  types what it typed before, without dead keys.
- **Rollback.** Enable ABC and Russian – PC in System Settings › Keyboard ›
  Input Sources, put the Karabiner rule back on `"language": "^en$"` /
  `"^ru$"`, set kitty to `macos_option_as_alt yes`, and delete
  `~/Library/Keyboard Layouts/Prog.bundle`.

## Status Bar (SketchyBar)

SketchyBar replaces the macOS menu bar, which is set to hide always
(`_HIHideMenuBar`, `AppleMenuBarVisibleInFullscreen` in
`roles/devbox/defaults/main/macos_defaults.yml`; running apps notice at the
next login). Rift's outer top gap is the bar height plus one, so tiled windows
stay below it.

- **Bar.** `~/.config/sketchybar/sketchybarrc` is a Lua script rendered from
  `roles/devbox/templates/darwin/.config/sketchybar/sketchybarrc.j2`
  (`devbox_sketchybar_height`, `devbox_sketchybar_font`). It declares the
  items and runs no update scripts. `tasks/darwin/configure_sketchybar.yml`
  runs it as a `brew services` service and reloads it after a change.
- **Look and mouse.** The workspaces, the load (edge, CPU, RAM) and the session
  (inbox, input source, battery, clock) each sit in a rounded pill. A workspace
  is outlined while the pointer is over it; a click switches to it, and
  scrolling over it switches to the next or previous one, at most once a
  second. A click on CPU or RAM opens Activity Monitor, one on the clock opens
  Calendar, one on the inbox opens its list ([Inbox](#inbox)).
- **Bottom bar.** A second SketchyBar instance
  (`~/.config/bottom_bar/sketchybarrc`, from
  `templates/darwin/.config/bottom_bar/sketchybarrc.j2`, height
  `devbox_bottom_bar_height`) shows the windows of the workspace each display
  shows, the focused one highlighted; a click focuses a window. On the right it
  shows the pub lease while `~/.local/state/pub-lease/lease.json` exists: the
  time left, `…` activating, `↺` restoring, `expired`, or `?` when the file
  cannot be read. SketchyBar names an instance after the binary it is started
  as, so the symlink `~/.local/bin/bottom_bar` → `sketchybar` makes the second
  one, run by the LaunchAgent `local.bottom-bar` (Homebrew's service runs only
  `sketchybar`). Rift's outer bottom gap is its height plus one.
- **Content.** Hammerspoon pushes everything the bar shows
  (`.hammerspoon/modules/bar.lua`):
  - workspaces 1–9, each on its own display, with its layout as one letter
    (`M` master_stack, `B` bsp, `S` stack, `T` traditional, `C` scrolling,
    `F` floating), highlighted when focused or visible, dim when empty;
  - an activity mark (yellow) on a hidden workspace where a window opened or a
    title's unread counter `(N)` / `[N]` grew; messengers never mark it, and
    the mark clears when the workspace is shown;
  - input source, the otelbox edge, CPU, RAM, battery and the clock on the
    right;
  - the otelbox edge item (`edge`, only where
    `devbox_packages.otelbox_edge.enabled` is true, since the rc declares it
    only there): the fill of the fullest exporter queue, read every 15 seconds
    from `http://127.0.0.1:8888/metrics` (`otelcol_exporter_queue_size` over
    `otelcol_exporter_queue_capacity`, as `scripts/otelbox_edge/watch.py`
    computes it), yellow from 50 % and red from 80 %. A `stall` or `disk`
    marker appears when the watcher's `~/.local/state/otelbox/watch.json`
    records that alert, in the alert's colour; the bar leaves both judgements
    to the watcher and ignores a `watch.json` whose last run is more than
    15 minutes old. `✕`, dimmed, means `:8888` did not answer; `--`, dimmed
    and without markers, means no poll has finished yet or `:8888` answered
    without a finite exporter queue;
  - the inbox item (`inbox`), always shown: an inbox glyph and the number of
    entries in `~/.local/state/inbox/`, red when one of them is critical,
    yellow when one is a warning and neutral otherwise; the glyph alone, neutral,
    when the inbox is empty ([Inbox](#inbox)).

  Workspaces come from one long-running `rift-cli subscribe mach '*'`: each
  event triggers `rift-cli query workspaces`, and the model
  (`modules/bar_model.lua`) compares whole snapshots, because Rift's events
  name the active workspace rather than the window's. Every two seconds the
  workspaces are queried and both bars are pushed again, so a restarted
  bar refills itself. The subscriber does not notice a Rift restart (it
  blocks on Rift's Mach port), so a new Rift process gets a new subscriber.

## Inbox

Four background jobs report into a file inbox, `~/.local/state/inbox/`, to be read when convenient, rather than through macOS notifications: the [OpenBao daily backup](#openbao-daily-backup), the [otelbox edge watch](#otlp-telemetry-otelbox-edge), the [pub mode](#pub-mode) reconciler and the [drive backup](#drive-backup). The playbook creates the directory with mode `0700` (`tasks/install_configs.yml`), and a sender that finds it missing creates it the same way.

**Reading it.** The top bar's `inbox` item is always shown. While the inbox is empty it shows its glyph alone, in the neutral colour; otherwise it adds the number of entries and takes the colour of the worst of them: red when one is critical, yellow when one is a warning and neutral otherwise. Hammerspoon re-reads the directory on the bar's two-second tick. A click on the empty inbox briefly shows "Inbox is empty"; otherwise it opens a list, newest first, with each entry's title, source, the time it was last reported and, for a repeat, how many times it was. Choosing an entry shows its full text with **Dismiss**, **Open log** (when the entry names a log) and **Close**; **Dismiss all**, the last row of the list, deletes the entries the list showed. Dismissing deletes the entry's file only while it still holds the report shown: one its sender replaced in the meantime (a warning turned critical, a repeat) stays, to be read first. `rm ~/.local/state/inbox/*.json` deletes every entry from a shell. A file the bar cannot read as an entry is listed as "Unreadable inbox entry", so it can be dismissed too. A report a sender writes in the instant a dismissal deletes its entry can be lost, or continue the dismissed entry's count; the inbox takes no lock against that.

**Repeats.** A sender files each condition under a key of its own. Reporting it again replaces the entry, keeps the time it was first reported and counts the repeat, so a job that fails every day leaves one entry rather than one per day. When and how often to report stays each sender's own decision: the watch reports a level once until it clears, pub mode reports nothing an interactive terminal already shows. A sender that cannot write its entry says so in its log or on stderr, and its exit code does not change.

| Source | Key | Severity | Reported when |
|---|---|---|---|
| `openbao-backup` | `backup:<inventory_host>` | critical | the backup failed, or did not run because its log cannot be opened |
| `openbao-backup` | `config` | critical | the config exists but is invalid |
| `openbao-backup` | `crash` | critical | the script raised an unexpected error |
| `openbao-backup` | `secret-id:<inventory_host>` | warning; critical once expired | the automation secret ID expires within 14 days, has expired or never expires, or its lookup was `forbidden` |
| `openbao-backup` | `secret-id-status:<inventory_host>` | warning | the secret ID status file is over 3 days old, unreadable or malformed |
| `otelbox-edge-watch` | `queue_fill` | warning from 50 %, critical from 80 % | a signal queue fills |
| `otelbox-edge-watch` | `stall` | warning | a non-empty queue has sent nothing for 30 minutes |
| `otelbox-edge-watch` | `disk` | critical below 10 GiB free; warning when the WAL would fill the volume within 24 hours | the WAL volume runs out of space |
| `pub-lease` | `restored` | info | the reconciler ended a lease (expiry, the ceiling, a network change, a reboot) or completed an interrupted restoration |
| `pub-lease` | `ownership-lost` | warning | WARP was changed outside pub, so the lease was dropped |
| `pub-lease` | `policy-lost` | warning | WARP policy took over the mode, so the lease was dropped |
| `drive-backup` | `run` | critical | a `drive-backup run` failed |
| `drive-backup` | `config` | critical | a `drive-backup run` found the config invalid |

**Entry format.** This is the contract between the senders and the bar; each sender carries its own small writer, because they are deployed separately (`scripts/openbao-backup.py`, `scripts/otelbox_edge/inbox.py`, `roles/devbox/files/.local/bin/pub-lease.py`, `packages/drive-backup/src/drive_backup/inbox.py`), and the bar reads it in `.hammerspoon/modules/bar_inbox.lua`. An entry is one UTF-8 JSON object in the file `<source>-<digest>.json`, where `<digest>` is the first 16 hexadecimal digits of the SHA-256 of the source, a NUL byte and the key. A writer stages it in a file of mode `0600` whose name starts with a dot, in the same directory, and renames that over the entry, so a reader sees the old entry or the new one and never a partial one; readers take only the `*.json` files whose name does not start with a dot.

| Field | Type | Meaning |
|---|---|---|
| `version` | integer | `1` |
| `source` | string | the sender: `openbao-backup`, `otelbox-edge-watch`, `pub-lease` or `drive-backup` |
| `key` | string | the condition, chosen by the sender; with `source` it identifies the entry |
| `severity` | string | `info`, `warning` or `critical` |
| `title` | string | one line for the list |
| `body` | string | the whole report, including the steps that fix it |
| `log` | string or `null` | absolute path of the log with the details: the OpenBao backup's and pub mode's own logs, and the launchd logs of the edge watch and the drive backup (`~/Library/Logs/otelbox-edge-watch.log`, `~/Library/Logs/drive-backup.log`); `null` for an edge watch or drive backup run started from a shell |
| `first_seen` | integer | Unix time of the first report since the entry was last dismissed |
| `last_seen` | integer | Unix time of the latest report |
| `count` | integer | the number of reports since then, at least 1 |

## Pub Mode

### Why pub exists

Pub was created to work around Claude Code connectivity failures on a particular wifi network. The original network fault was not established; interference by a middlebox is a hypothesis, not a confirmed diagnosis. The requirement is a temporary alternative network path, with automatic restoration after leaving that network or reaching the time limit, so the workaround does not become a permanent VPN setting.

Pub controls Cloudflare WARP; it does not implement a VPN. The tunnel affects the machine, not just Claude. Claude is the original use case and the current connectivity probe target, but pub does not need Claude credentials or install Claude. It cannot guarantee that every application or existing connection survives a network change.

The current `warp+doh` mode sends IP traffic through WARP and lets WARP handle DNS over HTTPS. Pub selects WARP's WireGuard tunnel protocol because the affected wifi carries complete Anthropic request bodies through WireGuard while its MASQUE path resets larger uploads. The mode also addresses a subsequently observed fault: `tunnel_only` left the original network's DNS servers configured, but they stopped answering through the tunnel. IP connectivity and an HTTPS request with an explicit destination IP still worked. Docker's kernel UDP networking then exposed a separate local DNS-port conflict; its fix is described below.

For the source map, preserved contracts and release checks needed to distribute pub independently, see [Pub: purpose and package extraction](docs/design/pub-package-extraction.md). Extraction is planned after validation of the current change; no standalone package is available yet.

### Connectivity and verification

`pub on` verifies a complete unauthenticated 16 KiB upload to `api.anthropic.com` before reporting success: HTTP 401 is the expected application response, and curl must report the full request body as uploaded. A failed check triggers restoration of the captured WARP state. Existing `tunnel_only` leases remain restorable; an explicit `pub on` upgrades them to `warp+doh` over WireGuard while preserving their original restoration intent and twelve-hour ceiling.

`Port53Bound` means WARP cannot start its local DNS proxy because another service owns port 53. On macOS, Docker's kernel networking for UDP can make `mDNSResponder` occupy that port. Disable that Docker option and apply its restart at a suitable time; pub does not stop Docker or system DNS services. See [Cloudflare's DNS proxy troubleshooting](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/troubleshooting/client-errors/#cf_dns_proxy_failure).

In Docker Desktop, open **Settings → Resources → Network**, clear **Use kernel networking for UDP**, then apply and restart. The personal playbook also merges `KernelForUDP: false` into the existing `settings-store.json` before deploying pub, together with `OpenUIOnStartupDisabled: true`, so that Desktop starts without opening its window. It stops a running Desktop before the merge and restarts it afterwards, interrupting its containers; an already compliant configuration causes no restart. Other preferences are preserved. The work profile uses OrbStack and does not run this task. If Docker has never been launched, initialise it once and rerun the playbook; no partial first-run configuration is created.

Before deploying changes with `make personal` or `make work`, run these checks on the Mac that uses WARP:

```sh
make pub-preflight
make pub-e2e
```

`pub-preflight` leaves network settings unchanged and checks Docker's UDP setting when present, local port 53, WARP policy/state and DNS/HTTPS reachability. `pub-e2e` temporarily runs the repository's candidate controller directly from the checkout, checks a complete Anthropic upload with pub enabled, then verifies that `off` restores the original mode, tunnel protocol, protocol source, connection state and connectivity. It therefore tests the candidate before `make personal`; the installed controller is not used for the transition. The live test refuses an existing lease, takes the standard controller lock, requires the supervisor to be loaded, and keeps an isolated rollback snapshot for its guardian. A later run consumes any snapshot left by an interrupted or killed guardian before starting a new transition. Failures return a non-zero exit code. These commands are explicit rather than automatic deployment prerequisites because the live test switches the machine's network. They do not apply to a work machine without WARP.

Mocked controller tests and isolated Ansible deployment tests run through `make test-scripts test-deploy`; the live gate catches host DNS conflicts that those tests cannot reproduce. Its HTTPS probe checks transport availability, not an authenticated Claude conversation, and results apply to the current network and host configuration.

Pub mode does not set application proxy variables or run a `gost` bridge. Local services such as the OTLP collector at `127.0.0.1:4317` therefore remain direct rather than being sent through a loopback HTTP proxy.

### Usage

When `claude` breaks on bad wifi:

```fish
pub on       # Start a WARP lease, or re-home an existing one onto this network.
pub off      # End the lease early and restore the previous WARP state.
pub status   # Show WARP state and the remaining lease time.
```

The lease is machine-wide rather than tied to one fish session. A LaunchDaemon registered in the system domain runs the controller as the owning user and reconciles it every minute, including after the terminal which enabled it exits and after GUI logout. Sleep time counts towards both the renewal window and the twelve-hour ceiling below — `launchd` misses a `StartInterval` firing while the system sleeps, so a lease that outlived its window closes on the first reconcile after the lid opens. A reboot ends the lease and restores the captured WARP mode and connection state when the daemon next runs.

The lease only renews while the machine stays on the network it was taken out on. Each reconcile derives a network signature — a SHA-256 over the default route's router address and the gateway's ARP hardware address, read locally through `/usr/sbin/scutil` and `/usr/sbin/arp` with no root, no Location Services and no network request. macOS redacts the SSID from unprivileged callers, so the gateway is what identifies the network; the primary interface only locates the route and its ARP entry, so moving between wifi and a dock behind the same router stays the same network. A matching signature extends the lease to thirty minutes from that moment and never past a twelve-hour ceiling fixed at activation. A different signature is tolerated once and closes the lease on the second consecutive reconcile, roughly two minutes after leaving. A signature that cannot be read at all — asleep, link down, mid-DHCP — neither renews the lease nor counts against it, so the lease ages out on its own expiry rather than being dropped during a wifi roam. `pub on` re-homes an existing lease onto the current network without moving the ceiling; once the ceiling is reached the lease closes, and a deliberate `pub on` starts a new one.

Transitions nobody typed are announced. When the reconciler closes a lease itself — expiry, the twelve-hour ceiling, a network change or a reboot — completes an interrupted restoration, or loses ownership to a manual mode change or to WARP policy, it leaves an entry in the [inbox](#inbox), naming `~/Library/Logs/pub-lease.log`. The daemon runs as the owning user, so it writes the entry into that user's `~/.local/state/inbox/` directly. An entry that cannot be written is reported on stderr, which the daemon appends to the same log, and never changes the outcome of a lease operation. An operation whose stderr is a terminal posts nothing, because the same line is already on screen; an uneventful reconcile posts nothing at all.

Every new interactive fish shell prints one line whenever `~/.local/state/pub-lease/lease.json` exists, naming the phase the file actually records: active with the time remaining, activating, restoring, expired and awaiting the reconciler, or present but unreadable. The file's mere existence is not read as "the tunnel is on". The line parses the lease directly and never runs `pub-lease status` or `warp-cli`, whose two WARP daemon probes are far too expensive for every shell.

The controller is a self-contained Python 3.9+ standard-library program. The playbook verifies the macOS Command Line Tools interpreter before deploying or reloading the LaunchDaemon; no project virtual environment or third-party Python package is required at runtime.

A normal Ansible run for a profile that no longer manages Cloudflare WARP blocks new activations, boots out both the current LaunchDaemon and any legacy GUI LaunchAgent, restores any active lease, then removes their plist and the controller executable. The supervisor stops before the restoration so the sixty-second reconciler cannot re-enter halfway through it. If restoration fails, the supervisor, controller, and recovery metadata are retained for retry. Re-enabling the managed profile removes the block before deployment. Dev mode only reconciles its isolated debug tree and never changes the live supervisor or WARP state.

The controller keeps an immutable recovery snapshot beside its working lease metadata. If only the working file is damaged, `pub off` and the LaunchDaemon restore from that snapshot. If both files are unreadable, `pub off --force` disconnects a recognised pub tunnel and quarantines the metadata, but deliberately does not guess the lost previous WARP mode.

Changing the WARP mode or tunnel protocol manually ends controller ownership and leaves the selected settings unchanged. A manual disconnect while both lease settings still match pauses the tunnel without discarding the restoration snapshot; `pub on` reconnects it and `pub off` still restores the original state.

`pub on` captures the pre-lease mode, tunnel protocol and source, and connection state as the restoration intent. A `Connecting` status is given ten seconds to settle first. `Connected` and `Disconnected` are restored exactly; a degraded state (`Unable to connect`, or still `Connecting` after that budget) is reported on activation and later restored best-effort — the controller aims to reconnect but ends the lease even if the network still refuses, the reconnection is rejected outright, or the resulting status cannot be read, rather than holding the pub tunnel open forever. Restoring the mode and protocol, and confirming both afterwards, stays strict for every intent. `Registration Missing` and any status the controller does not recognise are refused outright.

`pub on` refuses to start while WARP forbids mode switching — the controller asks `warp-cli settings mode-switch-allowed` and reads a bare `true` as unlocked and a bare `false` as locked — because it could not guarantee restoration. Any other answer is an unreadable probe rather than a locked policy: the lease is retained, WARP is left alone and the operation fails, because a probe that cannot be classified must never be allowed to discard the only record of the mode to restore. If the policy really is locked during an active lease, the controller treats the policy as the new owner, leaves WARP unchanged, and removes its lease metadata instead of retrying forever. It leaves an advisory note behind, so a later `pub off` or `pub status` reports the mode that preceded the dropped lease and the mode WARP was actually left in — both read at the moment the lease was dropped, since an administrator may already have moved it — instead of claiming the mode is already off; nothing restores from that note. WARP's derived `always_on` setting reflects the current connection toggle and does not transfer ownership.

Interactive `pub on` and `pub off` operations wait up to ten seconds for another pub operation to release the controller lock, then report `another pub operation is already running` and exit 75 (`EX_TEMPFAIL`); the background reconciler does not wait. Pub gives changed WARP settings up to fifteen observations to become visible, activation up to 120 status probes, and interactive restoration up to sixty, printing progress on stderr only when it is a terminal — stdout carries the result alone, so scripted callers can match it. Background restoration also makes up to sixty probes in silence and retries on the next one-minute reconcile. Every `warp-cli` invocation has its own five-second timeout, so a stalled client cannot hold the controller lock indefinitely. The live-test guardian places an additional 120-second overall deadline around its independent fallback restoration. The controller rotates `~/Library/Logs/pub-lease.log` after it grows beyond 1 MiB, retaining one `.1` copy. Quarantined metadata is retained for at least seven days and removed by a later locked operation.

The first interactive shell after this upgrade removes every universal proxy variable still pointing to the legacy `127.0.0.1:8080` endpoint, then disables that migration permanently. Unrelated proxy settings are preserved. A `gost` process left by an already-running old shell is no longer used; close that shell or restart the machine to retire it.

## OTLP Telemetry (otelbox edge)

A durable local OpenTelemetry collector — Ansible-deployed, `launchd`-supervised, no brew — sinks agent telemetry at `127.0.0.1:4317` (gRPC) / `:4318` (HTTP), buffers it on disk across outages, and forwards to one remote gateway with `deployment.environment.name={profile}` stamped on every record. Langfuse transcript plugins use the separate traces-only listener at `127.0.0.1:14318/api/public/otel/v1/traces`; only that pipeline adds `otelbox.telemetry.class=llm`.

Wired: Claude Code CLI (`OTEL_*` env in `~/.claude/settings.json`), Codex CLI/app (`[otel]` managed from `dot_codex`), and Antigravity through the `agy` wrapper's standard OpenTelemetry environment variables.

### Where the collector comes from

Nothing is built here. The binary is the published [`abrosimov/otelcol-otelbox`](https://github.com/abrosimov/otelcol-otelbox) artefact — one collector serving the workstation `edge` and the server roles deployed by `remote_server_setup`. That repository owns the component set, release pipeline and reference profiles; this one owns the deployed edge profile, secrets, supervisor and machine-local values.

Version 2.x loads one self-contained `edge.yaml`. The binary and profile are upgraded together; v1 `base.yaml` layering is deliberately unsupported. The pin lives in `devbox_packages.otelbox_edge.version` and nowhere else — `otelbox-edge-test.py` reads it from there rather than repeating the literal.

| Path | Role |
|------|------|
| `~/.local/bin/otelcol-otelbox` | the pinned release asset, checksum-verified on download |
| `roles/devbox/files/.config/otelbox/edge/edge.yaml` | self-contained v2.3 edge profile adapted from the published profile |
| `~/.config/otelbox/edge/` | profile + wrapper + `endpoint.env`, as deployed |
| `~/.config/otelbox/edge/client/` | optional client-certificate pair (mode 0700), deployed from the gitignored overlay |
| `~/.local/state/otelbox/edge/` | the on-disk WAL (bbolt) |
| `~/Library/Logs/otelbox-edge.log` | service log, owned by the LaunchAgent `local.otelbox-edge` |

**Bumping the collector:** raise `devbox_packages.otelbox_edge.version`, reconcile `edge.yaml` with that release and run the playbook. The release already exists — there is nothing to build, tag or publish here.

Homebrew is not an installation path on a machine this playbook manages. The artefact publishes a formula for machines it does not, and installing both puts two copies on disk with `launchd` running the one Homebrew did not install — so the playbook fails outright if it finds a keg.

### Machine-local setup (once per machine)

Three values are not tracked in the repository. All are set by `make otelbox-edge-config` (add `ONLY=endpoint` / `ONLY=token` / `ONLY=cert` for just one; it needs a TTY):

- **Endpoint** (non-secret) — written to the gitignored overlay `roles/devbox/local/.config/otelbox/edge/endpoint.env` and live to `~/.config/otelbox/edge/endpoint.env`. Format: `OTELBOX_UPSTREAM_ENDPOINT=otel.example.com:443` — `host:port`, no scheme. The name is matched exactly by both the wrapper and the playbook's preflight; the v1 `OTELBOX_EDGE_ENDPOINT` is rejected.
- **Ingestion key** (secret) — stored in the login Keychain slot `otelbox-edge-token`. The wrapper materialises the complete `Bearer <token>` header as a mode-0600 file below macOS's per-user temporary directory because the collector watches a credential file for live rotation; the Keychain remains authoritative.
- **Client certificate** (optional, secret half) — an EC P-256 self-signed leaf generated *on this machine* by `ONLY=cert`, valid 825 days (`OTELBOX_CERT_DAYS` overrides). Both halves land in the gitignored overlay `roles/devbox/local/.config/otelbox/edge/client/` and live in `~/.config/otelbox/edge/client/`; Ansible's overlay copy preserves modes, so the key stays 0600 inside a 0700 directory. The private key is never sent anywhere — only `client.crt` is meant to travel to whoever configures the gateway front end, the same shape as an SSH public key.

The three repository utilities are self-contained Python 3.9+ programs and use
only the standard library. They run with the system interpreter; the project
virtual environment is not a runtime dependency. External macOS commands are
still used only at their operating-system boundaries (`security`, `scutil`,
`launchctl`, and `openssl`).

None is required for the playbook to succeed: without `endpoint.env` the service is not started and the run reports why, and without a certificate the bearer token simply remains the only credential. Exactly *one* half of a certificate pair is a hard error — `configtls` rejects a lone `cert_file` or `key_file`, so both the playbook and the wrapper refuse it rather than letting the collector fail at start.

```bash
make otelbox-edge-config           # remote endpoint (local overlay) + ingestion token (keychain)
make otelbox-edge-config ONLY=cert # generate the client-certificate pair into the overlay
make otelbox-edge-test             # binary, launchd service, :13133, :8888, OTLP round-trip, gateway delivery
```

Restart after changing the endpoint: `launchctl kickstart -k gui/$(id -u)/local.otelbox-edge`. Token changes update the watched header file and do not require a restart. A certificate needs one restart the first time — a collector that started without a pair holds empty paths for its lifetime — after which regenerations are re-read within `OTELBOX_UPSTREAM_TLS_RELOAD_INTERVAL` (1h) by polling, not instantly.

The client-certificate fields arrived with upstream 2.2.0, together with the gateway leg moving from gzip to **zstd**. That codec is safe only because both ends of the leg are the same binary — a gRPC codec has to be registered in the peer's build, not merely named in its configuration — so a gateway still on 2.1.x will not accept it. Override it with `devbox_packages.otelbox_edge.upstream_compression` (`gzip` / `none`), which renders into the LaunchAgent — not in `endpoint.env`, which is a strict one-line contract that both the wrapper and the preflight check reject a second line in.

`make otelbox-edge-test` also runs non-fatally at the end of `make personal`/`make work`. It requires the pinned version, probes `/status`, sends a local OTLP marker and fails on exporter send/enqueue failures, receiver refusals or any signal queue at 80% capacity.

The edge's own capacity metrics leave through the queue they warn about, so the LaunchAgent `local.otelbox-edge-watch` (`scripts/otelbox_edge/watch.py`, deployed to `~/.local/share/otelbox-edge-watch/`) warns on the laptop instead. Every five minutes it reads `:8888` and leaves an entry in the [inbox](#inbox) when any signal queue reaches 50% (warning) or 80% (critical), when a non-empty queue has sent nothing for 30 minutes (gateway unreachable), when the WAL volume has less than 10 GiB free (critical), or when the WAL has grown for at least 15 minutes at a rate that fills the volume within 24 hours (warning). Unused queue capacity is not a runtime alert: whether the profile's queues (`devbox_otelbox_edge_outage_hours` × 6 GiB plus 512 MiB) fit the free space on the WAL volume is reported by the playbook when it deploys the edge. Each level is reported once until it clears; an entry that cannot be written is logged and reported again on the next run. State lives in `~/.local/state/otelbox/watch.json`, the log in `~/Library/Logs/otelbox-edge-watch.log`. It is installed with the collector and removed when `devbox_packages.otelbox_edge.enabled` is false.

The v2 apply is a one-way cleanup: after the exact pinned binary, endpoint and Keychain credential pass preflight, Ansible stops `local.otelcol-edge` and removes its binary, configuration, LaunchAgent and WAL. No v1 backlog or rollback bundle is retained.

## Telemetry Tunnel (`otelbox`)

For viewing the SigNoz/ClickStack dashboards only — not part of the OTLP ingestion path above. The observability host keeps both browser UIs on loopback — only authenticated OTLP ingestion is published through the public edge. `otelbox` opens an SSH control master with the two forwards and launches the UIs:

```fish
otelbox              # tunnel up + open SigNoz and ClickStack in the browser
otelbox up --no-open # tunnel up, no browser
otelbox status       # the same table on its own
otelbox down         # ssh -O exit through the control socket
otelbox signoz       # ensure the tunnel, open one UI only
otelbox clickstack
```

Every invocation ends with the same summary, so the ports never have to be remembered:

```
  tunnel      user@telemetry.example.com up             ~/.ssh/otelbox.sock
  SigNoz      http://127.0.0.1:18080     listening      traces / metrics / logs
  ClickStack  http://127.0.0.1:28080     listening      HyperDX: logs / sessions
```

The state column is a live `nc -z` probe of each forwarded port, not an assumption from the tunnel being up.

The tunnel is a control master at `~/.ssh/otelbox.sock`, so `down` is an explicit `ssh -O exit` rather than a `pkill` pattern, and a second `otelbox up` reuses the existing session instead of stacking processes. `ExitOnForwardFailure=yes` makes a busy local port a hard failure instead of a tunnel with no working forwards.

### Configuration

The SSH destination is machine-local — this repository is public:

```
roles/devbox/files/.config/otelbox/tunnel.env.example  # committed template
roles/devbox/local/.config/otelbox/tunnel.env          # real values, gitignored
→ deployed to ~/.config/otelbox/tunnel.env by `make local-push`
```

```
OTELBOX_TUNNEL_HOST=user@telemetry.example.com
#OTELBOX_SIGNOZ_PORT=18080
#OTELBOX_CLICKSTACK_PORT=28080
```

Ports default to `18080` (SigNoz) and `28080` (ClickStack) and only need overriding if the server-side loopback publications change.

## Go Module Proxy (Athens behind Tamias)

Every Go module fetch goes through the private proxy at `https://go.abrosimov.tech`, authenticated by the [Tamias](https://github.com/abrosimov/tamias) credential helper. There is no `direct` and no public mirror in the chain.

**Installation.** `tasks/darwin/install_tamias.yml` installs the release pinned in `devbox_packages.tamias` (`defaults/main/packages.yml`) to `~/.local/bin/tamias`. It uses the already authenticated `gh` CLI and admits only a published, immutable release with exactly one asset for the machine's architecture. The asset is staged in a temporary directory and checked with `gh release verify-asset`. Its digest must also equal the one the release reports, and only then is it swapped into place atomically. No checksum is declared here: the immutable release attestation is the integrity authority. Any failure fails the run and leaves the previously installed binary untouched. There is no fallback to a source build, `go install`, Homebrew or an unchecked download.

**Client profiles.** `tasks/darwin/configure_tamias_client.yml` copies `roles/devbox/local/tamias/config.json` from the gitignored local overlay to `~/Library/Application Support/tamias/config.json` (directory `0700`, file `0600`). The file names the proxy, the OIDC issuer, client and scope; without it `tamias login` and `tamias goauth` fail with "credential proxy URL is required". A run with Tamias enabled and no overlay file fails. The generic overlay copy skips `local/tamias/`. Example:

```json
{
  "credential_profiles": [
    {
      "ecosystem": "go",
      "proxy_url": "https://go.example",
      "issuer": "https://identity.example",
      "client_id": "go-proxy-developer-cli",
      "resource": "https://go.example",
      "scope": "go:read",
      "authentication_method": "device"
    }
  ]
}
```

**Go client.** `tasks/darwin/configure_go_module_proxy.yml` writes `GOAUTH=<home>/.local/bin/tamias goauth`, `GOPROXY`, `GONOPROXY=none`, `GONOSUMDB` and `GOSUMDB` into the user's `go env` file, rewriting only keys that diverge. Tamias, its client profiles and the go env are set up before the Go tools step, because from then on every module fetch, `go install` included, needs a Tamias credential.

**On/off switch.** `devbox_packages.tamias.enabled` controls the whole client. Its value is the profile variable `devbox_tamias_enabled`: `false` in `defaults/main/core.yml`, `true` in `profiles/personal.yml`, so only the personal profile uses the private proxy. When it is `false`, the Tamias step is skipped. The Go step removes, with `go env -u`, every line of the `go env` file that is exactly what it would write when enabled, so Go falls back to its defaults. Lines with any other value are left alone. The installed binary and any Keychain credential stay where they are.

**Credentials.** Sign-in is interactive and never part of `make personal`/`make work`. Run `~/.local/bin/tamias login` once, then check the whole chain:

```sh
make go-proxy-verify
```

It requires the persisted go env to match the contract and an existing usable credential. It then downloads one public and one private module through the proxy into a throwaway `GOMODCACHE`, with VCS access disabled. Tamias has no credential-status command and `tamias goauth` prints the bearer token, so the credential check discards the helper's output and keeps only its exit status.

## Drive Backup

A weekly LaunchAgent (`local.drive-backup`, Friday→Saturday night at 03:00) archives a set of directories — `~/.claude`, `~/.codex`, `~/.gemini`, plus any under `$AION_AUTOPOIESEON` — into the `drive` repository at `$AION_AUTOPOIESEON/drive/base`, then commits and pushes. The tool is the standalone uv project [`packages/drive-backup`](packages/drive-backup/README.md) (stdlib-only, Python 3.14), kept self-contained so it can move to its own repository.

**Switch it on per machine** by putting the list of directories in the local overlay; the playbook installs the agent only when this file exists, and removes it when it does not:

```sh
cp roles/devbox/files/.config/drive-backup/config.toml.example \
   roles/devbox/local/.config/drive-backup/config.toml
$EDITOR roles/devbox/local/.config/drive-backup/config.toml
make drive-backup-push     # or a full make personal / make work
make drive-backup-now      # optional: run once now; tail -f ~/Library/Logs/drive-backup.log
```

Layout in the repository: `<YYYY-MM>/<profile>_<name>_<YYYY-MM-DD>.tar.zst`, with the profile from `$MNEMOSYNE_PERISTASEOS`. Each run also commits `<YYYY-MM>/<profile>_backup_<YYYY-MM-DD>.log`, including runs that fail, so failures are visible from any clone. Only a failure that leaves no usable repository (missing, dirty, detached) stays local, in `~/Library/Logs/drive-backup.log`. Every failed run, and a run that finds the config invalid, also leaves an entry in the [inbox](#inbox) with the error. Old archives are never deleted by the tool.

Every scheduled or manual run immediately archives every configured directory without inspecting running processes. These are fuzzy snapshots: a file that grows while being read is silently truncated to the size recorded in its tar header; a file that shrinks is zero-padded and logged; and a file that vanishes or cannot be read is skipped with a warning. An incomplete session is acceptable and never delays the rest of the backup.

Prerequisites in the drive repository: `*.tar.zst` must be LFS-tracked (`*.tar.zst filter=lfs diff=lfs merge=lfs -text` in `.gitattributes`), and the LFS filters must be configured (`git lfs install`). The tool refuses to commit an archive that would bypass LFS. It runs git with `core.hooksPath=/dev/null` and uploads LFS objects itself with `git lfs push`, so the global hooks path set up by this repository doesn't block uploads.

## OpenBao Unattended Unseal

The personal OpenBao server starts sealed after every restart. A LaunchAgent (`local.openbao-unseal`, at load and every 5 minutes) runs [`scripts/openbao-unseal.py`](scripts/openbao-unseal.py) with the system Python: it reads the unseal key from the login Keychain and writes it to the stdin of an SSH session to the server's dedicated unseal account, whose forced command submits it only while OpenBao is sealed and answers with one JSON line. Each run appends one timestamped line to `~/Library/Logs/openbao-unseal.log`. launchd skips intervals while the Mac sleeps, so after a wake the next run comes within 5 minutes; there is no separate wake trigger.

It is installed only when both switches are on: the profile variable `devbox_openbao_unseal_enabled` (true in `profiles/personal.yml` only) and the local-overlay config. A run with either off boots the agent out and removes it; the SSH key stays. The destination is never in this repository: host, account and port live only in the gitignored overlay, read at run time.

```sh
cp roles/devbox/files/.config/openbao-unseal/config.json.example \
   roles/devbox/local/.config/openbao-unseal/config.json
$EDITOR roles/devbox/local/.config/openbao-unseal/config.json
make openbao-unseal-push   # or a full make personal
```

The config keys are `ssh_host` (the address or `~/.ssh/config` alias whose host key is already in `~/.ssh/known_hosts`; SSH runs with `StrictHostKeyChecking=yes` and never learns a new key), `ssh_user`, the optional `ssh_port`, and `inventory_host` (the server's inventory host name, which names the Keychain item). SSH offers only the hybrid post-quantum key exchanges the server enforces (`KexAlgorithms=mlkem768x25519-sha256,sntrup761x25519-sha512,sntrup761x25519-sha512@openssh.com`), so a server that stops offering them fails the run instead of falling back to a classical exchange.

The first enabled run generates `~/.ssh/openbao_unseal_ed25519` (ed25519, no passphrase, mode 0600; never overwritten) and prints its public key. Add the contents of `~/.ssh/openbao_unseal_ed25519.pub` from each Mac to the server inventory variable `openbao_unseal_authorized_keys` and deploy the server. Then store the unseal key in the Keychain (prompted, so it never reaches the shell history):

```sh
security add-generic-password -s openbao-unseal-<inventory_host> -a openbao -w
make openbao-unseal-now    # run once; tail ~/Library/Logs/openbao-unseal.log
```

A Mac without the Keychain item logs `nothing to do` and exits 0.

The personal profile also installs the OpenBao CLI (`bao`, Homebrew formula `openbao`, listed in `devbox_extra_brew` in `profiles/personal.yml`); the server repository's `make openbao-login` uses it. The work profile does not install it. `age`, which the server repository's `init-openbao`, `install-openbao-unseal-key` and `rewrap-openbao-unseal-key` use, comes from `devbox_brew_secondary` in both profiles.

### Break-glass age identities

The server keeps a break-glass copy of the unseal key encrypted to age recipients (`vault_openbao_unseal_age_recipients` in the server repository). Until that copy moves to the YubiKeys it is encrypted to software identities:

- **This Mac's identity.** While `devbox_openbao_unseal_enabled` and `devbox_openbao_age_identity_enabled` are both on (personal only), a run generates `~/.config/age/openbao-unseal.key` (mode 0600 in a 0700 directory; never overwritten, because the copy is encrypted to it) and prints its recipient. It does not need the local-overlay config, so it exists before the server is initialised. `make openbao-unseal-push` creates it too, once `age` is installed.
- **The offline identity.** `make openbao-offline-age-key` prints a fresh identity to the terminal and writes nothing to disk. Save its `AGE-SECRET-KEY-…` line as a new item in Passwords (iCloud Keychain), add its public key to the recipients, and clear the terminal's scrollback.

Once the copy is re-encrypted to the YubiKeys (`make rewrap-openbao-unseal-key` in the server repository), set `devbox_openbao_age_identity_enabled: false` in `profiles/personal.yml`: the next run removes this Mac's identity. Delete the offline item from Passwords by hand.

## sops age key

`sops` is installed on both profiles (`devbox_brew_secondary`). While `devbox_sops_age_key_enabled` is on (work profile; off in the role defaults), a run generates this Mac's age key at `~/Library/Application Support/sops/age/keys.txt`, the path sops reads on macOS when `XDG_CONFIG_HOME` is unset. The key file has mode 0600 inside a 0700 directory. An existing key is never overwritten, and switching the variable off leaves the key in place, because files encrypted to it cannot be decrypted without it. To manage the key on the personal laptop as well, set `devbox_sops_age_key_enabled: true` in `profiles/personal.yml`. A run limited to this step: `make work EXTRA_VARS='--tags sops'`.

Each run prints the key's public half (`age1…`). sops encrypts a file's data key to every recipient listed for that file in the repository's `.sops.yaml`, so this Mac can decrypt only files encrypted while its public key was on that list:

```yaml
creation_rules:
  - path_regex: secrets/.*\.yaml$
    age: >-
      age1colleague...,
      age1thismac...
```

After the public key is added, someone who can already decrypt runs `sops updatekeys <file>` on each existing file to re-encrypt its data key to the new list. The private key never leaves this Mac; back it up separately if this Mac is its only holder.

## OpenBao Daily Backup

A LaunchAgent (`local.openbao-backup`, daily at 13:00; launchd runs a slot missed while the Mac slept on the next wake) runs [`scripts/openbao-backup.py`](scripts/openbao-backup.py) with the system Python. The script runs `task sys:providers:openbao:backup HOST=<inventory_host>` in the server repository's checkout, which takes the Raft snapshot, downloads it to `~/Backups/openbao/<inventory_host>/`, verifies it and prunes snapshots older than 7 days; the agent only schedules the run. Each run appends a start line, the task's output and a result line with the exit code to `~/Library/Logs/openbao-backup.log`; a run that takes over 15 minutes is stopped and logged as failed.

After every run, failed or not, the script also reads `~/Backups/openbao/<inventory_host>/automation-secret-id.json`, which the server repository's backup writes with the time of its check (`checked_at`), the result of its lookup of the automation secret ID (`lookup`: `ok` or `forbidden`) and the secret ID's expiry (`expires_at`, or `null` for none). Each problem below leaves an entry in the [inbox](#inbox) and, unless the log itself is unwritable, is written to the log; both carry the full steps, and the entry names the log. Run the `task` commands in the server repository's checkout, in the order given, each with `HOST=`: without it the server repository's tasks act on their default host. `reconcile-automation-policy` and `rotate-automation-secret-id` each take their own break-glass token and revoke it when they finish:

| Event | What to do |
|---|---|
| The backup failed: the task exited non-zero, timed out or was stopped by a signal, `task` was not found or could not start, or the checkout has no `Taskfile.yml` | Read `~/Library/Logs/openbao-backup.log` |
| `task` exited with 200: the backup task, or a task it calls, does not exist | Find the current name with `task --list-all` in the checkout; if the backup task was renamed, set `BACKUP_TASK` in `scripts/openbao-backup.py` and run `make openbao-backup-push` |
| The script itself raised an unexpected error | Read the traceback in `~/Library/Logs/openbao-backup.log`, the agent's stderr |
| The config exists but is invalid | Fix `~/.config/openbao-backup/config.json` (its local-overlay source) and read the log |
| The log cannot be opened: the backup did not run | Check that `~/Library/Logs` exists and is writable; the inbox entry carries the reason |
| The secret ID expires within 14 days or has expired | `task sys:providers:openbao:rotate-automation-secret-id HOST=<inventory_host>` |
| The secret ID never expires | `task sys:providers:openbao:reconcile-automation-policy HOST=<inventory_host>` (it pins the role's `secret_id_ttl`, so the next ID expires), then `task sys:providers:openbao:rotate-automation-secret-id HOST=<inventory_host>` |
| The lookup was `forbidden` | `task sys:providers:openbao:reconcile-automation-policy HOST=<inventory_host>` |
| The status file's `checked_at` is over 3 days old: the backups have stopped checking | Read the log for the failed runs |
| The status file is unreadable or malformed | Read the log for the reason |

A missing status file (a server checkout that does not write it yet) is only logged. A Mac without the config stays silent. An inbox entry that cannot be written is logged, or written to stderr when the log is unusable or the script crashed, and does not change the run's exit code.

It is installed only when both switches are on: the profile variable `devbox_openbao_backup_enabled` (true in `profiles/personal.yml` only) and the local-overlay config. A run with either off boots the agent out and removes it; snapshots and the log stay.

```sh
cp roles/devbox/files/.config/openbao-backup/config.json.example \
   roles/devbox/local/.config/openbao-backup/config.json
$EDITOR roles/devbox/local/.config/openbao-backup/config.json
make openbao-backup-push   # or a full make personal
make openbao-backup-now    # run once; tail ~/Library/Logs/openbao-backup.log
```

The config keys are `checkout` (the absolute path of the server repository's checkout, `~` allowed; it must hold `Taskfile.yml`) and `inventory_host` (the server's inventory host name). The agent runs with what a login session gives it and nothing else: Homebrew's `task` and `uv` on `PATH`, the login ssh-agent with the key that reaches the server's administrator account, the server's host key in `~/.ssh/known_hosts`, and the server repository's Ansible Vault password in the login Keychain. Nothing in a run may prompt; a missing one fails the run and shows in the log.

## Testing

```bash
make test       # Run all validation tests
make test-json  # Validate JSON configs and schemas
make test-fish  # Fish shell syntax check
make test-bash  # Bash script syntax check
make test-nvim  # Headless neovim config smoke test
```

### Interactive Neovim Testing

```bash
# Symlink repo config to /tmp, launch isolated nvim
ln -sfn ~/Projects/devbox-setup/roles/devbox/files/.config/nvim /tmp/nvim-test
XDG_CONFIG_HOME=/tmp NVIM_APPNAME=nvim-test nvim
```

## TODO

- [ ] Move `prepare_user` and `install_configs` tasks to common directory
- [ ] Write tests
- [ ] Write CI for GitHub Actions
- [ ] Install Rosetta automatically (`sudo softwareupdate --install-rosetta`)

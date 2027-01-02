# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Ansible-based developer workstation setup tool that automates installation and configuration of development tools, dotfiles, and system preferences. Supports macOS (Darwin) and Ubuntu Linux.

**Key distinction**: `roles/devbox/files/dot_claude/` contains Claude-specific files deployed to `~/.claude/`; `dot_codex/` contains the portable Codex settings, global guidance, and native agents deployed under `~/.codex/`; and `dot_ai/` contains shared source material. The global rules every engine receives are a provider-neutral shared core (`dot_ai/USER_AUTHORITY_PROTOCOL.md`) followed by one engine adapter (`dot_claude/CLAUDE_ADAPTER.md`, `dot_codex/AGENTS.md`, `dot_agy/GEMINI_ADAPTER.md`), concatenated at deploy time; none of them is this project's instruction file.

## Commands

A profile is mandatory for any playbook run. Bare `make run` / `make check` fail with `PROFILE is required` — use the per-profile wrappers below. `personal` targets a personal laptop (`AION_AUTOPOIESEON=~/Projects`); `work` targets a work laptop (`AION_AUTOPOIESEON=~/Work`). Slim targets (`make dotfiles-push` etc.) recover the active profile from the `MNEMOSYNE_PERISTASEOS` env var rendered into the user's shell rc by the previous full run, or fail with a hint if the var is unset. First-ever bootstrap: pass `PROFILE=personal|work` explicitly, or start a new shell after `make personal`/`make work` so the just-rendered rc is sourced.

Sudo and SSH passphrase live in the macOS login keychain (slots `devbox-sudo` and `devbox-ssh-passphrase`), seeded on first run by `scripts/ensure_secrets.sh` — chained as a Makefile prereq (`secrets-ready`) on `run`, `check`, and `macos-defaults`, so `make personal`/`make work` prompts once on a fresh machine and never again. Ansible reads sudo through `become_password_file = scripts/keychain-become-pass.sh` (see `ansible.cfg [privilege_escalation]`); `community.general.homebrew_cask.sudo_password:` reads it via the `devbox_sudo_password` variable defined in `roles/devbox/defaults/main/core.yml`. Any task consuming these values MUST set `no_log: true`. Rotation entrypoints: `make sudo-reseed`, `make ssh-passphrase-reseed`. First read from any subprocess pops a one-time Keychain ACL dialog — grant "Always Allow" once.

```bash
# Bootstrap (macOS only — installs Homebrew, Ansible, collections)
make init

# Full setup runs (first run: 2 keychain seed prompts; subsequent: 0 prompts)
make personal   # personal profile
make work       # work profile
# Both install AND upgrade managed packages (devbox_upgrade_mode defaults to true:
# every outdated brew formula + managed casks (not greedy), npm, Go tools, uv tools, App Store apps,
# Rust toolchains, the opam default switch, the SWI-Prolog lsp_server pack).
# Install-only run:
make personal EXTRA_VARS='-e devbox_upgrade_mode=false'

# Increase verbosity (V=1 through V=4)
make personal V=2

# Development mode — deploys to ../debug/dotfiles instead of ~
make dev-personal
make dev-work

# Tag-scoped runs (no convenience targets — pass --tags via EXTRA_VARS)
make personal EXTRA_VARS='--tags packages'
make dev-personal EXTRA_VARS='--tags configs'

# Linting and dry-run
make lint                    # syntax-check + ansible-lint + semantics + typecheck
make lint-ansible-semantics  # static catch for set_fact intra-task self-references
make check-personal  # dry-run with personal profile
make check-work      # dry-run with work profile
make check-dev       # dry-run in dev_mode (override vars, no sudo/keychain)

# Fish shell upgrade + tide prompt sync (replaces the old `fixfish` incantation)
make shell-push       # upgrade fish, update fisher plugins, apply tide config, refresh font cache

# Secrets (macOS login keychain)
make secrets-init            # seed devbox-sudo + devbox-ssh-passphrase (idempotent)
make sudo-reseed             # after macOS login password rotation
make ssh-passphrase-reseed   # after SSH passphrase change or key regen

# otelbox edge (durable local OTLP collector, Task Flow step 12)
# scripts/otelbox-edge-{config,test,cert-check}.py are thin wrappers over the
# stdlib-only scripts/otelbox_edge/ package.
make otelbox-edge-config     # set remote endpoint (local overlay) + ingestion token (keychain); ONLY=endpoint|token|cert
make langfuse-config         # seed/rotate the Langfuse API keys for the personal langfuse skill (keychain: devbox-langfuse)
make otelbox-edge-test       # liveness + delivery smoke: binary, launchd service, :13133, :8888, OTLP round-trip

# Weekly drive backup (packages/drive-backup — standalone uv project, own lock/tests)
make drive-backup-push       # (re)install project + LaunchAgent from the local overlay config
make drive-backup-now        # launchctl kickstart the agent; log in ~/Library/Logs/drive-backup.log
make test-drive-backup       # package pytest + ruff + pyrefly (strict) + example-config check

# OpenBao unattended unseal (personal profile + local overlay config only)
make openbao-unseal-push     # (re)install SSH key + script + local.openbao-unseal LaunchAgent
make openbao-unseal-now      # launchctl kickstart the agent; log in ~/Library/Logs/openbao-unseal.log
make openbao-offline-age-key # print a new offline age identity for the break-glass copy; nothing on disk

# OpenBao daily backup (personal profile + local overlay config only)
make openbao-backup-push     # (re)install script + local.openbao-backup LaunchAgent
make openbao-backup-now      # launchctl kickstart the agent; log in ~/Library/Logs/openbao-backup.log

# Claude config back-propagation (root files only — managed subdirs are one-way
# rsynced from the repo, so there is nothing to pull back from them)
make claude-diff     # show drift between deployed ~/.claude and repo
make claude-pull     # alias for claude-pull-review: reconcile reviewed live changes

# Claude Code config validation
make validate-claude # validate agent/skill library cross-references
make validate-skills # structural validation of skill evals (fast, CI-safe)

# Claude Desktop (claude.ai) skills: roles/devbox/files/desktop_skills/<name>/ (name + description
# frontmatter only, Markdown only), checked and zipped to the gitignored build/desktop-skills/ for
# upload by hand; nothing deploys them
make desktop-skills

# Skill trigger evaluation (requires claude CLI, run from regular terminal)
make eval-skills                          # all skills with trigger_evals.json
make eval-skills SKILL=lint-discipline    # single skill
make eval-skills MODEL=claude-sonnet-4-6  # override model (default: claude-opus-4-6)

# Behaviour evals: skill evals.json + evals/rules/evals.json run as real claude sessions against the
# rules of a git ref, in a throwaway home with telemetry stripped; the agent session runs with
# acceptEdits and an allowed-tools list (opt-in, billed; credential from CLAUDE_CODE_OAUTH_TOKEN or
# ANTHROPIC_API_KEY, else Keychain item devbox-claude-eval-token, see scripts/behaviour_evals/__init__.py;
# EVAL_ARGS='--filter X --repeat N'; `scripts/behaviour-evals.py run --list` prints the cases)
make eval-behaviour EVAL_REF=HEAD          # report in tmp/behaviour-evals/report.json
make eval-behaviour-compare                # EVAL_BASELINE=master vs EVAL_CANDIDATE=HEAD; fails if a case drops

# Skill description optimization (Anthropic's run_loop.py)
make improve-skills SKILL=lint-discipline # iterative description improvement (5 rounds)

# Live engine tests (requires claude/codex/agy CLIs, run from regular terminal)
make test-live       # each engine binary honours the config this repo generates for it
make test-live ENGINES=claude,codex  # ...and a skip of a named engine is a failure (CI uses this)
make test-live-guard # hermetic: the throwaway-home and engine guards still fire (part of `make qa`)
```

## Architecture

### Single role: `roles/devbox/`

Everything lives in one role. No multi-role orchestration.

### Task Flow

`main.yml` dispatches by OS. The Darwin flow (Linux is similar):

1. `darwin/install_from_brew_primary.yml` — core packages
2. `darwin/install_from_brew_secondary.yml` — taps third-party repos (`devbox_brew_taps`), then installs packages that depend on core
3. `darwin/install_from_go.yml` — Go tools via `go install` (variable-driven)
4. `darwin/install_from_uv.yml` — Python tools via `uv tool` (variable-driven)
5. `darwin/install_kubectl.yml` — kubectl binary download, version from `devbox_kubectl_version` (the default is bumped by Renovate; `profiles/work.yml` holds its own pin)
   - `darwin/install_weaver.yml` — OpenTelemetry Weaver from the release pinned in `devbox_packages.weaver` (version only; the archive is checked against the sha256 GitHub reports for the asset, looked up by `darwin/resolve_github_release_asset.yml`; Renovate bumps the version)
   - `darwin/install_js_debug.yml` — the vscode-js-debug DAP server for nvim-dap, from the prebuilt `js-debug-dap-v<version>.tar.gz` asset of the release pinned in `devbox_packages.js_debug` (version only, digest checked the same way, Renovate bumps it), unpacked into `~/.local/share/js-debug/<version>/` with `current` linked to the pin. The Neovim config runs `current/js-debug/src/dapDebugServer.js` with `node` and registers the `pwa-node` and `pwa-chrome` adapters only when that file exists; lazy.nvim no longer builds vscode-js-debug from source
   - `darwin/install_tlaplus.yml` — TLA+ toolchain (`tla2tools.jar`, CommunityModules jar, Apalache, TLAPS) into `~/.local/share/tlaplus/<tool>/`, each tool pinned in `devbox_packages.tlaplus.tools` by GitHub release tag only. Upstream reissues assets under an unchanged tag (`v1.8.0` and `1.6.0-pre` are rolling pre-releases), so the playbook follows the asset `sha256` GitHub reports for that tag: the download is checked against it, it is recorded in `.release-digest`, and the tool is reinstalled whenever the recorded digest differs from the reported one, so a reissue is adopted on the next run with no manual step. No Renovate manager covers the tags. Java comes from the `temurin@21` cask.
   - `darwin/install_tamias.yml` + `darwin/configure_tamias_client.yml` + `darwin/configure_go_module_proxy.yml` — the Tamias credential helper and the Go client for the private Athens proxy (`devbox_packages.tamias`, `devbox_go_module_proxy`). Tamias is admitted from an immutable GitHub release through the authenticated `gh` CLI: `gh release verify-asset` plus the release-reported digest, no declared checksum and no fallback. Any failure fails the run. Only divergent `go env` keys are rewritten, with no `direct`. `devbox_packages.tamias.enabled` is the single switch, set from the profile variable `devbox_tamias_enabled` (on only in `personal`): when it is false, the Go step removes the `go env` lines it owns and Go falls back to its defaults. The client profiles (`config.json`: proxy, issuer, OIDC client, scope) come from the gitignored local overlay `roles/devbox/local/tamias/config.json`; a run with Tamias enabled and no such file fails. All three run before the Go tools step (step 3), because with the proxy enabled every module fetch, `go install` included, needs a Tamias credential. Interactive `tamias login` and the end-to-end check (`make go-proxy-verify`, `playbooks/go_proxy_verify.yml`) stay outside the provisioning run. See `README.md` § Go Module Proxy.
6. `darwin/configure_macos_basics.yml` — codifies manual notes: Touch ID for sudo via `sudo_local`, `pmset disablesleep` for clamshell, `DevToolsSecurity --enable` for debugger access
7. `darwin/configure_pub_mode.yml` — pub mode: deploys the `pub-lease` controller to `~/.local/bin/` and installs the system-domain LaunchDaemon `local.pub-lease`, which reconciles the lease every 60 seconds. Gated on the profile actually installing the `cloudflare-warp` cask (personal only); the disabled path tears the whole thing down and restores any active lease. See `README.md` § Pub Mode.
8. `install_configs.yml` — deploy shared AI/client configs and dotfiles (see below)
   - `darwin/configure_kitty_session_saver.yml` — LaunchAgent `local.kitty-save-session` runs `kitty_session.py` under kitty's own interpreter every 300 s, so a logout or restart that bypasses the Cmd+Q kitten still leaves a recent `~/.config/kitty/last-session.conf`. Outside kitty the script reaches it through the `listen_on` socket in `~/.local/state/kitty/` (created `0700` by `install_configs.yml`), skips stale sockets and exits 0 without touching the snapshot when no kitty answers.
9. `install_codex_configs.yml` — reconcile `dot_codex/config.toml.j2` into app-owned `~/.codex/config.toml` via `scripts/ai-config apply codex` (which renders the template itself — see Block 2 below), install `~/.codex/AGENTS.md` (shared core + `dot_codex/AGENTS.md` adapter) plus native TOML agents, and deploy the compatible `dot_ai` skill subset to `~/.agents/skills/`. Plugins listed in `devbox_codex_plugins` are installed from the Git marketplaces in `devbox_codex_plugin_marketplaces` via `codex plugin`, and each must also be declared in `config.toml.j2` (see `dot_codex/README.md` § Plugins). The final task grants Codex hook trust via `scripts/codex-hook-trust.py` (thin wrapper over the stdlib-only `scripts/codex_hook_trust/` package): it drives `codex app-server`'s `hooks/list` + `config/batchWrite` to write `hooks.state."<key>".trusted_hash`, scoped to an allowlist derived from this repo's `[hooks]` block. Without it Codex silently drops every provisioned hook. See `dot_codex/README.md` § Hook trust.
10. `apply_configs.yml` — post-deploy actions: fisher plugins, font cache, MCP server registration
   - `darwin/configure_window_manager.yml` — installs and runs Rift, the only window manager. Rift is started only when the session already has separate Spaces per display (read by `scripts/session-separate-spaces.py` with the same SkyLight call Rift makes, `SLSGetSpaceManagementMode(SLSMainConnectionID()) == 1`, because `NSScreen.screensHaveSeparateSpaces` can report false while it holds; otherwise the run stores the setting and asks for a new login) and the start is a trial: an AeroSpace still present is taken off its login items and quits, Rift is started, the Accessibility settings are opened if it does not answer within 3 s, and if it does not answer within 40 s the start is undone (Rift LaunchAgent removed, AeroSpace restarted if still installed). Accessibility cannot be granted or read by the playbook. The `local.rift` plist exists only while Rift runs (launchd loads every plist in `~/Library/LaunchAgents` at login) and restarts Rift only on a crash. Installs Rift.app into `~/Applications` and `rift-cli` into `~/.local/bin` from the release pinned in `devbox_packages.rift` (version only, bumped by Renovate; the archive is checked against the sha256 GitHub reports for the asset; reinstalled when `~/.local/share/rift/.release-digest` differs, after `rift-cli execute save-and-exit`; Homebrew Rift is refused). Renders `~/.config/rift/config.toml` from `templates/darwin/.config/rift/config.toml.j2` (Super is `devbox_rift_super`; displays `devbox_rift_display_main`/`_side`); a running Rift is reloaded and a rejected file is rolled back to the previous one, failing the run. LaunchAgent `local.rift` runs `rift --restore`. Also sets `com.apple.spaces spans-displays` to false (takes effect at the next login). AeroSpace, the previous WM, is retired at the end of the file once Rift answers `rift-cli query workspaces`: quit, `aerospace` cask uninstalled, `~/.config/aerospace` and `~/.local/state/aerospace-layouts` removed, `nikitabobko/tap` untapped; until then it stays installed as the fallback.
   - `darwin/configure_sketchybar.yml` — runs after the window-manager step. It renders `~/.config/sketchybar/sketchybarrc` (a Lua script, mode 0755, from `templates/darwin/.config/sketchybar/sketchybarrc.j2`) that only declares the bar's items, runs SketchyBar as a `brew services` service and reloads it when the file changes. Everything the bar shows is pushed by Hammerspoon (`.hammerspoon/modules/bar.lua`, with the pure `bar_model.lua` / `bar_edge.lua` / `bar_render.lua` / `bar_bottom.lua` / `bar_system.lua` / `bar_badges.lua` tested under plain `lua` in `tests/deploy`): Rift workspaces with their layout and activity marks (from `rift-cli subscribe mach '*'` plus `query workspaces`), input source, the otelbox edge (highest exporter queue fill polled from `:8888/metrics` every 15 s, plus the `stall`/`disk` alerts from the watcher's `~/.local/state/otelbox/watch.json`; declared only when `devbox_packages.otelbox_edge.enabled`), CPU, RAM, disk, battery, Bluetooth headphones, network and the clock. The macOS menu bar is set to hide (`macos_defaults.yml`), and Rift's outer top gap is `devbox_sketchybar_height + 1`. Item scripts only draw hover outlines and send clicks and scrolls to Rift or open an app. The same step runs a bottom bar under Rift: a second SketchyBar instance named by the symlink `~/.local/bin/bottom_bar` → `sketchybar`, configured by `templates/darwin/.config/bottom_bar/sketchybarrc.j2` and run by the LaunchAgent `local.bottom-bar`, showing the windows of each display's workspace (a click focuses one), the camera and microphone while in use, and the pub lease; Rift's outer bottom gap is `devbox_bottom_bar_height + 1`. See `README.md` § Status Bar.
11. `prepare_user.yml` — shell, user-level setup
12. `darwin/install_otelbox_edge.yml` — durable OpenTelemetry edge collector. It downloads the checksum-verified release binary pinned by `devbox_packages.otelbox_edge.version` (currently 2.9.0; Renovate bumps it and never automerges, because the binary and the deployed `edge.yaml` are one versioned contract the playbook validates as a pair), deploys one self-contained `edge.yaml`, validates that exact pair and supervises it with `local.otelbox-edge`. The endpoint comes from the local overlay; the Keychain remains credential authority and the wrapper materialises the collector's watched header in the private per-user temporary directory. Once preflight passes, the task removes the legacy `otelcol-edge` binary, config, LaunchAgent and WAL. Homebrew remains a hard conflict. Under the same gate it installs `local.otelbox-edge-watch`, a five-minute stdlib-only watcher (`scripts/otelbox_edge/watch.py`) that posts an inbox entry (`~/.local/state/inbox/`, shown on the top bar) on queue fill, a stalled drain or too little WAL volume space, because the edge's own capacity metrics leave through the queue they warn about; disabling the edge removes it. The post-run smoke (`make otelbox-edge-test`, also run at the end of `make personal`/`make work`) is advisory — it prints a loud banner on failure but does not fail the provisioning run. See `README.md` § OTLP Telemetry.
13. `darwin/configure_drive_backup.yml` — weekly drive backup. Switched on by the local-overlay config `~/.config/drive-backup/config.toml` (example: `files/.config/drive-backup/config.toml.example`): rsyncs the standalone uv project `packages/drive-backup/` to `~/.local/share/drive-backup/`, runs `uv sync --frozen --no-default-groups`, validates the config with `drive-backup check-config`, and (re)bootstraps the `local.drive-backup` LaunchAgent (`StartCalendarInterval` Saturday 03:00). Without the config it boots the agent out and removes it. See `README.md` § Drive Backup.
14. `darwin/configure_openbao_unseal.yml` — unattended unseal of the personal OpenBao server. Installed only when the profile variable `devbox_openbao_unseal_enabled` (true in `personal` only) is on **and** the local-overlay config `~/.config/openbao-unseal/config.json` exists (example: `files/.config/openbao-unseal/config.json.example`); otherwise it boots `local.openbao-unseal` out and removes it, so a `work` run leaves nothing running. The config carries the destination (SSH host, user, port) and the inventory host name, so none of them is committed; `scripts/openbao-unseal.py` (stdlib-only, system Python 3.9) reads it at run time, takes the key from the Keychain item `openbao-unseal-<inventory_host>` (account `openbao`) and writes it to the stdin of `ssh` with `StrictHostKeyChecking=yes` and `KexAlgorithms` limited to the server's hybrid post-quantum list (no classical fallback). Generates `~/.ssh/openbao_unseal_ed25519` if absent (never overwritten, never removed) and prints its public key for the server's `openbao_unseal_authorized_keys`. Fast path: `make openbao-unseal-push`. See `README.md` § OpenBao Unattended Unseal.
15. `darwin/configure_openbao_age_identity.yml` — this Mac's software age identity for the OpenBao break-glass copy. Present while `devbox_openbao_unseal_enabled` and `devbox_openbao_age_identity_enabled` are both on (personal only), independent of the local-overlay config: generates `~/.config/age/openbao-unseal.key` if absent (never overwritten) and prints its recipient for the server's `vault_openbao_unseal_age_recipients`. With either switch off it removes the identity; the unseal key stays in the Keychain. Requires `age` (`devbox_brew_secondary`) and fails with a hint when the fast path runs before it is installed. The offline identity is printed by `make openbao-offline-age-key` and never written to disk. See `README.md` § Break-glass age identities.
   - `darwin/configure_sops_age_key.yml` — this Mac's age key for sops at `~/Library/Application Support/sops/age/keys.txt`, managed while `devbox_sops_age_key_enabled` is on (work only; the `sops` formula itself is in `devbox_brew_secondary` for both profiles). Generated if absent, never overwritten and never removed, not even with the switch off, because files encrypted to it are unreadable without it; prints the public key for `.sops.yaml`. Tag `sops`. See `README.md` § sops age key.
16. `darwin/configure_openbao_backup.yml` — daily backup of the personal OpenBao server. Installed only when the profile variable `devbox_openbao_backup_enabled` (true in `personal` only) is on **and** the local-overlay config `~/.config/openbao-backup/config.json` exists (example: `files/.config/openbao-backup/config.json.example`); otherwise it boots `local.openbao-backup` out and removes it. The config names the server repository's checkout and inventory host. The `local.openbao-backup` LaunchAgent (`StartCalendarInterval` daily 13:00, no `RunAtLoad`, no kickstart on install) runs `scripts/openbao-backup.py` (stdlib-only, system Python 3.9), which runs `task sys:providers:openbao:backup HOST=<inventory_host>` in that checkout with a 15-minute limit and logs start, the task's output and the exit code to `~/Library/Logs/openbao-backup.log`. After every run it reads the server repository's `~/Backups/openbao/<inventory_host>/automation-secret-id.json` and posts an entry to the inbox `~/.local/state/inbox/` (README § Inbox; logged too; a failed write is logged and leaves the exit code unchanged) on a failed run (exit code 200, a task that does not exist, is named as such with the fix), an invalid config, an unwritable log (the backup did not run; exit 1), an unexpected exception (re-raised, so its traceback reaches the agent's stderr, the same log), a secret ID expiring within 14 days or expired (fix: `task sys:providers:openbao:rotate-automation-secret-id HOST=<host>`), a never-expiring one (fix: `task sys:providers:openbao:reconcile-automation-policy HOST=<host>`, then rotate), a `forbidden` lookup (fix: reconcile), or a status file that is malformed or over 3 days old; a missing status file is only logged. Reconcile and rotate each take their own break-glass token; every step takes `HOST=`, because the server repository's tasks otherwise default to another host. Snapshot, verification and 7-day retention belong to the server repository's task. Fast path: `make openbao-backup-push`. See `README.md` § OpenBao Daily Backup.

### Configuration Deployment (`install_configs.yml`)

Six deployment blocks, each using the most efficient method:

1. **one-way rsync** — `.claude/` managed subdirs (agents, skills, bin, etc.) via `ansible.posix.synchronize` with `--delete`, repo to `~/.claude/<dir>/`. Not symlinks and not bidirectional: the deployed copies are real directories, so an edit under `~/.claude/` is lost on the next run, and a repo edit does not reach the live engine until one. Hook changes in particular need a deploy before they take effect. A deploy scheme before this one symlinked each managed subdir into the repo instead, so the block opens by sweeping any leftover symlink — over `devbox_claude_managed_dirs` **plus** `devbox_claude_unmanaged_dirs`, because a subdir that left the managed list (`future_projects` did) would otherwise keep its legacy symlink forever. Only symlinks are removed; a real directory there is the operator's own and is never touched.
2. **copy loop** — `.claude/` root file (config.md). `settings.json.j2` is not copied: it is reconciled field-by-field via `scripts/ai-config apply claude` against the ownership manifest `settings.ai-config.json`, so any key deployed from the repo — including `hooks` — must be declared there first. All three engine sources (`dot_claude/settings.json.j2`, `dot_agy/cli/settings.json.j2`, `dot_codex/config.toml.j2`) are Jinja templates, and **`scripts/ai-config` renders them, not Ansible** — `make claude-diff` / `claude-pull` invoke the reconciler directly, so rendering in Ansible would make those paths behave differently from the playbook. Variables come from `roles/devbox/defaults/main/*.yml` overlaid by `profiles/<profile>.yml` for the `--profile` given, under `StrictUndefined`. A leaf that a template expression produced is never written back from the live file: `ai-config diff` marks it `templated` and always re-applies the rendered value. Per-profile values therefore need no manifest binding; the only surviving binding providers are `keychain:` and `home:`, for values that must not be materialised into a rendered artefact. A binding applies only where the rendered document declares its field, so one profile-independent manifest serves a profile that has no such Keychain item. Because Jinja stays in value and key positions, a profile leaves a field out by rendering it to `@omit@`: an object member whose key or value renders to it, and an array item that does, is dropped from the rendered document. An array item that is an object is dropped whole when one of its members renders to `@omit-item@` (`"_when": "{{ '@omit-item@' if <switch> else '@omit@' }}"`): `settings.json.j2` uses it to leave the agent-pipeline hook entries out when `devbox_ai_lean` is on. Templates also get `ai_config_home` (the home being reconciled) and `file_sha256(path)`: `settings.json.j2` uses them to stamp the digest of the deployed `~/.claude/CLAUDE.md` into `CC_LANGFUSE_TRACE_TAGS` as `rules:<sha256>`, the same digest `bin/universal_logger.py` records on every `SessionStart`, so a session's traces and its hook log join on the exact rules it ran under. The Claude root-rules task therefore runs before the Claude reconcile task.
3. **copy dir** — `kitty/`, `nvim/`, `fish/completions/`, `fish/functions/` as whole directories (no `--delete`, safe for local overlay).
4. **copy loop** — individual files (fish/config.fish, conf.d/aliases.fish, README.md)
5. **template loop** — 6 `.j2` files rendered to their destinations (`.bashrc`, `.gemrc`, `.npmrc`, `.config/git/config`, 2 fish conf.d). `.config/git/config` is the XDG global git config, which git reads **in addition to** `~/.gitconfig` (the user's file is left untouched; where a key is set in both, `~/.gitconfig` wins). It carries behavioral settings only — branchless push/pull (`push.autoSetupRemote`, `pull.ff=only`), `rerere`, `core.hooksPath`, `jira.keyPosition`. Per-profile **identity** is layered on via `includeIf gitdir:` (`~/Projects` → personal, `~/Work` → work) pulling in `~/.config/git/identity-{personal,work}.gitconfig`, generated by `make git-identity` (`scripts/git-identity-gen.py`) into the gitignored local overlay and deployed via Block 6. `make git-identity` is standalone; `git-identity-ensure` is an idempotent prerequisite of `personal`/`work`. A user's existing `[user]` in `~/.gitconfig` loads last and shadows these includes — remove it when adopting per-profile identity. The `core.hooksPath` points at `~/.config/git/hooks/`, deployed by Block 3b; its `prepare-commit-msg` (Jira-key injection) is a self-contained stdlib Python script — tested via `make test-git-hooks` (`tests/git_hooks/`).
6. **local overlay** — `roles/devbox/local/` (gitignored) deployed last via filetree. Laptop-only configs override repo files.

Protected files: `_init_env_confidential.fish` is copied only if absent (`force: false`).

### MCP Server Registration (`apply_configs.yml`)

Three transport types configured in `defaults/main/claude.yml`:
- **Docker** (`mcp_docker_servers`) — containers via `docker run --rm -i` (sequentialthinking, playwright); an entry's `volumes` (`{host, container}`) become `--volume` bind mounts whose host directories the playbook creates first, so playwright's `--output-dir` (auto-named screenshots) lands in `~/.cache/playwright-mcp-output` on the host
- **Script** (`mcp_script_servers`) — wrapper scripts in `~/.claude/bin/` (memory-upstream, memory-downstream)
- **HTTP** (`mcp_http_servers + devbox_extra_mcp_http_servers`) — remote endpoints (profile extras), registered via `claude mcp add-json`; an entry's optional `headers_helper` becomes the server's `headersHelper`, so a bearer token is obtained at connect time (e.g. `tamias mcp-headers`) instead of being stored in `~/.claude.json`

Registered via `claude mcp add` with user scope.

### Variables (`defaults/main/`)

Defaults are split into four files under `defaults/main/`:

| File | Contents |
|------|----------|
| `core.yml` | `devbox_user`, `devbox_paths`, `devbox_projects_dir`, `devbox_active_profile`, `devbox_upgrade_mode` (default `true`), `devbox_extra_*` extension points |
| `packages.yml` | `devbox_brew_taps`, `devbox_brew_*` lists, `devbox_npm_packages`, `devbox_appstore_apps`, `devbox_packages` (go_tools, kubectl, uv_tools) |
| `shell.yml` | `devbox_shell` (env, PATH), `devbox_fish_plugins`, `devbox_tide_configure_auto` |
| `claude.yml` | `devbox_claude_managed_dirs`, `devbox_claude_unmanaged_dirs`, `mcp_*_servers`, `claude_plugin*` |

**Important**: `defaults/main.yml` (file) must NOT coexist with `defaults/main/` (directory) — Ansible loads the file and ignores the directory if both are present.

Key variables:
- `devbox_paths.dotfiles_root_dir` — target for deployment (`~` normally, `../debug/dotfiles` in dev_mode)
- `devbox_shell.env` / `path_prepend` / `path_append` / `path_conditional` — single source of truth for shell environment. Templates for fish and bash iterate these lists. The Ancient Greek env vars (`MNEMOSYNE_PERISTASEOS` for the active profile, `AION_AUTOPOIESEON` for the workspace root) are intentional — see the comment block in `roles/devbox/defaults/main/shell.yml` for etymology and rationale. `PROJECTS_DIR` is kept as a transitional alias.
- `devbox_active_profile` — `personal` / `work`. Overridden in `profiles/{name}.yml`, rendered into `MNEMOSYNE_PERISTASEOS` via `devbox_shell.env`, and read by slim targets (`dotfiles-push`, `shell-push`, `mcp-sync`, etc.) via `Makefile:SLIM_PROFILE` so they recover the profile without re-running the full personal/work playbook. That fallback is scoped to those targets on purpose: a provisioning run never infers its profile from the environment — `make personal` / `make work` pass it on the command line, and bare `make run` / `make check` refuse to guess.
- `devbox_brew_secondary` + `devbox_extra_brew` — base packages + profile-specific additions (concatenated in task files)
- `devbox_extra_*` — extension points for profile overrides (default to `[]` in `core.yml`)
- `devbox_extra_brew_casks_no_binaries` — separate cask list installed with `--no-binaries` to skip brew's CLI shim + Spotlight metadata steps. Required for casks whose .pkg writes root-owned files inside /Applications/<App>.app (post-install `xattr -w` runs as the user and fails). Currently used for `docker-desktop`.
- `devbox_brew_taps` — third-party Homebrew repos tapped before `brew install` (e.g. `FelixKratz/formulae` for sketchybar + JankyBorders)

### Profiles (`profiles/`)

Profiles select non-sensitive per-machine configuration. Applied via `make personal` or `make work`:

| Layer | Source | Purpose |
|-------|--------|---------|
| 1. Role defaults | `defaults/main/*.yml` | Base package lists, shell env, MCP servers |
| 2. Profile | `profiles/{personal,work}.yml` | Machine-flavor overrides (extra packages, project dir) |
| 3. Keychain | macOS login keychain (`devbox-sudo`, `devbox-ssh-passphrase`, personal: `devbox-langfuse`) | Machine-local secrets (sudo password, SSH passphrase). Seeded by `scripts/ensure_secrets.sh`; the Langfuse API keys by `make langfuse-config`. |
| 4. Local overlay | `roles/devbox/local/` | Sensitive *files* — gitignored, for proprietary configs (k8s wrappers, internal hostnames). `local/vars/<profile>.yml` holds private template variables (e.g. `devbox_extra_auto_mode_trusted_remote_owners` for the work organisation) that `scripts/ai-config` layers over `profiles/<profile>.yml`; it is not deployed into the home directory. |

Current per-profile differences:

| | `personal` | `work` |
|---|---|---|
| `devbox_projects_dir` | `$HOME/Projects` | `$HOME/Work` |
| Container runtime cask | `docker-desktop` | `orbstack` |
| Extra MCP HTTP servers | `clickstack` (`https://clickstack.abrosimov.tech/api/mcp` behind the server's Tamias `mcp` gateway; `headersHelper` runs `tamias mcp-headers` for a short-lived Pocket token, the HyperDX key stays on the server) | `atlassian` |
| Langfuse skill access (`devbox_langfuse_host`) | `LANGFUSE_HOST` + Keychain keys + sandbox domains | none |
| Private Go module proxy (`devbox_tamias_enabled`) | Tamias + client profiles + go env pointing at `go.abrosimov.tech` | off; the go env keys it wrote are removed |
| OpenBao (`devbox_extra_brew`, `devbox_openbao_unseal_enabled`, `devbox_openbao_backup_enabled`) | `bao` CLI (formula `openbao`) + unattended unseal and daily backup LaunchAgents | none |
| Excluded agents and skills (`devbox_ai_profile_exclude`) | skill `schema-first-pydantic` (data crossing a process boundary is described in protobuf) | skill `schema-first-protobuf` (described by pydantic models) |
| Claude Code agent set (`devbox_ai_lean`, `devbox_superpowers_enabled`) | full: every agent, skill, command, the delegation rules and the pipeline hooks | lean: `devbox_ai_lean_exclude` is not deployed, the Superpowers plugin is installed with its telemetry off, `CLAUDE_DELEGATION_LEAN.md` replaces `CLAUDE_DELEGATION.md` and the pipeline hooks are dropped |

### AI Config (in `roles/devbox/files/dot_claude/`, `dot_codex/`, and `dot_ai/`)

| Path | Purpose | Deployed To |
|------|---------|-------------|
| `dot_ai/USER_AUTHORITY_PROTOCOL.md` | Shared core of the global rules (provider-neutral: understand before solving, options threshold, writing for the reader, end-of-turn user actions, stable lists, parallel agents, contract boundary) | First part of `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/config/rules/AGENTS.md` |
| `dot_claude/CLAUDE_ADAPTER.md` | Claude adapter: approval policy, `AskUserQuestion`, background agents, `/techne-implement` pipeline, shell mechanics | Appended to the core as `~/.claude/CLAUDE.md` |
| `dot_claude/CLAUDE_DELEGATION.md`, `CLAUDE_DELEGATION_LEAN.md` | The adapter's delegation section, spliced in at `<!-- delegation-rules -->` by the deploy task: the full one ("changes go through the agent that owns them") or, when `devbox_ai_lean` is on, the lean one that points at Superpowers and the audit/test agents | Inside `~/.claude/CLAUDE.md` |
| `dot_codex/AGENTS.md` | Codex adapter: action types, `wait_agent` loop, delegation, validation authority | Appended to the core as `~/.codex/AGENTS.md` |
| `dot_agy/GEMINI_ADAPTER.md` | Antigravity adapter: approval, Planning mode, subagents, few-shot examples | Appended to the core (with `trigger: always_on` frontmatter) as `~/.gemini/config/rules/AGENTS.md` |
| `bin/stop_user_actions_guard.py` | Blocking Stop hook: the "What I need from you" section must be last and hand over scripts, not multi-line shell (a self-contained copy lives in `dot_codex/bin/`) | `~/.claude/bin/`, `~/.codex/bin/` |
| `bin/pre_edit_repo_boundary.py` | PreToolUse hook on Edit/Write/MultiEdit/NotebookEdit that returns `ask` when the target lies outside the session's project (git root of `CLAUDE_PROJECT_DIR`, else of cwd). **Not registered in `settings.json.j2`**: it ignored `/add-dir` and sibling worktrees, so it prompted on every edit there; Claude Code's own outside-working-directory check covers the case | `~/.claude/bin/` |
| `bin/post_edit_lint.py`, `bin/stop_quality.py` | Scoped to the session's own edits: `post_edit_lint` records each edited path under `~/.claude/state/sessions/<session_id>/` and reports findings within 25 lines of the lines the edit touched; `stop_quality` lints only the recorded files and formats nothing but their Go (`goimports -local`). It blocks the end of the turn (`{"decision":"block"}`) while the project's own linters and type checkers report a finding within 25 lines of a line `git diff -U0 HEAD` shows as changed (a session file Git does not track counts as changed throughout in the Claude tree), at most 3 times per change fingerprint and per turn; findings further away are listed as not blocking, and it fails open when Git cannot answer. Neither repeats a report within a session. `dot_agy/bin/stop_quality.py` gates the same way for Antigravity | `~/.claude/bin/` |
| `bin/pre_edit_lint_guard.py` | PreToolUse hook on Edit, Write, MultiEdit and NotebookEdit that blocks escape-hatch typing (`Any`, `dict`/`Mapping[str, object]`, `-> object`, `cast(`, `**kw: object`/`Any`, `Callable[...,`) and test skip/xfail markers on added lines. A lint suppression passes only with an explicit rule code and a same-line `WHY: <reason>` or `TEMP: <issue URL>` | `~/.claude/bin/` |
| `bin/local_hooks.py` | Stop/SessionEnd dispatcher for machine-local hook commands listed in `~/.claude/local-hooks.json` (`{"<Event>": [{"command": "...", "timeout": 30}]}`, shipped from the gitignored local overlay); fail-open: always exits 0, no stdout | `~/.claude/bin/` |
| `bin/delivery_publish_gate.py` | Publish gate of the ticket-delivery skills: on UserPromptSubmit (`prompt`) a message that is exactly a delivery profile's publish word records an approval of the session's pending tracker drafts under `~/.claude/state/delivery/approvals/`; on PreToolUse (`pretool`) it denies the Atlassian write tools for a ticket whose drafts lack an approval newer than them and matching their digest. No profile directory: everything passes; an unreadable profile or manifest: writes are denied | `~/.claude/bin/` |
| `bin/language_guard.py` | Reply in the user's language. UserPromptSubmit (`prompt`) records the prompt's Cyrillic share in the session state and, when Cyrillic dominates, adds a reminder to the context; Stop (`stop`) blocks a reply whose prose (fenced blocks, block quotes, inline code, URLs, paths and identifiers removed) is under 30% Cyrillic when the user's last prose prompt was mostly Cyrillic, at most 3 times in a row (the block counter of `stop_user_actions_guard.py`). SubagentStop is not checked; fails open | `~/.claude/bin/` |
| `bin/bash_decision_gate.py` | PreToolUse hook on Bash: deny rules, structural checks and the allow-list match (its docstring lists them). Its `cluster-mutation` check answers `ask` for `kubectl apply/delete/patch/scale/edit/replace/rollout restart`, `helm upgrade/install/uninstall/rollback`, `oi deploy/upgrade`, `k3d cluster create/delete`, `localcluster/scripts/up.sh`/`down.sh` and `make cleanup`/`prepare-cluster`, unless kubectl or helm name the local cluster (`--context k3d-localcluster` or a localcluster `--kubeconfig`); `make restart` and `make migrate_local` pass | `~/.claude/bin/` |
| `settings.json.j2` | Default permissions (allow/deny); Jinja rendered by `scripts/ai-config` | `~/.claude/settings.json` |
| `settings.json.j2` → `hooks` | Pre/post tool-call hooks, session lifecycle, logging | `~/.claude/settings.json` |
| `dot_ai/agents/*.md` | Shared Markdown agent sources | `~/.claude/agents/`, `~/.gemini/config/agents/` |
| `dot_codex/agents/*.toml` | Codex-native agent adapters, one per shared agent | `~/.codex/agents/` |
| `commands/techne-*.md` | Slash commands, all `techne-` prefixed (`/techne-implement`, `/techne-test`, `/techne-plan`, etc.) | `~/.claude/commands/` |
| `dot_ai/skills/*/SKILL.md` | Reusable knowledge modules; Codex receives the compatible allowlist | `~/.claude/skills/`, `~/.gemini/config/skills/`, `~/.agents/skills/` |
| `dot_ai/skills/fpf-thinking/references/` | Vendored FPF Core and companion NSTD specifications | Alongside each deployed `fpf-thinking` skill |
| `schemas/*.json` | JSON Schema files (`se_output`, `dss_output`) for SE and DSS output validation | `~/.claude/schemas/` |
| `bin/*` | Helper scripts (MCP wrappers, hooks, validation) | `~/.claude/bin/` |
| `templates/` | Reusable project templates (devcontainer) | `~/.claude/templates/` |
| `docs/` | Reference documentation | `~/.claude/docs/` |

### Devcontainer Template (`templates/devcontainer/`)

A reusable Docker sandbox for Claude Code with network-level isolation:

- `domains.conf` — domain allowlist for the egress firewall (aligned with `settings.json` sandbox domains)
- `init-firewall.sh` — iptables + ipset default-deny firewall, runs as `postStartCommand`
- `Dockerfile` — `node:20-bookworm` base with conditional language install via `INSTALL_GO`, `INSTALL_PYTHON`, `INSTALL_RUST`, `INSTALL_OCAML` build args
- `devcontainer.json` — `NET_ADMIN`/`NET_RAW` caps, host `settings.json` bind-mounted read-only, named volume for shell history

Use via `/devcontainer init` (Claude Code command) or `claude-devcontainer init` (CLI).

## Editing Claude Code Config

When working in `roles/devbox/files/dot_claude/` and `dot_ai/` you are editing files that get deployed to `~/.claude/` and `~/.gemini/config/`. This is a distinct activity from editing the Ansible playbook itself:

- **Deploy after editing**: there is no per-engine push target. Settings files (`settings.json`, `config.toml`, agy `settings.json`) go through `scripts/ai-config diff ENGINE` → `apply ENGINE --check` → `apply ENGINE`, or `reconcile ENGINE` when live changes need a decision. Markdown and scripts (root rules, agents, skills, commands, `bin/`) are deployed by the playbook: `make "$MNEMOSYNE_PERISTASEOS" EXTRA_VARS='--tags ai,claude,codex,agy'`, whose engine-tagged tasks also run `ai-config apply` non-interactively and fail if a decision is pending.
- **Repo is the only source of truth**: Block 1 runs `ansible.posix.synchronize` with `--delete` per managed subdir, so any edits made directly under `~/.claude/agents/`, `skills/`, etc. are overwritten on next push. Host-only state (`projects/`, `plans/`, `memory/`, `plugins/`, ...) is never in scope of `--delete`.
- **`settings.json.j2` changes** affect sandbox permissions, network allowlists, and tool approvals globally. It is a Jinja template rendered by `scripts/ai-config`; keep every expression inside a quoted JSON value, because the *unrendered* document is what a captured live value is written back into.
- **`hooks` block in `settings.json.j2`** defines pre/post hooks for tool calls and session lifecycle (scripts in `bin/`). Claude Code reads user hooks only from the deployed `settings.json` / `settings.local.json` (and from a plugin's own `hooks/hooks.json`) — a standalone `~/.claude/hooks.json` is silently ignored, so never park hooks there.
- **`bin/` is a uv project** — `bin/pyproject.toml` + `bin/uv.lock` pin runtime deps (currently `bashlex` for `bash_decision_gate.py`). On deploy, `install_configs.yml` Block 1b runs `uv sync --frozen --no-dev` and materialises `~/.claude/bin/.venv/`. The `hooks` block launches each Python hook via the deployed venv's Python directly: `~/.claude/bin/.venv/bin/python ~/.claude/bin/<x>.py` — bypassing `uv run` to avoid its default sync of dev-group deps (`pytest`, `hypothesis`) into a `--no-dev` venv, which would fail hook execution on every Bash call. The root dev venv does not carry these runtime deps: the hook trees are tested and type-checked only against their own venvs (below); **changes to `bin/pyproject.toml` require regenerating `bin/uv.lock` via `uv lock --project roles/devbox/files/dot_claude/bin`**.
- **Hook-tree tests run only in the tree's own venv.** `make test-claude-hooks` runs the whole `dot_claude/bin` suite (unit + integration) in `dot_claude/bin/.venv`; `make test-agy-hooks` is its counterpart for `dot_agy/bin/`, which is an independent copy of the same tree and has diverged from it — a change made in one is not automatically correct in the other. `make test` (the gate of `make personal`/`make work`) runs the unit half of both (`test-claude-hooks-unit`, `test-agy-hooks-unit`) plus `test-otelbox`; `make qa` runs the full ones; `make test-integration` is a convenience subset of `test-claude-hooks`. Every hook target runs `uv sync --locked` and `uv run --locked`, so a stale lock fails the target instead of being rewritten or surfacing only at deploy time. Neither tree is in the root pytest `testpaths`, and `pytest.importorskip` is banned (ruff TID251): a dependency the lock pins must fail, never skip. `make typecheck` runs pyrefly over each tree with `--python-interpreter-path` set to that tree's venv, synced first.
- **Run `make test-live`** after changing an engine's generated configuration. Every other suite asserts the *content* of generated files; `tests/live/` generates them through `scripts/ai-config apply` into a throwaway home and then points the real `claude` / `codex` / `agy` binary at it, asserting the engine observably honoured them (Codex: `hooks/list` discovery and trust, including the `modified` state a stale `trusted_hash` produces; Claude: which hook commands a model-free print session actually dispatched, and which matchers refused to fire; agy: the permission set and hook count its language-server log reports it loaded). `test_live_interpreters.py` additionally runs the playbook's own `uv sync --frozen --no-dev` in the throwaway home and resolves every declared hook command against it — no engine checks that its hooks are runnable, so nothing else would notice an interpreter that does not exist. Opt-in — never part of `make test` or `make qa` — and skips when a binary is missing, unless `ENGINES=` names it, in which case the skip is a failure. Needs no account and no reachable API. `tests/live/throwaway.py` refuses any path that is not under the temporary root and clear of the real home; it and the engine guard run with `make qa` via `make test-live-guard`, and in CI via the `test` job of `ci.yml`. The engine tests themselves run in `.github/workflows/live-engines.yml`, which installs `claude` and `codex` from npm and requires them; `agy` is installed best-effort there because the repository's own channel for it (the `antigravity-cli` cask) is macOS-only.
- **What each engine does with a configuration it cannot parse** is pinned by that suite, because two of the three say nothing. Claude Code drops an unparseable `settings.json` and runs a session indistinguishable from one with no `hooks` block: exit 0, empty stderr, nothing dispatched, `--debug` included. agy discards an unparseable `settings.json`, loads `permissions=<nil>` and records the reason only in its language-server log. Codex is the exception and the good case: `hooks/list` answers with a parse error naming file, line and column, and the CLI refuses to start. The generator must therefore never emit an invalid file for Claude or agy — no engine will tell you.
- **`templates/` changes** affect devcontainer scaffolding for new projects
- **Command naming — `techne-` prefix**: every file in `commands/` is named `techne-<name>.md` and invoked as `/techne-<name>`. The prefix is deliberate: bare names like `/focus`, `/plan`, `/status`, `/review`, `/verify` collide with Claude Code's built-in commands and bundled skills (the built-in/bundled one wins, shadowing the custom command). New commands MUST keep the `techne-` prefix, and any cross-reference to a command (in agents, skills, other commands, `bin/` hint text) MUST use the `/techne-<name>` form.
- Run `make validate-claude` to check cross-references between agents, skills, and commands
- The global rules are the shared core `roles/devbox/files/dot_ai/USER_AUTHORITY_PROTOCOL.md` plus one adapter per engine, concatenated by the deploy tasks into `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` and `~/.gemini/config/rules/AGENTS.md`. Put provider-neutral behaviour in the core (with its reason) and tool names, approval policy and engine mechanics in the adapter; `tests/deploy/test_codex_assets.py` checks the assembly and the 32 KiB Codex budget

### Lean AI mode (Claude Code only)

`devbox_ai_lean` (default `false`, `true` in `profiles/work.yml`) deploys a smaller Claude Code set for a machine where the agent pipeline is too slow or too costly. It is read in three places and nowhere else: the `dot_ai` rsync in `install_configs.yml` (adds `--exclude` for each entry of `devbox_ai_lean_exclude` plus `--delete-excluded`, after the overlay protect filters, so an earlier full deploy is cleaned up), the delegation section spliced into `~/.claude/CLAUDE.md`, and the `_when` items of `settings.json.j2` (ownership guard, plan-code guard, completion gate). The repository keeps every agent, skill and command; only deployment differs, and Codex and Antigravity are unaffected. `tests/deploy/test_lean_ai_mode.py` pins all three for both values. Separately from the mode, `devbox_ai_profile_exclude` (`agents` and `skills` lists, default empty in `defaults/main/core.yml`, set per profile) names agents and skills a profile never deploys, lean or not: the Claude `dot_ai` rsync adds an `--exclude` and `--delete-excluded` for them, the Antigravity rsync adds the `--exclude` and a task removes an entry an earlier run deployed, and the Codex skill loop skips the skills and removes a deployed copy. Codex honours skills only, because its agents are separate TOML files. Telemetry is not part of the mode: the OTLP and `CC_LANGFUSE_*` wiring to the local otelbox edge is unconditional, and `devbox_langfuse_host` only grants the langfuse skill read access.

## Dependencies

Requires Ansible with the `community.general` and `ansible.posix` collections, pinned in `requirements.yml` to GitHub tags (not Galaxy, so a Galaxy outage blocks neither a run nor CI; Renovate bumps the tags). `make` installs them; by hand:
```bash
ansible-galaxy collection install --no-deps -r requirements.yml
```

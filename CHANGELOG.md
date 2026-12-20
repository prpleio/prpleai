# Changelog

All notable changes to Prple AI are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [1.4.0] - 2026-12-20

### Added
- **Adaptive AI reply wait.** The wait is now chosen per model: light models use the `/netwait` base, standard models 1.5x, heavy and "thinking" models 2.5x, and preview models a further 1.5x. Prple AI also remembers the longest silence each model needed (`latency` in the config) and waits at least twice that long next time.
- **Automatic escalation.** When a read times out, the next retry waits 50% longer (up to 900 s) instead of repeating the same limit.
- `/netwait auto` and `/netwait fixed` to switch the scaling on or off. `/status` shows the effective wait for the current model.
- `/cmdwait [SECONDS]` and `/cmdwait max SECONDS` to control shell-command limits.
- `/steps [N]` to control how many actions the agent may take per request (5 to 500).
- Live status while a command runs: elapsed time, output size and how long it has been quiet.
- **13 new themes:** `cyberpunk`, `neon`, `synthwave`, `vaporwave`, `aurora`, `sakura`, `lava`, `candy`, `rainbow`, `nord`, `gruvbox`, `monokai`, `tokyo` (23 in total). Eight of them draw the logo in several colours.
- `/theme` shows a colour preview after you pick a theme.
- `--help` / `-h` command-line flag.
- Test suite (`tests/`), GitHub Actions CI, `pyproject.toml` (`pip install` now creates a `prpleai` command), `SECURITY.md`, issue and pull-request templates.

### Changed
- **Shell commands are no longer cut off after a fixed 180 seconds.** A command now runs as long as it keeps printing output. It is stopped only after `cmd_idle` seconds of silence (default 600) or `cmd_max` seconds in total (default 7200). The old `timeout` setting is retired.
- **Loop protection is smarter.** A repeated command is only treated as a loop when it returns the same result again and again. Polling a log or retrying a download that gives new output is no longer stopped. Repeats are skipped first, and the task is only aborted after three skipped calls in a row with no new information.
- The default step limit rises from 25 to 60 and is adjustable. Reaching it now pauses with a hint to type `continue`.
- The agent always receives a short built-in note on handling long jobs (run in the background with `nohup`, poll the log, never repeat identical commands), even with custom rules.
- Timeout error hint now explains the automatic behaviour.
- README rewritten as a complete user guide.
- Numeric settings are validated and clamped, so a hand-edited config cannot crash the app.

### Fixed
- `/netwait` applied one fixed wait to every model, so heavy and "thinking" models still timed out unless you raised the number by hand for each one.
- A model that polled a changing log, or retried a download that gave new output, could be stopped as "repeating the same action".
- An unknown theme name in the config no longer breaks the interface.

## [1.3.0] - 2026-12-19

### Changed
- Version bumped to `1.3.0` (the `User-Agent` header became `PrpleAI/1.3`).
- Added repository documentation (`README.md`, `CHANGELOG.md`, `LICENSE`, `CONTRIBUTING.md`, `.gitignore`).

## [1.2.0]

### Added
- Multi-provider support (Google Gemini, Groq, OpenRouter, OpenAI, Anthropic Claude, Cerebras, NVIDIA, GitHub Models, Mistral).
- Live `/` command popup editor and `@file` inline mentions with Termux folder lookup.
- Automatic key rotation, fallback models and providers, retry budget (`/netwait`) and `/ipv4` preference.
- 10 colour themes, arrow-key folder browser (`/cd`), session save/load and custom rules menu (`/rules`).
- Safe tool execution (`run_shell` and `write_file`) with diff previews, `.bak` backups and risky-command confirmation.

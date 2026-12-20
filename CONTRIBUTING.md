# Contributing to Prple AI

Thanks for helping make Prple AI better! This guide keeps contributions quick to review.

## Ground rules

1. **Zero external dependencies.** `prpleai.py` must stay pure Python 3 standard library so it installs anywhere, including Termux.
2. **Python 3.8+.** Do not use newer-only syntax (`match`, `X | Y` type unions, `str.removeprefix`, ...).
3. **Phone-first.** Many users run Prple AI on a narrow Termux screen. Keep banners, menus and messages short and responsive.
4. **Safe by default.** Anything that runs commands or writes files must keep the approval and risky-action checks.
5. **No secrets.** Never commit API keys, `.prpleai_config.json`, saved sessions or logs that contain them.

## Development setup

```bash
git clone https://github.com/prpleio/prpleai.git
cd prpleai
python3 prpleai.py            # run it
python3 -m unittest discover -s tests -v    # run the tests (about 15 seconds)
```

The tests use a temporary home folder, so they never touch your real `~/.prpleai_config.json`.

## Project layout

| Path | Purpose |
| :--- | :--- |
| `prpleai.py` | The whole application |
| `tests/test_prpleai.py` | Unit tests (standard `unittest`) |
| `README.md` | User guide: update it when behaviour changes |
| `CHANGELOG.md` | Release notes: add an entry for every user-visible change |
| `.github/` | CI workflow and issue / pull-request templates |

Inside `prpleai.py` the code is grouped by section comments (`# ---------- network ----------`, `# ---------- agent loop ----------`, ...).

## Common changes

**Add a theme.** Add a line to `THEMES` using `theme(banner, prompt, agent, tool, error, dim, accent)` with ANSI codes (256-colour codes look like `38;5;N`). Optionally add five or six colour numbers to `GRADIENTS` for a multi-colour logo. `tests/` checks that every theme is complete. Add it to the README theme table.

**Add a provider.** For an OpenAI-compatible API add it to `PROVIDERS`, `OPENAI_COMPAT`, `DEFAULTS["models"]` and `ENV_KEYS`, and teach `fetch_models` how to list its models if needed. Document it in the README provider table.

**Change timeouts or limits.** The logic lives in `model_wait`, `with_retries`, `execute` and `LoopGuard`. Add or adjust a test for every behaviour you change.

## Pull requests

1. Fork the repo and create a branch (`feature/short-name` or `fix/short-name`).
2. Make your change, add or update tests, and run the test suite.
3. Update `README.md` and `CHANGELOG.md` if users will notice the change.
4. Open a pull request that explains **what** changed and **why**, and how you tested it (device and Python version if it is terminal-specific).

## Releasing (maintainers)

1. Update `__version__` in `prpleai.py` (the `pyproject.toml` version follows it automatically) and the version badge in `README.md`.
2. Move the notes in `CHANGELOG.md` under a new version heading with the date.
3. Run the tests, commit, tag (`git tag v1.x.y`) and push the tag.
4. Create a GitHub release from the tag.

# Prple AI

**A lightweight, zero-dependency terminal AI coding agent for Termux, Linux, and macOS.**

[![Version](https://img.shields.io/badge/version-1.3.0-8A2BE2)](https://github.com/prpleio/prpleai/releases)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Prple AI runs directly in your terminal using only Python's standard library. It supports 9 AI providers, streaming responses, live `/` command autocomplete, `@file` and screenshot attachments, automatic key/provider fallback, and safe shell/file tool execution with built-in diff previews and risky-command protection.

---

## Features

- **Zero External Dependencies** — Pure Python 3 standard library (`urllib`, `termios`, `json`, etc.).
- **9 AI Providers** — Google Gemini, Groq, OpenRouter, OpenAI, Anthropic Claude, Cerebras, NVIDIA NIM, GitHub Models, and Mistral.
- **Multi-Key & Auto-Fallback** — Save multiple API keys per provider with masked input (`*`). Automatically rotates keys or switches providers on rate limits (`429`) and outages (`503`/`529`).
- **Live Streaming & Mobile-Resilient Networking** — Server-sent events (SSE) streaming with automatic retries, configurable `/netwait` timeout budget, and `/ipv4` preference to avoid mobile-data IPv6 stalls in Termux.
- **Safe Agentic Tools** — `run_shell` (with persistent `cd` and timeouts) and `write_file` (with unified diff preview and automatic `.bak` backups). Dangerous commands always prompt for explicit `yes`.
- **Interactive Terminal UI** — Framed prompt bar, live `/` popup menu, `@file` inline mentions, arrow-key menus, 10 built-in color themes (`purple`, `amoled`, `dracula`, `matrix`, `ocean`, etc.), and a responsive ASCII banner.
- **Session & Rules Management** — Save/load conversations, attach images or text files up to 64 KB, paste multi-line input, and customize persistent agent rules.

---

## Installation

### Termux (APT Repository)
```bash
pkg install prpleai
```

### Manual / Linux / macOS
```bash
git clone https://github.com/prpleio/prpleai.git
cd prpleai
chmod +x prpleai.py
python3 prpleai.py
```

Optional: symlink to run from anywhere:
```bash
ln -s "$(pwd)/prpleai.py" /usr/local/bin/prpleai
```

*(On Termux, use `$PREFIX/bin/prpleai` instead of `/usr/local/bin/prpleai`.)*

---

## Quick Start

1. Run `prpleai` (or `python3 prpleai.py`).
2. Paste your API key when prompted (masked with `*`), or set an environment variable:
   - `GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `CEREBRAS_API_KEY`, `NVIDIA_API_KEY`, `GITHUB_TOKEN`, `MISTRAL_API_KEY`
3. Type `/` for the live command popup, `@` to attach files/screenshots, or `!<cmd>` to run a shell command directly.

---

## Commands

| Command | Description |
| :--- | :--- |
| `/help` | Show available commands |
| `/status` | Display current provider, model, key count, theme, and network settings |
| `/provider` | Switch AI provider (keeps current chat history) |
| `/model [NAME]` | Pick a model from the provider list or set one directly |
| `/key [PROVIDER]` | Add, switch, or remove API keys |
| `/theme` | Switch between 10 color themes |
| `/anim` | Toggle typing/spinner animations |
| `/attach [PATH]` | Attach a recent file or screenshot |
| `/paste` | Multi-line input mode (`END` to send, `/cancel` to abort) |
| `/cd [PATH]` | Browse folders with arrow keys or jump to a path |
| `/retry` | Re-run the last prompt |
| `/undo` | Remove the last exchange from chat history |
| `/new` | Clear the current conversation |
| `/save [NAME]` | Save current chat session |
| `/load [NAME]` | Load a saved chat session |
| `/copy` | Copy the last response to clipboard (requires `termux-api`, `xclip`, or `pbcopy`) |
| `/rules` | View, add, remove, replace, or reset agent rules |
| `/yolo` | Toggle auto-approve for non-risky tool calls |
| `/fallback` | Toggle automatic model/provider fallback on errors |
| `/netwait [10-600]` | Set network wait and retry budget in seconds |
| `/ipv4` | Toggle IPv4 preference (helpful on mobile data) |
| `/exit` | Quit Prple AI |

**Shortcuts:**
- `!<command>` — Run a shell command directly
- `@filename` — Attach a file or screenshot inline (also searches Termux screenshot/download folders)
- `Ctrl+C` — Stop the current request or command
- `Ctrl+D` — Exit

---

## CLI Flags

- `--version` — Print the installed version and exit
- `--yolo` — Enable auto-approve mode and save it to config

---

## Configuration

Settings and sessions are stored securely in your home directory:
- `~/.prpleai_config.json` (`0600` permissions)
- `~/.prpleai_instructions.txt` (custom agent rules)
- `~/.prpleai_sessions/` (`0700` permissions)

---

## License

MIT License — see [LICENSE](LICENSE) for details.

# Prple AI

<<<<<<< HEAD
**A lightweight, zero-dependency terminal AI coding agent for Termux, Linux, and macOS.**

[![Version](https://img.shields.io/badge/version-1.3.0-8A2BE2)](https://github.com/prpleio/prpleai/releases)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Prple AI runs directly in your terminal using only Python's standard library. It supports 9 AI providers, streaming responses, live `/` command autocomplete, `@file` and screenshot attachments, automatic key/provider fallback, and safe shell/file tool execution with built-in diff previews and risky-command protection.
=======
Prple AI is a lightweight Python terminal AI coding agent for Termux, Linux, macOS, and Windows PowerShell. It works with Google Gemini, Groq, OpenRouter, Anthropic Claude, OpenAI GPT, Cerebras, NVIDIA, and Mistral through their APIs.

[![GitHub release](https://img.shields.io/github/v/release/prpleio/prpleai?display_name=tag)](https://github.com/prpleio/prpleai/releases)
[![GitHub license](https://img.shields.io/github/license/prpleio/prpleai)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![GitHub repository](https://img.shields.io/badge/GitHub-prpleio%2Fprpleai-181717?logo=github)](https://github.com/prpleio/prpleai)

![Prple AI terminal demo](assets/demo.svg)

## Features

- Interactive terminal coding agent with Google Gemini, Groq, OpenRouter, Anthropic Claude, OpenAI GPT, Cerebras, NVIDIA, and Mistral.
- Streams API-provider responses using the active terminal theme, with a larger static Prple AI wordmark.
- Can run shell commands and create or update text files, asking for permission before actions.
- Sends desktop/mobile notifications when tasks finish, errors occur, or an action needs approval; notification support uses available system tools.
- Attach source files, text files, and images to a request with `/attach PATH` or `@PATH`.
- Switch providers and models, manage API keys, and customize terminal themes.
- Automatically save conversations with concise purpose-based titles; use `/history` to continue or delete previous chats, and add persistent terminal-agent rules.
- Automatic model/provider fallback, including switching providers when configured keys hit quota limits; temporary network and service failures are reported with a reason and retried at most three times.
- `/savetoken` reduces repeated context and discourages redundant searches and tool calls. Web search is enabled by default for current information and new-tool research; `/websearch off` disables it.

## Installation in Termux

Install the existing Termux APT repository and package:
>>>>>>> 6eb86d0d296b094cd3d9f04be1d01252c4b927c9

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

<<<<<<< HEAD
### Manual / Linux / macOS
=======
Update the package later with:

>>>>>>> 6eb86d0d296b094cd3d9f04be1d01252c4b927c9
```bash
git clone https://github.com/prpleio/prpleai.git
cd prpleai
chmod +x prpleai.py
python3 prpleai.py
```

<<<<<<< HEAD
Optional: symlink to run from anywhere:
=======
## Installation on Linux & macOS

Install with `pipx`:

>>>>>>> 6eb86d0d296b094cd3d9f04be1d01252c4b927c9
```bash
ln -s "$(pwd)/prpleai.py" /usr/local/bin/prpleai
```

<<<<<<< HEAD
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
=======
The project requires Python 3.8 or newer.

## Installation on Windows

Install with pipx from PowerShell:

```powershell
py -m pip install --user pipx
py -m pipx ensurepath
```

Restart PowerShell, then install and launch:

```powershell
py -m pipx install git+https://github.com/prpleio/prpleai.git
prpleai
```

Shell commands run through PowerShell on Windows; use PowerShell syntax in requests that ask the agent to run commands.

## Quick Start & API Keys

Launch the agent:

```bash
prpleai
```

On first use, enter `/provider` and select a provider. Each provider uses its own API key, which can be entered through a masked prompt or supplied through an environment variable:

```bash
export GEMINI_API_KEY="your-gemini-api-key"
# or export GROQ_API_KEY="your-groq-api-key"
# or export OPENROUTER_API_KEY="your-openrouter-api-key"
# or export ANTHROPIC_API_KEY="your-anthropic-api-key"
# or export OPENAI_API_KEY="your-openai-api-key"
# or export CEREBRAS_API_KEY="your-cerebras-api-key"
# or export NVIDIA_API_KEY="your-nvidia-api-key"
# or export MISTRAL_API_KEY="your-mistral-api-key"
```

The supported variables are `GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `CEREBRAS_API_KEY`, `NVIDIA_API_KEY`, and `MISTRAL_API_KEY`. API keys entered after selecting a provider are masked with asterisks and stored in `~/.prpleai_config.json`; treat the config file and environment variables as secrets. Your prompts and attached files are sent to the provider you choose; with `/fallback` enabled, another configured provider may receive them if the current provider fails. Provider API usage may incur charges.

Create API keys in the [Google AI Studio](https://aistudio.google.com/apikey), [Anthropic Console](https://console.anthropic.com/settings/keys), [OpenAI Platform](https://platform.openai.com/api-keys), [Cerebras Cloud](https://cloud.cerebras.ai), [NVIDIA build](https://build.nvidia.com), and [Mistral Console](https://console.mistral.ai) dashboards. Prple AI sends requests directly to each provider's API.

GitHub Models is still listed for compatibility, but GitHub retired its catalog and inference APIs on July 30, 2026. Selecting it displays an unavailable message; no request is sent.

If an AI, model-list, or web request loses its network connection or times out, Prple AI shows the failure reason and retry count, then stops after at most three retries. With `/fallback` enabled, it then tries another available key, model, or provider when possible.

Web search is enabled by default so the agent can look up current information and research new kinds of tools using DuckDuckGo and public web pages. Disable it with `/websearch off`; enable it again with `/websearch on`. No per-request approval is prompted while web search is enabled.

Notifications are on by default and can be toggled with `/notify`. Termux uses `termux-notification` (install the Termux:API package/app); Linux uses `notify-send` when available; Windows uses PowerShell's notification balloon. A terminal bell is used if no native notification service is available.

The app also uses `~/.prpleai_instructions.txt` for custom agent rules and `~/.prpleai_sessions/` for chat history. Chats are saved automatically.

## Usage & Slash Commands

Type `/` or `/help` to display the command list. Commands that accept an optional argument are shown with `[argument]`.

| Command | Purpose |
| --- | --- |
| `/help` | Show commands |
| `/status` | Show current settings |
| `/provider [google\|groq\|openrouter\|claude\|openai\|cerebras\|nvidia\|github\|mistral]` | Select a provider, then manage API keys (`/provider gpt` is an OpenAI alias) |
| `/model [NAME]` | Pick a model or set its name |
| `/theme [NAME]` | Pick a terminal color theme |
| `/anim` | Toggle animations |
| `/websearch` | Toggle automatic web search and page reading |
| `/savetoken [on\|off]` | Reduce repeated context and redundant tool requests |
| `/notify [on\|off]` | Toggle task, error, and approval notifications |
| `/attach [PATH]` | Attach a file or choose a recent file |
| `/paste` | Enter a multi-line request |
| `/cd [PATH]` | Change directory or browse folders |
| `/retry` | Retry the last question |
| `/undo` | Remove the last exchange from chat memory |
| `/new` | Clear the conversation |
| `/history` | Continue or delete a previous chat |
| `/copy` | Copy the last answer when a clipboard tool is available |
| `/rules [TEXT]` | Add, view, remove, or replace agent rules |
| `/yolo` | Toggle automatic approval; when enabled, all actions are allowed |
| `/fallback` | Toggle capable-model and provider fallback |
| `/exit` | Quit |

Other supported input:

- `--version` prints the installed version.
- `--yolo` starts with automatic approval enabled; all actions are allowed without confirmation.
- Prefix a shell command with `!` to run it directly yourself.
- Mention a file as `@PATH` to attach it to the request.
- Press Ctrl+D to quit.

Review shell commands before allowing them. The agent can run commands and modify files; its risky-command checks are not a sandbox.

## Supported Providers

| Provider | API key environment variable |
| --- | --- |
| Google Gemini (`google`) | `GEMINI_API_KEY` |
| Groq (`groq`) | `GROQ_API_KEY` |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` |
| Anthropic Claude (`claude`) | `ANTHROPIC_API_KEY` |
| OpenAI GPT (`openai`) | `OPENAI_API_KEY` |
| Cerebras (`cerebras`) | `CEREBRAS_API_KEY` |
| NVIDIA (`nvidia`) | `NVIDIA_API_KEY` |
| GitHub Models (`github`) | Unavailable (service retired July 30, 2026) |
| Mistral (`mistral`) | `MISTRAL_API_KEY` |
>>>>>>> 6eb86d0d296b094cd3d9f04be1d01252c4b927c9

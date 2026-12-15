# Prple AI

Prple AI is a lightweight Python terminal AI coding agent for Termux, Linux, macOS, and Windows PowerShell. It works with Google Gemini, Groq, and OpenRouter to help with coding tasks from your terminal.

[![GitHub release](https://img.shields.io/github/v/release/prpleio/prpleai?display_name=tag)](https://github.com/prpleio/prpleai/releases)
[![GitHub license](https://img.shields.io/github/license/prpleio/prpleai)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![GitHub repository](https://img.shields.io/badge/GitHub-prpleio%2Fprpleai-181717?logo=github)](https://github.com/prpleio/prpleai)

![Prple AI Terminal Demo](assets/demo.png)

> Screenshot placeholder: replace `assets/demo.png` with an actual terminal screenshot or GIF.

## Features

- Interactive terminal coding agent with Gemini, Groq, OpenRouter, Ollama, and OpenAI-compatible server support.
- Streams AI responses as they arrive, using the active terminal theme and a dimensional Prple AI logo.
- Can run shell commands and create or update text files, asking for permission before actions.
- Sends desktop/mobile notifications when tasks finish, errors occur, or an action needs approval; notification support uses available system tools.
- Attach source files, text files, and images to a request with `/attach PATH` or `@PATH`.
- Switch providers and models, manage API keys, and customize terminal themes, including cyberpunk-inspired palettes.
- Save and resume conversations; add persistent agent rules.
- Optional provider fallback and command-approval mode. `/yolo` controls file and shell approvals; enabling `/websearch` independently allows automatic web access.

## Installation in Termux

Install the existing Termux APT repository and package:

```bash
curl -fsSL https://prpleio.github.io/prpleai/setup.sh | bash
pkg install prpleai
```

Update the package later with:

```bash
pkg update && pkg install prpleai
```

## Installation on Linux & macOS

Install with `pipx`:

```bash
pipx install git+https://github.com/prpleio/prpleai.git
```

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

On first use, enter `/key` and add a key for the selected provider. Keys are entered through a masked prompt and stored in `~/.prpleai_config.json`. Alternatively, set the provider's environment variable before launching:

```bash
export GEMINI_API_KEY="your-gemini-api-key"
# or export GROQ_API_KEY="your-groq-api-key"
# or export OPENROUTER_API_KEY="your-openrouter-api-key"
```

The supported variables are `GEMINI_API_KEY`, `GROQ_API_KEY`, and `OPENROUTER_API_KEY`. API keys entered with `/key` are masked with asterisks and stored in `~/.prpleai_config.json`; treat the config file and environment variables as secrets. Your prompts and attached files are sent to the provider you choose; with `/fallback` enabled, another configured provider may receive them if the current provider fails.

Choose `custom` with `/provider` or use `/providers` to configure an OpenAI-compatible API base URL and model. The default URL is `http://localhost:11434/v1` for Ollama; an API key is optional for local servers and can be added with `/key custom`.

Enable `/websearch` to allow the AI to search DuckDuckGo and read public web pages automatically without per-request approval. Web access is off by default.

Notifications are on by default and can be toggled with `/notify`. Termux uses `termux-notification` (install the Termux:API package/app); Linux uses `notify-send` when available; Windows uses PowerShell's notification balloon. A terminal bell is used if no native notification service is available.

The app also uses `~/.prpleai_instructions.txt` for custom agent rules and `~/.prpleai_sessions/` for saved conversations.

## Usage & Slash Commands

Type `/` or `/help` to display the command list. Commands that accept an optional argument are shown with `[argument]`.

| Command | Purpose |
| --- | --- |
| `/help` | Show commands |
| `/status` | Show current settings |
| `/provider [google\|groq\|openrouter\|custom]` | Switch provider |
| `/providers` | Configure a custom Ollama or OpenAI-compatible server URL |
| `/model [NAME]` | Pick a model or set its name |
| `/key [google\|groq\|openrouter\|custom]` | Add, switch, or remove provider API keys; input is masked with `*` |
| `/theme [NAME]` | Pick a terminal color theme |
| `/anim` | Toggle animations |
| `/websearch` | Toggle automatic web search and page reading |
| `/notify [on\|off]` | Toggle task, error, and approval notifications |
| `/attach [PATH]` | Attach a file or choose a recent file |
| `/paste` | Enter a multi-line request |
| `/cd [PATH]` | Change directory or browse folders |
| `/retry` | Retry the last question |
| `/undo` | Remove the last exchange from chat memory |
| `/new` | Clear the conversation |
| `/save [NAME]` | Save the conversation |
| `/load [NAME]` | Load a saved conversation |
| `/copy` | Copy the last answer when a clipboard tool is available |
| `/rules [TEXT]` | Add, view, remove, or replace agent rules |
| `/yolo` | Toggle automatic approval; when enabled, all actions are allowed |
| `/fallback` | Toggle automatic provider fallback |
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
| Ollama or OpenAI-compatible (`custom`) | Optional; configure with `/providers` |

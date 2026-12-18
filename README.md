# Prple AI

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

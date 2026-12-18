# Prple AI

Prple AI is a lightweight Python terminal AI coding agent for Termux, Linux, macOS, and Windows PowerShell. It works with Google Gemini, Groq, OpenRouter, Claude Code, and ChatGPT Codex to help with coding tasks from your terminal.

[![GitHub release](https://img.shields.io/github/v/release/prpleio/prpleai?display_name=tag)](https://github.com/prpleio/prpleai/releases)
[![GitHub license](https://img.shields.io/github/license/prpleio/prpleai)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![GitHub repository](https://img.shields.io/badge/GitHub-prpleio%2Fprpleai-181717?logo=github)](https://github.com/prpleio/prpleai)

![Prple AI terminal demo](assets/demo.svg)

## Features

- Interactive terminal coding agent with Google Gemini, Groq, OpenRouter, Claude Code, and ChatGPT Codex.
- Streams API-provider responses using the active terminal theme, with a clean Prple AI logo and animated orbiting sparkle.
- Can run shell commands and create or update text files, asking for permission before actions.
- Sends desktop/mobile notifications when tasks finish, errors occur, or an action needs approval; notification support uses available system tools.
- Attach source files, text files, and images to a request with `/attach PATH` or `@PATH`.
- Switch providers and models, manage API keys or sign in through the official Claude Code and Codex CLIs, and customize terminal themes.
- Automatically save conversations with concise purpose-based titles; use `/history` to continue or delete previous chats, and add persistent agent rules.
- Automatic model/provider fallback, network reconnection retries, and increasing-delay retries when a model is temporarily overloaded; `/yolo` controls file and shell approvals, while `/websearch` independently allows automatic web access.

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

On first use, enter `/provider` and select a provider. Google Gemini, Groq, and OpenRouter use API keys, which can be entered through a masked prompt or supplied through an environment variable:

```bash
export GEMINI_API_KEY="your-gemini-api-key"
# or export GROQ_API_KEY="your-groq-api-key"
# or export OPENROUTER_API_KEY="your-openrouter-api-key"
```

The supported variables are `GEMINI_API_KEY`, `GROQ_API_KEY`, and `OPENROUTER_API_KEY`. API keys entered after selecting a provider are masked with asterisks and stored in `~/.prpleai_config.json`; treat the config file and environment variables as secrets. Your prompts and attached files are sent to the provider you choose; with `/fallback` enabled, another configured provider may receive them if the current provider fails.

For Google Gemini, use `/continue with Google` or choose **Continue with Google** in the Google provider's key menu. This opens Google AI Studio so you can sign in and create a Gemini API key; paste that key into Prple AI's masked prompt. Gemini API requests use the API key, not your Google account password or browser session.

Claude and ChatGPT use account authorization through their official command-line tools, not API keys. Install [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) (`claude`) or [OpenAI Codex](https://developers.openai.com/codex/cli) (`codex`), then choose the provider and its **Sign in** option, or run `/continue with Claude` or `/continue with ChatGPT`. Claude Code opens its sign-in interface; Codex runs `codex login`. Provider account plans and billing may apply. Prple AI does not read or store either CLI's credentials. Requests are handed to the selected CLI as a coding agent, so its permission and sandbox settings govern file and command actions; Prple AI's `/yolo` and tool approvals do not override those settings. Image attachments are not currently supported with these two providers.

If an AI, model-list, or web request loses its network connection or times out, Prple AI displays a waiting animation and retries that same step with increasing delays until it can continue or you press Ctrl+C.

Enable `/websearch` to allow the AI to search DuckDuckGo and read public web pages automatically without per-request approval. Web access is off by default.

Notifications are on by default and can be toggled with `/notify`. Termux uses `termux-notification` (install the Termux:API package/app); Linux uses `notify-send` when available; Windows uses PowerShell's notification balloon. A terminal bell is used if no native notification service is available.

The app also uses `~/.prpleai_instructions.txt` for custom agent rules and `~/.prpleai_sessions/` for chat history. Chats are saved automatically.

## Usage & Slash Commands

Type `/` or `/help` to display the command list. Commands that accept an optional argument are shown with `[argument]`.

| Command | Purpose |
| --- | --- |
| `/help` | Show commands |
| `/status` | Show current settings |
| `/provider [google\|groq\|openrouter\|claude\|chatgpt]` | Select a provider, then manage keys or account sign-in |
| `/continue with Google\|Claude\|ChatGPT` | Open the provider's account or API-key setup |
| `/model [NAME]` | Pick a model or set its name |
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

Review shell commands before allowing them. API providers use Prple AI's approval controls; Claude Code and Codex use their own permission and sandbox settings. Neither is a substitute for reviewing changes.

## Supported Providers

| Provider | Connection |
| --- | --- |
| Google Gemini (`google`) | `GEMINI_API_KEY` or masked API key |
| Groq (`groq`) | `GROQ_API_KEY` or masked API key |
| OpenRouter (`openrouter`) | `OPENROUTER_API_KEY` or masked API key |
| Claude (`claude`) | Claude Code CLI (`claude`) account sign-in |
| ChatGPT (`chatgpt`) | OpenAI Codex CLI (`codex`) account sign-in |

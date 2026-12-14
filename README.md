# ⚡ Prple AI

An AI agent for Termux and Linux terminals. Works with Google Gemini, Groq and OpenRouter.

by: @prple.io

## Install (Termux)

```bash
curl -fsSL https://prpleio.github.io/prpleai/setup.sh | bash
pkg install prpleai
prpleai
```

## Update

```bash
pkg update && pkg install prpleai
```

## Install (Linux)

```bash
pipx install git+https://github.com/prpleio/prpleai.git
```

## First run

Type `/key` and paste your own API key. Type `/` to see all commands.

## Safety

- Prple AI can run shell commands and write files. Read each request before allowing it.
- `/yolo` skips most questions. The risky-command check is a safety net, not a sandbox.
- Your chat and attached files are sent to the AI provider you choose. With `/fallback` on, they may go to another provider you have a key for.
- Keys are stored on your device in `~/.prpleai_config.json`. Never share that file.

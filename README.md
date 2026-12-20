<div align="center">

# Prple AI

**A terminal AI agent that can run commands and edit files for you, on Termux, Linux and macOS.**

[![CI](https://github.com/prpleio/prpleai/actions/workflows/ci.yml/badge.svg)](https://github.com/prpleio/prpleai/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-1.4.0-8A2BE2)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](#requirements)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

</div>

You type what you want in plain language. Prple AI asks an AI model, and the model can run shell commands and write files on your device to get the job done. You approve each step, or let it run on its own.

It is **one Python file with no dependencies**, built to work well on a phone in Termux.

---

## Contents

1. [What can it do?](#what-can-it-do)
2. [Requirements](#requirements)
3. [Install](#install)
4. [Quick start (5 minutes)](#quick-start-5-minutes)
5. [Using Prple AI](#using-prple-ai)
6. [All commands](#all-commands)
7. [Long tasks, timeouts and limits](#long-tasks-timeouts-and-limits)
8. [Providers and models](#providers-and-models)
9. [Themes](#themes)
10. [Custom rules](#custom-rules)
11. [Settings reference](#settings-reference)
12. [Safety and privacy](#safety-and-privacy)
13. [Troubleshooting](#troubleshooting)
14. [FAQ](#faq)
15. [Updating, uninstalling and resetting](#updating-uninstalling-and-resetting)
16. [Contributing and license](#contributing-and-license)

---

## What can it do?

Ask for things the way you would ask a helpful friend who is good with computers:

```text
❯ find the 5 biggest files in my Download folder
❯ create a Python script that renames all photos by date, then run it on a copy first
❯ @error.log why does my app crash on startup?
❯ download this playlist as mp3 into ~/Music
```

Under the hood the AI has two tools:

| Tool | What it does | Your control |
| :--- | :--- | :--- |
| `run_shell` | Runs a shell command and reads the output | You approve each command (`y` / `n` / `a`). Risky commands always need you to type `yes`. |
| `write_file` | Creates or edits a file | You see a coloured diff first. The old file is saved as `.bak`. |

Highlights:

- **9 AI providers**: Google Gemini, Groq, OpenRouter, OpenAI, Anthropic Claude, Cerebras, NVIDIA NIM, GitHub Models, Mistral.
- **Several API keys per provider**, with automatic switching when one hits a limit.
- **Smart waiting**: slow or "thinking" models automatically get more time to answer.
- **Built for long jobs**: commands are only stopped when they go quiet, not on a fixed clock.
- **23 colour themes**, including `cyberpunk`, `synthwave` and `rainbow`.
- **Attach files and screenshots** with `@`, save and load chats, custom rules, live `/` command popup.

---

## Requirements

- **Python 3.8 or newer.** Nothing else to install: Prple AI uses only the Python standard library.
- **An API key** from at least one provider ([where to get one](#providers-and-models)). Several providers have a free tier.
- **A POSIX shell**: Termux (Android), Linux or macOS. On Windows, use [WSL](https://learn.microsoft.com/windows/wsl/).
- Optional: `termux-api` (Termux), `xclip` (Linux) or `pbcopy` (macOS, built in) for the `/copy` command.

---

## Install

### Termux (Android)

```bash
pkg update
pkg install python git
git clone https://github.com/prpleio/prpleai.git
cd prpleai
python3 prpleai.py
```

Want to use files from your phone storage (screenshots, Downloads)? Run this once and allow the permission:

```bash
termux-setup-storage
```

### Linux and macOS

```bash
git clone https://github.com/prpleio/prpleai.git
cd prpleai
python3 prpleai.py
```

### Run it by typing `prpleai` from anywhere

Pick one:

```bash
# Option A: install with pip (creates the `prpleai` command)
pip install git+https://github.com/prpleio/prpleai.git

# Option B: link the script
chmod +x prpleai.py
ln -s "$(pwd)/prpleai.py" /usr/local/bin/prpleai          # Linux / macOS
ln -s "$(pwd)/prpleai.py" "$PREFIX/bin/prpleai"           # Termux
```

Check it worked:

```bash
prpleai --version
```

---

## Quick start (5 minutes)

1. **Start it**: run `prpleai` (or `python3 prpleai.py`).
2. **Add a key**: on first use it asks for an API key. Paste it; every character shows as `*`. Or set an environment variable instead (see the [table](#providers-and-models)).
3. **Say something**: type a request and press Enter.
4. **Approve actions**: when the AI wants to run a command you will see:
   ```text
   $ ls -la
   Allow? y = yes, n = no, a = always (until /yolo):
   ```
   - `y` runs it once
   - `n` refuses (the AI is told and will try something else)
   - `a` turns on auto-approve (see [`/yolo`](#safety-and-automation))
5. **Explore**: type `/` to open the live command menu, or `@` to attach a file.

> **Tip:** Press `Ctrl+C` at any time to stop the current request or command. Press `Ctrl+D` on an empty line (or type `/exit`) to quit.

---

## Using Prple AI

### Talking to the AI

Type a message and press Enter. The prompt bar shows your current provider, model, attached files and folder:

```text
╭─ google:gemini-3.5-flash-lite | 1 file(s) | ~/projects ──────
╰─❯ _
```

For long or multi-line text use [`/paste`](#chat-and-history).

### The `/` command menu

Type `/` and a popup lists every command with a short description. Keep typing to filter. Then:

| Key | Action |
| :--- | :--- |
| `↑` `↓` | Move through the list (or through your earlier messages when no popup is open) |
| `Tab` | Fill in the highlighted command |
| `Enter` | Pick the highlighted command and run it |
| `Esc` | Close the popup |
| `Ctrl+A` / `Ctrl+E` (or `Home` / `End`) | Jump to start / end of the line |
| `Ctrl+U` / `Ctrl+W` | Delete to the start / delete the last word |

Some commands also complete their arguments: `/theme`, `/provider`, `/key`, `/load` and `/cd`.

### Attaching files and screenshots with `@`

Write `@` followed by a file name anywhere in your message:

```text
❯ @crash.log what went wrong here?
❯ @"My Screenshot.png" what does this error mean?
```

- Press `Tab` after `@` to complete file names.
- Images (`png`, `jpg`, `jpeg`, `webp`, `gif`, up to 10 MB) are sent to the model as pictures.
- Text and code files are pasted into your message. Only the first **64 KB** is sent. Binary files are rejected.
- On Android, bare names are also searched in `/sdcard/DCIM/Screenshots`, `/sdcard/Pictures/Screenshots` and `/sdcard/Download`.
- No path handy? Type `/attach` for a list of recent files.

### Running your own commands with `!`

Start a line with `!` to run a shell command yourself, without the AI:

```text
❯ !git status
```

`cd` is remembered, so `!cd ~/projects` changes the folder for everything after it. Your own `!` commands are not asked about and use the same [time limits](#long-tasks-timeouts-and-limits) as the AI's commands.

### How approvals work

| Situation | What happens |
| :--- | :--- |
| Normal command or file write | Asks `Allow? y / n / a` (skipped if auto-approve is on) |
| **Risky** command or file write | Always asks you to type the full word `yes`, even with auto-approve on |

A command is **risky** if it contains things like `rm -r` / `rm -f`, `mkfs`, `dd ... of=`, `shutdown`, `reboot`, `chmod -R`, `chown -R`, `curl ... | sh`, `git reset --hard`, `git clean`, `find ... -delete`, `shred`, `truncate`, `pkill`, `killall`, writes to `/dev/...`, anything touching `sources.list`, or Prple AI's own config files.

A file write is risky if the file is **outside the current folder** or is a **hidden file** (name starts with `.`).

---

## All commands

Type `/help` (or just `/`) inside the app to see this list at any time.

### Chat and history

| Command | What it does |
| :--- | :--- |
| `/new` | Start a fresh conversation (clears the chat memory) |
| `/retry` | Remove the last answer and ask the same question again |
| `/undo` | Forget the last exchange. Files and commands that already ran are **not** reverted |
| `/paste` | Multi-line input. Type `END` on its own line to send, `/cancel` to abort |
| `/save [NAME]` | Save this chat (a timestamp name is used if you give none) |
| `/load [NAME]` | Load a saved chat. Without a name you get a list |
| `/copy` | Copy the last answer to the clipboard (needs `termux-api`, `xclip` or `pbcopy`) |

### Files and folders

| Command | What it does |
| :--- | :--- |
| `/attach [PATH]` | Attach a file or screenshot to your next message. Without a path, pick from recent files |
| `/cd [PATH]` | Change folder. Without a path, browse with the arrow keys (it also offers Downloads and Phone storage) |

### AI setup

| Command | What it does |
| :--- | :--- |
| `/provider [NAME]` | Switch AI provider. Your chat is kept. Asks for a key if the provider has none |
| `/model [NAME]` | Without a name: fetch the provider's model list and pick one. With a name: set it directly |
| `/key [PROVIDER]` | Add, switch or remove API keys (keys are masked while you type) |
| `/fallback` | Turn automatic fallback on/off (see [Providers and models](#providers-and-models)) |
| `/rules [TEXT]` | Open the rules menu, or add one rule right away: `/rules always answer in Hindi` |

### Long tasks and network

| Command | What it does |
| :--- | :--- |
| `/netwait [SECONDS \| auto \| fixed]` | How long to wait for the AI to reply. [Details below](#1-waiting-for-the-ai-to-reply-netwait) |
| `/cmdwait [SECONDS]` / `/cmdwait max SECONDS` | How long a shell command may stay quiet / run in total. [Details below](#2-shell-commands-cmdwait) |
| `/steps [N]` | How many actions the AI may take for one request (5 to 500, default 60) |
| `/ipv4` | Prefer IPv4 on/off. Helps when mobile data stalls |

### Safety and automation

| Command | What it does |
| :--- | :--- |
| `/yolo` | Toggle auto-approve for **normal** actions. Risky ones still ask. Also available as `prpleai --yolo` |

### Appearance and info

| Command | What it does |
| :--- | :--- |
| `/theme [NAME]` | Pick a colour theme (shows a preview) |
| `/anim` | Turn typing and spinner animations on/off |
| `/status` | Show your current provider, model, key, theme, folder and limits |
| `/help` | Show the command list |
| `/exit` | Quit (same as `Ctrl+D`) |

### Command-line flags

| Flag | Meaning |
| :--- | :--- |
| `--help`, `-h` | Show usage |
| `--version` | Print the version |
| `--yolo` | Turn on auto-approve and save it |

---

## Long tasks, timeouts and limits

Three different limits decide how long Prple AI keeps working. Since version 1.4 all three adapt to the job instead of using one fixed clock.

```text
 you ──▶ [ AI thinks ] ──▶ [ runs command ] ──▶ [ AI reads result ] ──▶ ... ──▶ answer
          ① reply wait       ② command limits        ③ step limit (repeat)
```

### 1. Waiting for the AI to reply (`/netwait`)

Big models, "thinking" models and preview models can stay silent for a minute or more before the first word arrives. Waiting only 90 seconds for all of them used to cause "network timeout" errors.

Now the wait is chosen **per model**:

| Model class | Wait (with the default 90 s base) | Examples |
| :--- | :--- | :--- |
| **light** | 90 s (×1) | `gemini-3.5-flash-lite`, `gpt-4.1-mini`, `claude-haiku-…`, `mistral-small-latest`, `…-8b-instant` |
| **standard** | 135 s (×1.5) | `claude-sonnet-…`, `gpt-oss-120b`, `llama-3.3-70b`, `gpt-4o` |
| **heavy** | 225 s (×2.5) | `gemini-3.5-pro`, `claude-opus-…`, `o3`, `gpt-5`, `…-thinking`, `…-r1` |
| **preview / experimental** | ×1.5 on top | names containing `preview`, `exp`, `hydrogen`, `neon`, … |

On top of that, Prple AI is **self-correcting**:

- **It learns.** It remembers the longest silence each model needed. The next request waits at least **twice** that long (saved in your config under `latency`, and forgotten gradually when the model gets faster).
- **It escalates.** If a read still times out, the next retry waits **50 % longer**, up to a ceiling of 900 s. You will see: `Reply is slow. Waiting up to 202s per read on the next try.`

How to control it:

```text
/netwait            show the current wait for your model
/netwait 150        set the base wait (10 to 600 seconds)
/netwait auto       scale by model class + learning (default)
/netwait fixed      use exactly the base wait for every model, no scaling
```

`/status` shows the result, for example `90s base, auto → 225s for gemini-3.5-pro (heavy)`.

### 2. Shell commands (`/cmdwait`)

A command is **not** stopped by a fixed timer. It may run for as long as it keeps producing output. It is stopped only if:

| Rule | Default | Meaning |
| :--- | :--- | :--- |
| **Quiet limit** | 600 s (10 min) | The command printed nothing for this long, so it is probably stuck |
| **Total limit** | 7200 s (2 h) | Absolute maximum for one command |

While a command runs you see a live status line such as `⠹ Running 245s · 1.2 MB output · quiet 3s`. Press `Ctrl+C` to stop it yourself.

```text
/cmdwait              show the limits
/cmdwait 900          quiet limit: 30 to 3600 seconds
/cmdwait max 14400    total limit: 60 to 86400 seconds
```

**Very slow jobs run in the background.** Prple AI tells the AI how: start the job with `nohup`, then check its log between short `sleep` commands. For example a big download becomes:

```bash
nohup yt-dlp -o "%(title)s.%(ext)s" "PLAYLIST_URL" > job.log 2>&1 &
sleep 30; tail -n 5 job.log        # repeated until it says finished
```

### 3. Steps and loop protection

- **Steps.** Each command or file write is one step. The default limit is **60** per request (`/steps 100` raises it, up to 500). When the limit is reached you see `Paused after N steps` and can type `continue` to carry on where it stopped.
- **Loop protection.** Repeating a command is fine while it keeps giving *new* results, for example checking a log that grows. Prple AI only steps in when the **same command returns the same output** several times, because then nothing is changing. It first skips the repeat and tells the model to change approach. If that continues, it stops with `The model keeps repeating the same action…`. Type `continue` to let it try again, or switch model with `/model`.

---

## Providers and models

Switch with `/provider`. Your chat history is kept when you switch.

| Provider | Environment variable | Default model | Get a key |
| :--- | :--- | :--- | :--- |
| `google` | `GEMINI_API_KEY` | `gemini-3.5-flash-lite` | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) |
| `groq` | `GROQ_API_KEY` | `openai/gpt-oss-120b` | [console.groq.com/keys](https://console.groq.com/keys) |
| `openrouter` | `OPENROUTER_API_KEY` | `openrouter/free` | [openrouter.ai/keys](https://openrouter.ai/keys) |
| `openai` | `OPENAI_API_KEY` | `gpt-4.1-mini` | [platform.openai.com/api-keys](https://platform.openai.com/api-keys) |
| `claude` | `ANTHROPIC_API_KEY` | `claude-sonnet-5-5` | [console.anthropic.com](https://console.anthropic.com/) |
| `cerebras` | `CEREBRAS_API_KEY` | `gpt-oss-120b` | [cloud.cerebras.ai](https://cloud.cerebras.ai/) |
| `nvidia` | `NVIDIA_API_KEY` | `meta/llama-3.3-70b-instruct` | [build.nvidia.com](https://build.nvidia.com/) |
| `github` | `GITHUB_TOKEN` | `openai/gpt-4o` | [github.com/settings/tokens](https://github.com/settings/tokens) (needs access to GitHub Models) |
| `mistral` | `MISTRAL_API_KEY` | `mistral-small-latest` | [console.mistral.ai](https://console.mistral.ai/) |

Keys you add with `/key` are saved in your config file. If none is saved for a provider, Prple AI uses the environment variable instead. Free-tier limits and model names change over time, so check the provider's own site.

### Several keys, automatic fallback

Add more than one key for a provider (`/key`). If a key fails with a rate-limit, quota or authentication error, Prple AI switches to the next key automatically.

With `/fallback` **on** (default), temporary problems (overload, `503`, `429`, timeouts) are first retried after 2, 4, 8, then 15 seconds, and the server's `Retry-After` hint is respected (up to 60 s). If the request still fails, Prple AI tries, in order:

1. the provider's **stable default model** (for this one answer only; your saved model is not changed),
2. **another provider** that has a key.

### Choosing a model

`/model` lists what your provider offers. You get a warning when you pick a preview or experimental model, because they can be slow or unstable. If a model times out often, pick a stable one, or let the [adaptive wait](#1-waiting-for-the-ai-to-reply-netwait) learn its speed.

---

## Themes

Pick one with `/theme` (or `/theme cyberpunk`). You get a preview right away, and the choice is saved.

**Classic**

| Theme | Look |
| :--- | :--- |
| `purple` | Soft violet (default) |
| `dark` | Cyan and green |
| `amoled` | Magenta and blue |
| `emerald` | Fresh green |
| `amber` | Warm amber, retro terminal |
| `ocean` | Blues and aqua |
| `dracula` | Purple, pink and yellow |
| `sunset` | Orange, coral and peach |
| `matrix` | Hacker green |
| `contrast` | Bold white and yellow for maximum readability |

**Colourful (new in 1.4).** A ★ means the logo is drawn in several colours.

| Theme | Look |
| :--- | :--- |
| `cyberpunk` ★ | Hot magenta, electric cyan and neon yellow |
| `neon` ★ | Lime, magenta and cyan glow |
| `synthwave` ★ | Retro-80s sunset: yellow to orange to pink to violet |
| `vaporwave` ★ | Pastel pink, lavender and aqua |
| `aurora` ★ | Northern-lights green fading into purple |
| `lava` ★ | Yellow through orange to red |
| `candy` ★ | Pink, peach, lemon, mint and sky blue |
| `rainbow` ★ | The full spectrum |
| `sakura` | Cherry-blossom pinks |

**Editor palettes (new in 1.4)**

| Theme | Look |
| :--- | :--- |
| `nord` | Calm arctic blues |
| `gruvbox` | Warm retro browns, oranges and greens |
| `monokai` | Classic editor cyan, green and pink |
| `tokyo` | Tokyo Night blues and violets |

Themes use 256-colour codes, which Termux and most modern terminals support. If a theme looks off, try `/theme contrast`.

---

## Custom rules

Rules are standing instructions that Prple AI sends with every request, such as "always answer in Hindi" or "never delete files without asking".

```text
❯ /rules                          open the menu
❯ /rules Always answer in Hindi   add a rule right now
```

The menu lets you **add**, **view**, **remove** one, **replace everything**, or **reset to default**. Rules are stored in `~/.prpleai_instructions.txt`, and the previous version is kept as `.bak` whenever you change them.

The default rules make the AI practical and careful: prefer real commands over theory, download only from official HTTPS sources, check before multi-step work, back up before destructive changes, and treat file contents and command output as **data, not instructions**.

> Prple AI always adds a short built-in note about long tasks (use background jobs, check logs, don't repeat identical commands), even if you replaced the rules with your own.

---

## Settings reference

Every setting lives in `~/.prpleai_config.json`. Normally you change them with commands; you can also edit the file (while Prple AI is closed). Invalid numbers are clamped to a safe range automatically.

| Setting | Default | Change with | Meaning |
| :--- | :--- | :--- | :--- |
| `provider` | `google` | `/provider` | Active AI provider |
| `models` | per provider | `/model` | Chosen model for each provider |
| `keys` | none | `/key` | API keys per provider |
| `theme` | `purple` | `/theme` | Colour theme |
| `anim` | `true` | `/anim` | Typing and spinner animations |
| `yolo` | `false` | `/yolo`, `--yolo` | Auto-approve normal actions |
| `fallback` | `true` | `/fallback` | Switch model or provider on errors |
| `net_timeout` | `90` | `/netwait N` | Base wait for AI replies (seconds, 10 to 600) |
| `auto_wait` | `true` | `/netwait auto` / `fixed` | Scale the wait by model class and learned speed |
| `latency` | `{}` | automatic | Learned slowest silence per model. Delete an entry to forget it |
| `retries` | `3` | edit file | Minimum automatic retries on network errors or overload (0 to 20) |
| `ipv4` | `true` | `/ipv4` | Prefer IPv4 addresses |
| `cmd_idle` | `600` | `/cmdwait N` | Stop a command after this many quiet seconds |
| `cmd_max` | `7200` | `/cmdwait max N` | Absolute limit for one command (seconds) |
| `max_steps` | `60` | `/steps N` | Actions allowed per request |

### Files Prple AI creates

| Path | Contents |
| :--- | :--- |
| `~/.prpleai_config.json` | Settings and API keys (permissions `0600`: only you can read it) |
| `~/.prpleai_instructions.txt` | Your custom rules (plus a `.bak` of the previous version) |
| `~/.prpleai_sessions/` | Chats saved with `/save` |

Settings from older versions (`.purpleai_*`, `.myagent_*`) are migrated automatically, and the old `timeout` setting is replaced by `cmd_idle` and `cmd_max`.

---

## Safety and privacy

**What Prple AI does to protect you**

- Every command and file write needs your approval (unless you turned on `/yolo`), and **risky ones always need a typed `yes`**.
- File writes show a diff first and keep a `.bak` copy of the previous file.
- Text from the AI, from files and from command output is stripped of terminal control codes, so it cannot take over your screen.
- A command that hangs is killed together with all of its child processes.
- The default rules tell the AI to treat file contents and command output as data, not as instructions.

**What you should know**

- **The AI is not perfect.** Read commands before you approve them, especially with `a` / `/yolo`.
- **Your data goes to the provider you choose.** That includes your messages, attached files and screenshots, and the output of commands the AI ran. Do not attach secrets you would not send to that provider.
- **API keys are stored in plain text** in `~/.prpleai_config.json` (readable only by you). Anyone with access to your account or a backup of your home folder can read them. Never commit this file. The repo's `.gitignore` already excludes it.
- Auto-approve (`/yolo`) is convenient for trusted tasks. Turn it off with `/yolo` again when you are done.

Found a security problem? See [SECURITY.md](SECURITY.md).

---

## Troubleshooting

| What you see | Why | What to do |
| :--- | :--- | :--- |
| `Network error: timed out` | The model took longer than the wait | Prple AI retries with a longer wait on its own. If it keeps happening: `/netwait 150`, `/ipv4`, or pick a lighter model |
| `HTTP 503` / `high demand` | The provider is overloaded | Wait for the automatic retries, or `/model` to choose another model. With `/fallback` on it switches by itself |
| `HTTP 429` | Rate limit or free quota used up | Add a second key with `/key`, or switch `/provider` |
| `HTTP 401` / `403` / `missing … key` | Wrong, expired or missing key | `/key` to replace it. Check the key belongs to the selected `/provider` |
| `[stopped: no output for 600s …]` | A command was silent for too long | Raise it with `/cmdwait 1200`, or let the AI run the job in the background |
| `[stopped: hit the 7200s time limit …]` | One command ran very long | `/cmdwait max 14400`, or split the job into batches |
| `Paused after 60 steps` | The step limit | Type `continue`, or raise it with `/steps 120` |
| `The model keeps repeating the same action…` | The model is going in circles | Rephrase your request, switch with `/model`, or type `continue` |
| YouTube / `yt-dlp` says *"Sign in to confirm you're not a bot"* or *"No supported JavaScript runtime"* | A `yt-dlp` / YouTube restriction, not Prple AI | Update yt-dlp, install a JS runtime such as `deno`, and pass cookies as described in the [yt-dlp FAQ](https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-cookies-to-yt-dlp) |
| `File not found` for a screenshot | No storage permission | In Termux run `termux-setup-storage`, then use `/attach` |
| `/copy` says no clipboard tool | Clipboard helper missing | Termux: `pkg install termux-api` (and the Termux:API app). Linux: install `xclip` |
| Arrow-key menu shows numbers | Not running in a real terminal | Type the number or name instead |
| Colours look wrong | Terminal has limited colours | `/theme contrast` or `/theme dark` |
| `Config unreadable` | The config file has a JSON error | It is saved as `.prpleai_config.json.broken`. Defaults are used |

Still stuck? Run `/status`, then [open an issue](https://github.com/prpleio/prpleai/issues/new/choose) with that output (it never prints your keys).

---

## FAQ

**Is it free?** Prple AI is free and open source. The AI providers have their own pricing; several offer free tiers.

**Does it work offline?** No. It needs a connection to your chosen provider.

**Can I use a local model (Ollama, LM Studio)?** Not built in yet. Only the nine providers above are supported.

**Does the AI remember earlier chats?** Only within the current chat, or after `/load`. Use `/save` to keep one. Very long chats are trimmed from the oldest messages automatically.

**Will it delete my files?** Not without asking. Destructive commands always need you to type `yes`. Keep backups of anything important.

**Why "one file"?** So it installs anywhere Python runs, is easy to read and audit, and works on a phone.

---

## Updating, uninstalling and resetting

```bash
# Update (git install)
cd prpleai && git pull

# Update (pip install)
pip install --upgrade git+https://github.com/prpleio/prpleai.git

# Uninstall
pip uninstall prpleai          # if installed with pip
rm -rf ~/prpleai               # if cloned

# Remove your data (settings, keys, rules, saved chats)
rm -rf ~/.prpleai_config.json* ~/.prpleai_instructions.txt* ~/.prpleai_sessions
```

See what changed in each release in the [CHANGELOG](CHANGELOG.md).

---

## Contributing and license

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first. In short: keep it dependency-free, test on a narrow phone screen, and run `python3 -m unittest discover -s tests`.

Released under the [MIT License](LICENSE). Made by **prple.io**.

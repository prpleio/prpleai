# Contributing to Prple AI

Thanks for your interest in improving Prple AI!

## Guidelines

1. **Zero External Dependencies** — Keep the core `prpleai.py` script strictly Python 3 standard library so it stays easy to install on Termux, Linux, and macOS.
2. **Test on Narrow Screens** — Remember many users run Prple AI on mobile phones in Termux. Keep output, menus, and banners responsive.
3. **Pull Requests** — Fork the repo, create a feature branch, test your changes with `python3 prpleai.py`, and open a clear PR describing what changed and why.
4. **Security** — Never commit API keys, `.prpleai_config.json`, or session files.

# Changelog

All notable changes to Prple AI will be documented in this file.

## [1.3.0] - 2026-12-19
### Changed
- Bumped version to `1.3.0` (updated `User-Agent` header to `PrpleAI/1.3`).
- Added repository documentation (`README.md`, `CHANGELOG.md`, `LICENSE`, `CONTRIBUTING.md`, `.gitignore`).

## [1.2.0]
### Added
- Multi-provider support (Google Gemini, Groq, OpenRouter, OpenAI, Anthropic Claude, Cerebras, NVIDIA, GitHub Models, Mistral).
- Live `/` command popup editor and `@file` inline mentions with Termux folder lookup.
- Automatic key rotation, fallback models/providers, retry budget (`/netwait`), and `/ipv4` preference.
- 10 color themes, arrow-key folder browser (`/cd`), session save/load, and custom rules menu (`/rules`).
- Safe tool execution (`run_shell` and `write_file`) with diff previews, `.bak` backups, and risky-command confirmation.

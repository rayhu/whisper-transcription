# Repository Guidelines

Use this guide to keep changes aligned with the Whisper Transcription Service’s hardware-aware batch focus.

## Project Structure & Module Organization
Core code stays in `src/` (`cli.py`, `transcription/`, `utils/`). Inputs live in `audio/input/`, outputs in `transcriptions/{txt,json,srt,vtt}`. Configuration resides in `config/config.yaml`, notebooks in `notebooks/`; keep experiments there to avoid cluttering `src/`.

## Build, Test, and Development Commands
- `uv venv && source .venv/bin/activate`: create/enter the virtual environment.
- `uv pip install -e ".[dev]" && uv pip install torch torchaudio`: install project + dev tooling.
- `python src/cli.py audio/input/sample.mp3 --batch`: smoke-test the CLI locally.
- `uv run pytest`: run the suite; CI should mirror this command.
- `uv run black src tests && uv run ruff check src tests`: format and lint before a PR.

## Coding Style & Naming Conventions
Python files use 4-space indentation, `snake_case` for functions/variables, and `PascalCase` only for classes. Stay within the 100-character limit enforced by Black/Ruff, and run `uv run black` before committing. Prefer typed structures (dataclasses or TypedDicts) when returning metadata, and keep CLI flags lowercase with hyphenated long names to match `argparse`.

## Testing Guidelines
Pytest discovers tests under `tests/` using `test_*.py` modules and `Test*` classes. Mirror production names (e.g., `test_transcriber.py`) and assert CUDA/MPS/CPU fallbacks via mocks so GPU availability does not gate CI. Store trimmed, synthetic audio fixtures in `tests/fixtures/` to validate both the transcription pipeline and the hardware utilities without leaking real recordings.

## Commit & Pull Request Guidelines
Follow the terse, imperative style already in history (`Add initial project structure…`, `Update README and uv.lock…`). Keep subject lines under ~72 characters and add body text only when extra context or issue links are needed. Pull requests should summarize scope, list verification steps (`uv run pytest`, representative CLI command), and attach screenshots or logs when output formats change. Flag configuration or dependency shifts so downstream automation stays in sync.

## Configuration & Security Notes
Never hardcode API keys or FFmpeg paths; rely on environment variables surfaced via `config/config.yaml`. Document new knobs in that YAML plus the README/QUICKSTART, defaulting to CPU-safe values when accelerators are absent. Audio samples often contain sensitive content, so scrub them before committing and prefer synthetic fixtures for demos and regression tests.

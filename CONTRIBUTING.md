# Contributing to img-alt-audit

Thanks for helping out.

## Development setup

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
ruff check . && ruff format --check . && mypy && pytest
```

All four must pass; CI runs them on Python 3.11, 3.12 and 3.13. Tests never touch the network.

## Pull requests

- One change per PR, with a test.
- Update `CHANGELOG.md` under *Unreleased*.
- Keep the library dependency-free.

## Good first issues

- Check `<input type=image>` and `<area>` alt
- Check SVG `<title>` for inline SVGs
- Add SARIF output
- Read a sitemap and fetch pages (opt-in)
- Configurable generic-word list
- Bangla generic words (ছবি, লোগো)
- Report images inside `<picture>` once
- Add a GitHub Action example

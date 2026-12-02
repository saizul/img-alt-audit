# img-alt-audit

[![CI](https://github.com/saizul/img-alt-audit/actions/workflows/ci.yml/badge.svg)](https://github.com/saizul/img-alt-audit/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/saizul/img-alt-audit?sort=semver)](https://github.com/saizul/img-alt-audit/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/saizul/img-alt-audit?style=social)](https://github.com/saizul/img-alt-audit/stargazers)

**Find the images screen readers and search engines cannot understand, across a whole static build, in seconds.**

Missing alt text is the most common accessibility failure on the web, and alt text like `IMG_2041.jpg` or `image` is barely better. `img-alt-audit` scans HTML files or entire build folders and reports each problem with its line number and a fix.

## Checks

| Code | Level | Meaning |
| --- | --- | --- |
| `missing-alt` | error | `<img>` without `alt` (and not marked decorative) |
| `filename-alt` | error | alt is a file name, camera name (`DSC_0012`) or the image's own file stem |
| `empty-link-alt` | error | `alt=""` on an image that is the only content of a link |
| `generic-alt` | warning | `image`, `logo`, `photo`, `icon` and similar |
| `redundant-prefix` | warning | starts with "image of" / "picture of" |
| `too-long` | warning | longer than `--max-length` (default 125) |
| `decorative-with-alt` | warning | `role=presentation` or `aria-hidden` but alt text set |
| `duplicate-alt` | warning | the same alt on different images |

`alt=""` on decorative images is correct and is not reported. `aria-label` counts as alt text. Lazy-loaded `data-src` images are included.

## Quick start

```bash
img-alt-audit dist/
img-alt-audit index.html --json
img-alt-audit public/ --strict --ignore duplicate-alt
```

```python
from img_alt_audit import audit_html

report = audit_html(html)
for f in report.findings:
    print(f)
```

## Exit codes

`0` clean, `1` errors (or warnings with `--strict`), `2` unreadable file.

## Install

```bash
pip install git+https://github.com/saizul/img-alt-audit@v0.1.0
```

Python 3.11+, no runtime dependencies. Wheels and an sdist are attached to each [GitHub release](https://github.com/saizul/img-alt-audit/releases).

## Roadmap and good first issues

- Check `<input type=image>` and `<area>` alt
- Check SVG `<title>` for inline SVGs
- Add SARIF output
- Read a sitemap and fetch pages (opt-in)
- Configurable generic-word list
- Bangla generic words (ছবি, লোগো)
- Report images inside `<picture>` once
- Add a GitHub Action example

## Contributing

Issues and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Security reports: [SECURITY.md](SECURITY.md).

## License

MIT, Saizul Amin.

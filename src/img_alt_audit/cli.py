"""Command line interface: img-alt-audit FILE|DIR..."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import Report, audit_html


def _files(paths: list[str]) -> list[Path]:
    out: list[Path] = []
    for p in paths:
        path = Path(p)
        if path.is_dir():
            out.extend(sorted(x for x in path.rglob("*") if x.suffix.lower() in (".html", ".htm")))
        else:
            out.append(path)
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="img-alt-audit", description="Audit image alt text in HTML.")
    p.add_argument("--version", action="version", version=f"img-alt-audit {__version__}")
    p.add_argument("paths", nargs="+", help="HTML files or directories (searched recursively)")
    p.add_argument("--max-length", type=int, default=125)
    p.add_argument("--json", action="store_true")
    p.add_argument("--strict", action="store_true", help="fail on warnings too")
    p.add_argument("--ignore", action="append", default=[], help="finding code to skip")
    args = p.parse_args(argv)
    reports: dict[str, Report] = {}
    for f in _files(args.paths):
        try:
            r = audit_html(f.read_text(encoding="utf-8", errors="replace"), args.max_length)
        except OSError as exc:
            print(f"img-alt-audit: {exc}", file=sys.stderr)
            return 2
        r.findings = [x for x in r.findings if x.code not in args.ignore]
        reports[str(f)] = r
    total_img = sum(r.images for r in reports.values())
    errors = sum(r.errors for r in reports.values())
    warnings = sum(r.warnings for r in reports.values())
    if args.json:
        print(json.dumps({k: v.as_dict() for k, v in reports.items()}, indent=2))
    else:
        for k, r in reports.items():
            for x in r.findings:
                print(f"{k}: {x}")
        print(
            f"{len(reports)} file(s), {total_img} image(s), "
            f"{errors} error(s), {warnings} warning(s)"
        )
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())

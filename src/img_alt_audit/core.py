"""Audit image alternative text in HTML for accessibility and SEO."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import PurePosixPath
from typing import Any
from urllib.parse import unquote, urlsplit

GENERIC = {
    "image",
    "img",
    "photo",
    "picture",
    "pic",
    "graphic",
    "logo",
    "icon",
    "banner",
    "thumbnail",
    "untitled",
    "placeholder",
    "spacer",
    "screenshot",
    # Bangla
    "ছবি",
    "চিত্র",
    "লোগো",
    "আইকন",
    "ব্যানার",
}
REDUNDANT_PREFIX = re.compile(r"^(an? )?(image|picture|photo|graphic|screenshot) of\b", re.I)
FILENAME = re.compile(r"^[\w\-]+\.(jpe?g|png|gif|webp|avif|svg|bmp|tiff?)$", re.I)
CAMERA = re.compile(r"^(img|dsc|dscn|pxl|photo|image|screen ?shot)[_\- ]?\d", re.I)


@dataclass
class Finding:
    code: str
    level: str  # error | warning
    src: str
    line: int
    message: str
    alt: str | None = None

    def __str__(self) -> str:
        shown = "(none)" if self.alt is None else repr(self.alt)
        return f"{self.level}: line {self.line} {self.code} {self.src} alt={shown}: {self.message}"


@dataclass
class Report:
    images: int = 0
    findings: list[Finding] = field(default_factory=list)

    @property
    def errors(self) -> int:
        return sum(f.level == "error" for f in self.findings)

    @property
    def warnings(self) -> int:
        return sum(f.level == "warning" for f in self.findings)

    def as_dict(self) -> dict[str, Any]:
        return {
            "images": self.images,
            "errors": self.errors,
            "warnings": self.warnings,
            "findings": [f.__dict__ for f in self.findings],
        }


@dataclass
class _Img:
    src: str
    alt: str | None
    line: int
    decorative: bool
    in_link: bool
    link_has_text: bool = False


class _Parser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.images: list[_Img] = []
        self._links: list[tuple[list[_Img], list[str]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if tag == "a":
            self._links.append(([], []))
            return
        is_area = tag == "area" and a.get("href") is not None
        is_input = tag == "input" and (a.get("type") or "").lower() == "image"
        if is_area or is_input:
            alt = a.get("alt")
            if alt is None:
                alt = a.get("aria-label")
            src = a.get("href") or a.get("src") or "(no src)"
            self.images.append(_Img(src, alt, self.getpos()[0], False, True))
            return
        if tag == "img":
            role = (a.get("role") or "").lower()
            decorative = role in ("presentation", "none") or a.get("aria-hidden") == "true"
            label = a.get("aria-label") or a.get("aria-labelledby")
            alt = a.get("alt")
            if alt is None and label:
                alt = label
            src = a.get("src") or a.get("data-src") or "(no src)"
            img = _Img(src, alt, self.getpos()[0], decorative, bool(self._links))
            self.images.append(img)
            if self._links:
                self._links[-1][0].append(img)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)

    def handle_data(self, data: str) -> None:
        if self._links and data.strip():
            self._links[-1][1].append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._links:
            imgs, texts = self._links.pop()
            for i in imgs:
                i.link_has_text = bool("".join(texts).strip())


def _stem(src: str) -> str:
    path = unquote(urlsplit(src).path)
    return PurePosixPath(path).stem.lower()


def audit_html(html: str, max_len: int = 125) -> Report:
    p = _Parser()
    p.feed(html)
    p.close()
    rep = Report(images=len(p.images))
    alts: dict[str, list[_Img]] = {}
    for img in p.images:
        alt = img.alt
        add = rep.findings.append
        if alt is None:
            if img.decorative:
                continue
            add(
                Finding(
                    "missing-alt",
                    "error",
                    img.src,
                    img.line,
                    'add alt text, or alt="" if decorative',
                )
            )
            continue
        text = alt.strip()
        if not text:
            if img.in_link and not img.link_has_text:
                add(
                    Finding(
                        "empty-link-alt",
                        "error",
                        img.src,
                        img.line,
                        "only content of a link; describe the link target",
                        alt,
                    )
                )
            continue
        low = text.lower()
        if FILENAME.match(text) or CAMERA.match(text) or (_stem(img.src) and low == _stem(img.src)):
            add(
                Finding(
                    "filename-alt",
                    "error",
                    img.src,
                    img.line,
                    "alt is a file name; describe the image",
                    alt,
                )
            )
        elif low.strip(" .") in GENERIC:
            add(
                Finding(
                    "generic-alt",
                    "warning",
                    img.src,
                    img.line,
                    "alt is too generic to be useful",
                    alt,
                )
            )
        if REDUNDANT_PREFIX.match(text):
            add(
                Finding(
                    "redundant-prefix",
                    "warning",
                    img.src,
                    img.line,
                    "screen readers already say 'image'; drop the prefix",
                    alt,
                )
            )
        if len(text) > max_len:
            add(
                Finding(
                    "too-long",
                    "warning",
                    img.src,
                    img.line,
                    f"{len(text)} chars (> {max_len}); move detail to a caption",
                    alt,
                )
            )
        if img.decorative:
            add(
                Finding(
                    "decorative-with-alt",
                    "warning",
                    img.src,
                    img.line,
                    "hidden from assistive tech but has alt text",
                    alt,
                )
            )
        alts.setdefault(low, []).append(img)
    for imgs in alts.values():
        srcs = {i.src for i in imgs}
        if len(imgs) > 1 and len(srcs) > 1:
            for i in imgs[1:]:
                rep.findings.append(
                    Finding(
                        "duplicate-alt",
                        "warning",
                        i.src,
                        i.line,
                        f"same alt as {len(imgs) - 1} other image(s)",
                        i.alt,
                    )
                )
    rep.findings.sort(key=lambda f: f.line)
    return rep

#!/usr/bin/env python3
"""Offline checks for the generated site. Exit 1 with a list of problems.

- the CNAME file names the custom domain
- the stylesheet and icons exist, and every page links them
- every app in src/apps/ has a generated page and the root page links to it
- every page has the basics (doctype, lang, title, viewport, one h1) and balanced tags
- every internal link and mailto address resolves
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOMAIN = "privacy.missmercury.studio"
VOID = {"meta", "link", "br", "hr", "img", "input"}
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.errors, self.links = [], [], []
        self.h1 = 0
        self.title = ""
        self.in_title = False
        self.viewport = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self.in_title = True
        if tag == "meta" and a.get("name") == "viewport":
            self.viewport = True
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"unexpected </{tag}> (open: {self.stack[-1] if self.stack else 'none'})")
        else:
            self.stack.pop()

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def main():
    problems = []
    cname = (ROOT / "CNAME").read_text(encoding="utf-8").strip() if (ROOT / "CNAME").exists() else ""
    if cname != DOMAIN:
        problems.append(f"CNAME must contain {DOMAIN} (found {cname!r}); losing it drops the custom domain")

    slugs = []
    for path in sorted((ROOT / "src" / "apps").glob("*.json")):
        if not SLUG.match(path.stem):
            problems.append(f"src/apps/{path.name}: file name must be lowercase letters, digits and hyphens")
        data = json.loads(path.read_text(encoding="utf-8"))
        required = ["name", "tagline"] if data.get("custom") else             ["name", "tagline", "description", "reads", "storage_extra", "backup_extra"]
        if data.get("custom") and not (ROOT / "src" / "custom" / f"{path.stem}.html").exists():
            problems.append(f"src/apps/{path.name}: custom app has no src/custom/{path.stem}.html")
        for key in required:
            if key not in data:
                problems.append(f"src/apps/{path.name}: missing '{key}'")
        slugs.append(path.stem)

    pages = {"index.html": ROOT / "index.html"}
    for slug in slugs:
        pages[f"{slug}/index.html"] = ROOT / slug / "index.html"
    for rel, path in pages.items():
        if not path.exists():
            problems.append(f"{rel}: not generated (run python tools/build.py)")

    for asset in ("style.css", "favicon.ico", "icon-192.png", "icon-512.png", "apple-touch-icon.png"):
        if not (ROOT / asset).exists():
            problems.append(f"{asset} is missing")

    combined_links = set()
    for rel, path in pages.items():
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        page = Page()
        page.feed(text)
        if not text.lstrip().lower().startswith("<!doctype html>"):
            problems.append(f"{rel}: missing doctype")
        if '<html lang="' not in text:
            problems.append(f"{rel}: <html> needs a lang")
        if not page.title.strip():
            problems.append(f"{rel}: empty title")
        if not page.viewport:
            problems.append(f"{rel}: missing viewport meta")
        if page.h1 != 1:
            problems.append(f"{rel}: expected one h1, found {page.h1}")
        problems += [f"{rel}: {e}" for e in page.errors]
        if page.stack:
            problems.append(f"{rel}: unclosed tags {page.stack}")
        for needed in ('href="/style.css"', 'href="/favicon.ico"', 'href="/apple-touch-icon.png"'):
            if needed not in text:
                problems.append(f"{rel}: missing {needed}")
        if "[[" in text:
            problems.append(f"{rel}: unfilled placeholder")
        for href in page.links:
            if href.startswith("mailto:"):
                if not re.fullmatch(r"mailto:[^@\s]+@[^@\s]+\.[^@\s]+", href):
                    problems.append(f"{rel}: bad mailto {href}")
            elif href.startswith("/"):
                target = ROOT / href.strip("/") / "index.html" if href != "/" else ROOT / "index.html"
                if not target.exists():
                    problems.append(f"{rel}: link {href} has no page")
                if rel == "index.html":
                    combined_links.add(href)
            elif not href.startswith("https://"):
                problems.append(f"{rel}: link {href} must be absolute-path, mailto or https")
    for slug in slugs:
        if f"/{slug}/" not in combined_links:
            problems.append(f"index.html (the root page) does not link to /{slug}/")

    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print(f"ok: {len(pages)} pages, {len(slugs)} apps")


if __name__ == "__main__":
    main()

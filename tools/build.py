#!/usr/bin/env python3
"""Generate the site from src/.

    python tools/build.py           write the files
    python tools/build.py --check   fail if the committed files are stale

Sources:
  src/site.json            studio name, contact address, effective date, index page text
  src/apps/<slug>.json     one file per app; the file name is the page's URL (/<slug>/)
  src/policy.html.tmpl     the policy text shared by the generated app pages
  src/custom/<slug>.html   hand-written policy for an app whose JSON has "custom": true
  src/index.html.tmpl      the root page, which lists every app
  src/style.css            copied to /style.css

Outputs: index.html, <slug>/index.html for each app, style.css. The icons come from
tools/make_favicon.py and are committed as they are.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"

HEAD_LINKS = """<link rel="stylesheet" href="/style.css">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" href="/icon-192.png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">"""


def load_apps():
    apps = []
    for path in sorted((SRC / "apps").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["slug"] = path.stem
        apps.append(data)
    if not apps:
        sys.exit("no apps in src/apps/")
    return apps


def fill(text, values, source):
    def sub(match):
        key = match.group(1)
        if key not in values:
            sys.exit(f"{source}: unknown placeholder [[{key}]]")
        return values[key]
    return re.sub(r"\[\[(\w+)\]\]", sub, text)


def sentence_case(text):
    return text[0].upper() + text[1:]


def join_names(items):
    if len(items) <= 2:
        return " and ".join(items)
    return ", ".join(items[:-1]) + ", and " + items[-1]


def common(site):
    return dict(studio=site["studio"], contact=site["contact"], effective=site["effective"], head_links=HEAD_LINKS,
                index_title=site["index_title"], index_description=site["index_description"])


def render_app(template, site, app):
    values = common(site)
    values.update(name=app["name"], reads=app["reads"])
    values["who"] = (f"<p>This policy covers <strong>{app['name']}</strong>, an Android app from {site['studio']}. "
                     f"It is a widget for the cover screen of Samsung Galaxy Z Flip phones that {app['description']}. "
                     "It is not an official YouTube or Google product and is not affiliated with or endorsed by "
                     "YouTube or Google.</p>")
    values["storage_extra"] = "".join(f"  <li>{sentence_case(x)}.</li>\n" for x in app["storage_extra"])
    values["backup_items"] = join_names(["the short track list"] + app["backup_extra"])
    return fill(template, values, f"policy template ({app['slug']})")


def render_index(template, site, apps):
    values = common(site)
    values["app_items"] = "\n".join(
        f'  <li><a href="/{a["slug"]}/">{a["name"]}</a>: {a["tagline"]}</li>' for a in apps)
    return fill(template, values, "index template")


def outputs():
    site = json.loads((SRC / "site.json").read_text(encoding="utf-8"))
    apps = load_apps()
    policy = (SRC / "policy.html.tmpl").read_text(encoding="utf-8")
    pages = {ROOT / "index.html": render_index((SRC / "index.html.tmpl").read_text(encoding="utf-8"), site, apps),
             ROOT / "style.css": (SRC / "style.css").read_text(encoding="utf-8")}
    for app in apps:
        if app.get("custom"):
            custom = (SRC / "custom" / f"{app['slug']}.html").read_text(encoding="utf-8")
            html = fill(custom, common(site), f"src/custom/{app['slug']}.html")
        else:
            html = render_app(policy, site, app)
        pages[ROOT / app["slug"] / "index.html"] = html
    return {path: text.replace("\r\n", "\n") for path, text in pages.items()}


def main():
    check = "--check" in sys.argv[1:]
    stale = []
    for path, text in outputs().items():
        rel = path.relative_to(ROOT).as_posix()
        current = path.read_text(encoding="utf-8").replace("\r\n", "\n") if path.exists() else None
        if current == text:
            continue
        stale.append(rel)
        if not check:
            path.parent.mkdir(exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print("wrote", rel)
    if check and stale:
        sys.exit("stale generated files (run python tools/build.py): " + ", ".join(stale))
    if not stale:
        print("up to date")


if __name__ == "__main__":
    main()

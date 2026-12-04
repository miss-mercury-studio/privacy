#!/usr/bin/env python3
"""Generate the privacy pages from src/ (one template, one JSON file per app).

    python tools/build.py           write the pages
    python tools/build.py --check   fail if the committed pages are stale

Outputs: index.html (all apps combined, the URL in the Play listings) and
<slug>/index.html per app, where <slug> is the file name in src/apps/.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
NUMBER_WORDS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}

PLURAL = dict(the_apps="the apps", The_apps="The apps", the_apps_poss="the apps'", The_apps_poss="The apps'",
              They="They", they="they", their="their", apps="apps", do="do", have="have", read="read",
              ask="ask", ignore="ignore", download="download", show="show", include="include",
              keep="keep", send="send", are="are")
SINGULAR = dict(the_apps="the app", The_apps="The app", the_apps_poss="the app's", The_apps_poss="The app's",
                They="It", they="it", their="its", apps="app", do="does", have="has", read="reads",
                ask="asks", ignore="ignores", download="downloads", show="shows", include="includes",
                keep="keeps", send="sends", are="is")


def load_apps():
    apps = []
    for path in sorted((SRC / "apps").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["slug"] = path.stem
        apps.append(data)
    if not apps:
        sys.exit("no apps in src/apps/")
    return apps


def fill(text, values):
    def sub(match):
        key = match.group(1)
        if key not in values:
            sys.exit(f"unknown placeholder [[{key}]]")
        return values[key]
    return re.sub(r"\[\[(\w+)\]\]", sub, text)


def join_names(names, last="and"):
    if len(names) <= 2:
        return f" {last} ".join(names)
    return ", ".join(names[:-1]) + f", {last} " + names[-1]


def nav(apps, current):
    def item(slug, label, href):
        return f"<strong>{label}</strong>" if slug == current else f'<a href="{href}">{label}</a>'
    parts = [item(None, "Both apps" if len(apps) == 2 else "All apps", "/")]
    parts += [item(a["slug"], a["name"], f"/{a['slug']}/") for a in apps]
    return '<p class="meta">Policies: ' + " &middot; ".join(parts) + "</p>"


def render(template, site, apps, current):
    """current is None for the combined page, else an app's slug."""
    one = next((a for a in apps if a["slug"] == current), None)
    scope = [one] if one else apps
    values = dict(SINGULAR if one else PLURAL)
    names = join_names([a["name"] for a in scope])
    values.update(studio=site["studio"], contact=site["contact"], effective=site["effective"],
                  names=names, nav=nav(apps, current))
    if one:
        values["description_subject"] = f"the {names} Android app"
        values["who"] = (f"<p>This policy covers <strong>{one['name']}</strong>, an Android app from {site['studio']}. "
                         f"It is a widget for the cover screen of Samsung Galaxy Z Flip phones that {one['description']}. "
                         "It is not an official YouTube or Google product and is not affiliated with or endorsed by "
                         "YouTube or Google.</p>")
        values["storage_extra"] = "".join(f"  <li>{x[0].upper() + x[1:]}.</li>\n" for x in one["storage_extra"])
    else:
        values["description_subject"] = f"the {names} Android apps"
        count = NUMBER_WORDS.get(len(apps), str(len(apps)))
        bold = join_names([f"<strong>{a['name']}</strong>" for a in apps])
        blurb = fill(site["combined_blurb"], {"All": "Both" if len(apps) == 2 else "All"})
        values["who"] = (f"<p>This policy covers {count} Android apps from the same developer, {site['studio']}: {bold}. "
                         f"{blurb}</p>")
        values["storage_extra"] = "".join(
            f"  <li>In {a['name']}, {x}.</li>\n" for a in apps for x in a["storage_extra"])
    backups = ["the short track list"] + [x for a in scope for x in a["backup_extra"]]
    values["backup_items"] = join_names(backups)
    return fill(template, values)


def outputs():
    template = (SRC / "policy.html.tmpl").read_text(encoding="utf-8")
    site = json.loads((SRC / "site.json").read_text(encoding="utf-8"))
    apps = load_apps()
    pages = {ROOT / "index.html": render(template, site, apps, None)}
    for app in apps:
        pages[ROOT / app["slug"] / "index.html"] = render(template, site, apps, app["slug"])
    return pages


def main():
    check = "--check" in sys.argv[1:]
    stale = []
    for path, html in outputs().items():
        rel = path.relative_to(ROOT).as_posix()
        current = path.read_text(encoding="utf-8").replace("\r\n", "\n") if path.exists() else None
        if current == html:
            continue
        stale.append(rel)
        if not check:
            path.parent.mkdir(exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(html)
            print("wrote", rel)
    if check and stale:
        sys.exit("stale generated pages (run python tools/build.py): " + ", ".join(stale))
    if not stale:
        print("pages up to date")


if __name__ == "__main__":
    main()

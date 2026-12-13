# privacy

Privacy policy pages for the Miss Mercury Studio apps, served by GitHub Pages at
<https://privacy.missmercury.studio/>.

| URL | Page |
|---|---|
| `/` | Index of the apps, each linking to its own policy |
| `/cover-player/` | Cover Player policy. **This is the URL in the Cover Player Play listing.** |
| `/cover-queue/` | Cover Queue policy. **This is the URL in the Cover Queue Play listing.** |
| `/hgcommlink/` | hgCOMMLINK policy (hand-written, see "Custom policies") |
| `/hgpacer/` | hgPacer policy (hand-written, see "Custom policies") |

The root is an index, not a policy, so do not use it as a Play Console URL.

The HTML files, `style.css` and the icons are committed. Edit the sources, never the generated HTML.

## Layout

| Path | What it is |
|---|---|
| `src/policy.html.tmpl` | The policy text shared by the generated app pages. `[[name]]` marks a placeholder. |
| `src/apps/<slug>.json` | One file per app. The file name is the page's URL (`cover-player.json` becomes `/cover-player/`). |
| `src/custom/<slug>.html` | A hand-written policy, used instead of the template when the app's JSON has `"custom": true`. |
| `src/site.json` | Studio name, contact address, effective date, root page title and description. |
| `src/index.html.tmpl` | The root page. The list of apps comes from `src/apps/`. |
| `src/style.css` | The shared stylesheet, copied to `/style.css`. |
| `src/favicon-source.jpg` | The source image for the icons. |
| `tools/build.py` | Generates the pages and `style.css`. |
| `tools/check.py` | Offline checks: CNAME, assets, every app page exists and is linked, tags balance, links resolve. |
| `tools/make_favicon.py` | Makes `favicon.ico`, `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` from the source image (needs Pillow). |
| `CNAME` | The custom domain. Do not delete. |

## Changing the policy

1. Edit `src/policy.html.tmpl` (all generated pages), the app's JSON (one page) or its custom HTML.
2. `python tools/build.py`
3. `python tools/check.py`
4. Open a pull request with the sources and the regenerated pages. CI fails if the pages are stale.

If what an app collects, stores or sends changes, change the policy **before** the release, and update
the effective date in `src/site.json`. A material change should also be mentioned in the app's release notes.

## Adding an app

1. Create `src/apps/<slug>.json`:

   ```json
   {
     "name": "Cover Something",
     "tagline": "one line for the root page",
     "description": "what the widget does, finishing the sentence \"a widget ... that\"",
     "reads": "What the app reads, as one paragraph (HTML allowed).",
     "storage_extra": ["anything this app keeps on the phone beyond the shared track list"],
     "backup_extra": ["the same thing, as a noun phrase, for the backup paragraph"]
   }
   ```

   Use `[]` for both lists if the app stores nothing extra. The template describes media widgets that read
   YouTube Music and show queue thumbnails. If the app does something it does not cover (a new permission, a
   new network call), extend the template, or use a custom policy.
2. `python tools/build.py && python tools/check.py`
3. Open a pull request. After merge, the new page is at `https://privacy.missmercury.studio/<slug>/`, and the
   root page lists it.
4. Put that URL in the app's Play listing, and note it in `docs/play-store/<flavor>/listing.md` in the app repo.

## Custom policies

An app whose policy is not the media-widget text (hgCOMMLINK) uses `"custom": true` with only `name` and
`tagline` in its JSON, and its full page in `src/custom/<slug>.html`. Start from `src/custom/hgcommlink.html`:
keep `[[head_links]]` in the `<head>` (stylesheet and icons) and the `[[studio]]`, `[[effective]]` and
`[[contact]]` placeholders. Check the text against the app's manifest before publishing. For example, backup
behaviour is set by `allowBackup` and `data_extraction_rules.xml`.

## Changing the favicon

Replace `src/favicon-source.jpg` with a square image, run `python tools/make_favicon.py`, and commit the images.
The script crops to the central 78% so the mark stays readable at 16 px. Browsers cache favicons for a long time;
a hard refresh or a new tab shows the change.

## Hosting and DNS (set up 2026-12-04)

- GitHub Pages, branch `main`, folder `/`, custom domain `privacy.missmercury.studio`.
- The domain is **verified at the organization level** (org settings, Pages, Verified domains). Without that
  GitHub refuses the custom domain. A repository transfer clears the custom domain setting, so re-set it
  (Settings, Pages) after any transfer.
- Cloudflare DNS for `missmercury.studio`: `privacy` is a CNAME to `miss-mercury-studio.github.io`, proxied.
  Because Cloudflare proxies it, Cloudflare serves the TLS certificate; GitHub's "Enforce HTTPS" cannot be
  turned on, and does not need to be. **Always Use HTTPS** is on in Cloudflare (SSL/TLS, Edge Certificates).
- After a deploy, GitHub's edge cache can serve an old 404 for a few minutes. Re-running the Pages build
  (Actions, or `gh api -X POST repos/miss-mercury-studio/privacy/pages/builds`) clears it.

## Workflow

`main` takes changes only through pull requests, and the `check` workflow must pass. CODEOWNERS lists the
reviewer. Releases of the apps are separate: see the
[cover-screen-music](https://github.com/miss-mercury-studio/cover-screen-music) repo.

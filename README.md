# privacy

Privacy policy pages for the Miss Mercury Studio apps, served by GitHub Pages at
<https://privacy.missmercury.studio/>.

| URL | Page |
|---|---|
| `/` | Combined policy for all apps. **This is the URL entered in the Play Console.** Do not move or repurpose it. |
| `/cover-player/` | Cover Player only |
| `/cover-queue/` | Cover Queue only |

The HTML files are generated and committed. Edit the sources, never the HTML.

## Layout

| Path | What it is |
|---|---|
| `src/policy.html.tmpl` | The policy text, shared by every page. `[[name]]` marks a placeholder. |
| `src/site.json` | Studio name, contact address, effective date, and the shared blurb on the combined page. |
| `src/apps/<slug>.json` | One file per app. The file name is the page's URL (`cover-player.json` becomes `/cover-player/`). |
| `tools/build.py` | Generates `index.html` and `<slug>/index.html`. |
| `tools/check.py` | Offline checks: CNAME, every app page exists and is linked, tags balance, links resolve. |
| `CNAME` | The custom domain. Do not delete. |

## Changing the policy

1. Edit `src/policy.html.tmpl` (all pages) or the app's JSON (one page).
2. `python tools/build.py`
3. `python tools/check.py`
4. Open a pull request with the sources and the regenerated pages. CI fails if the pages are stale.

If what an app collects, stores or sends changes, change the policy **before** the release, and update
the effective date in `src/site.json`. A material change should also be mentioned in the app's release notes.

The template uses plural/singular placeholders (`[[the_apps]]`, `[[do]]`, `[[They]]` ...) so that one sentence
reads correctly on the combined page ("the apps do") and on an app page ("the app does"). Write new
sentences with them, not with a hard-coded "app" or "apps".

## Adding an app

1. Create `src/apps/<slug>.json`:

   ```json
   {
     "name": "Cover Something",
     "description": "what the widget does, finishing a sentence that starts \"a widget ... that\"",
     "storage_extra": ["anything this app keeps on the phone beyond the shared track list"],
     "backup_extra": ["the same thing, as a noun phrase, for the backup paragraph"]
   }
   ```

   Use `[]` for both lists if the app stores nothing extra. If the app does something the template does not
   cover (a new permission, a new network call), extend the template first.
2. `python tools/build.py && python tools/check.py`
3. Open a pull request. After merge, the new page is at `https://privacy.missmercury.studio/<slug>/`.
4. Put that URL in the app's Play listing. In the app repo, note it in `docs/play-store/<flavor>/listing.md`.

The combined page and the link bar on every page pick the new app up automatically.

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

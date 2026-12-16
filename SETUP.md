# Profile README: how it works

## Layout

| Path | What | Edited by |
| --- | --- | --- |
| `README.md` | the profile page | hand |
| `assets/*.svg`, `assets/cards/*.svg` | hero, ticker, whoami, focus, architecture, project cards, timeline, footer; each in `-light` and `-dark` | `tools/build_svgs.py` |
| `assets/generated/` | telemetry and pulse images + `activity.json` | the GitHub Action (do not edit) |
| `.github/scripts/render_activity.py` | fetches contributions (GraphQL) and renders `assets/generated/` | hand |
| `.github/workflows/activity.yml` | runs the renderer daily at 03:17 UTC, on demand, and when the script changes | hand |

GitHub shows README images through a proxy that strips scripts and external fonts, so every SVG
animates with inline CSS or SMIL only, and every image has a full `alt` text.

## Change the static images

1. Edit the text or layout in `tools/build_svgs.py` (both colour schemes come from one template).
2. `python tools/build_svgs.py`
3. Bump the `?v=` value on the image URLs in `README.md` so GitHub's image cache fetches the new version.

## Count private work in the telemetry

The workflow's default token only sees public activity. To include private contributions (as counts only):

1. GitHub → Settings → Developer settings → Personal access tokens → **Tokens (classic)** → Generate.
   Scopes: `repo` and `read:user`. Pick an expiry you'll remember.
2. This repository → Settings → Secrets and variables → Actions → **New repository secret**,
   name `PROFILE_TOKEN`, paste the token.
3. Actions → *Profile telemetry* → **Run workflow**.

Also make sure Settings → Public profile → **Include private contributions on my profile** is on.

## Run the renderer locally

```sh
python -m unittest discover -s .github/scripts -p "test_*.py"
python .github/scripts/render_activity.py --fixture .github/scripts/fixtures/sample_activity.json --out /tmp/preview
GITHUB_TOKEN=$(gh auth token) python .github/scripts/render_activity.py   # live data
```

The fixture is synthetic. It includes a private repository named `FIXTURE-SECRET-REPO`, and a
test checks that this name never shows up in any output.

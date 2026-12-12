# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A generator that turns a Strava data export into a single self-contained, story-style "Year in Sport" HTML page (Instagram-stories-like cards). Pure Python + one HTML template; no tests, linter, or build tooling.

## Commands

```sh
pip install -r requirements.txt          # fitdecode, Pillow
python -m year_in_sport 2026             # reads 2026/, writes 2026/report/index.html
python -m year_in_sport 2026 --export export_135638375 --root .
```

Open `2026/report/index.html` in a browser to check the result; `#N` in the URL jumps to card N. The first build decodes every GPS track (~2 min); later builds reuse `2026/report/.tracks-cache.json` (gitignored, keyed by file name + mtime) and take ~1 s. Delete that cache to force re-decoding after changing track processing (`_trim`, `MAX_POINTS`, readers).

## Data layout

- `export_135638375/` — full Strava account export. Only `profile.csv` (first name) is read by the generator.
- `<year>/` — one year's activities: `activities.csv`, `activities/` (`.fit.gz` / `.gpx` tracks), `media/`. A year folder is made by copying that year's rows/files out of the full export.
- `<year>/report/` — generated output: `index.html`, `photos/` (resized copies of `media/`), the tracks cache. The report is committed to git.

## Pipeline (`year_in_sport/__main__.py`)

`activities.load` → `tracks.read_all` → `photos.prepare` → `stats.compute` → `render.render`

- **activities.py** — `activities.csv` repeats column names, so columns are read **by index** via the `COL` map; if Strava changes the export format, fix the indices there. Dates are UTC in the CSV and converted to `LOCAL_TZ` (UTC+7). The first Distance column is km.
- **tracks.py** — decodes FIT (with `DataProcessorBase` and CRC disabled, because the default processor crashes on some COROS files) and GPX, trims the first/last 200 m of each route for privacy (`TRIM_M`), and downsamples to ≤300 points. A corrupt track is skipped, not fatal.
- **photos.py** — EXIF-rotates and resizes images to 1080 px long side, only when the source is newer than the existing output.
- **stats.py** — `compute()` builds the one dict that drives every card (keys: `name, year, totals, sports, months, top_month, rhythm, running, effort, shoes, map, photos`). `_map()` projects tracks onto a 1000-px SVG canvas centred on the "home" 0.1° cell; tracks farther than `HOME_RADIUS` count as "away".
- **render.py** — JSON-serializes that dict and string-replaces `/*__DATA__*/null` and `__TITLE__` in `template.html`.

## The template (`year_in_sport/template.html`)

All presentation lives here: a vanilla-JS story player on a 9:16 stage sized with container-query units (`cqw`/`cqh`), auto-advancing cards (tap/swipe/arrow keys, hold or Space to pause), and card builders that read the global data object `D`. Running, Shoes, Map and Photos cards render only when their data is present.

Adding or changing a card means editing both sides: the key it reads in `stats.compute()` and its builder in `template.html`. `2026/report/index.html` is generated output — edit the template, then rebuild; don't hand-edit the report.

## Privacy

The report contains personal photos and GPS routes. Keep the 200 m endpoint trimming and the home-area map behaviour intact unless asked otherwise.

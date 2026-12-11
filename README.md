# strava-year-in-sport

A personal, story-style "Year in Sport" recap built from a Strava data export.

## Layout

- `export_135638375/`: the full Strava account export (profile, followers, 2024–2025 activities, ...).
- `2026/`: the 2026 activities only (`activities.csv`, `activities/` GPX/FIT tracks, `media/`, `media.csv`).
- `year_in_sport/`: the generator.

## Build the recap

```sh
pip install -r requirements.txt
python -m year_in_sport 2026
```

Then open `2026/report/index.html` in a browser. Tap the right or left side, use ← →, or swipe to move between cards; hold (or press Space) to pause. Add `#N` to the URL to open card N.

The first build decodes every GPS track (about 2 minutes). Later builds reuse `2026/report/.tracks-cache.json` and take about a second.

Notes:
- Times are converted from Strava's UTC to local time (UTC+7, `LOCAL_TZ` in `year_in_sport/activities.py`).
- The map trims the first and last 200 m of every route so home and start points don't show.
- The report contains personal photos and routes. Think before sharing it publicly.

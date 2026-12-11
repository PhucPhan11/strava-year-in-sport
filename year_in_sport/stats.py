"""Compute the numbers shown on each card."""
import math
from collections import Counter, defaultdict
from datetime import timedelta

from .activities import Activity

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
RACE_WORDS = ("marathon", "race", "half", "10k", "21k", "42k", "giải", "trail")


def _part_of_day(hour: int) -> str:
    if 4 <= hour < 11:
        return "morning"
    if 11 <= hour < 17:
        return "afternoon"
    if 17 <= hour < 22:
        return "evening"
    return "night"


def _fmt_pace(s_per_km: float) -> str:
    m, s = divmod(round(s_per_km), 60)
    return f"{m}:{s:02d}"


def _brief(a: Activity) -> dict:
    return {"name": a.name, "date": a.start.strftime("%b %d").replace(" 0", " "),
            "km": round(a.km, 2), "minutes": round(a.moving_s / 60),
            "pace": _fmt_pace(a.pace_s_per_km) if a.pace_s_per_km else None}


def _longest_streak(days: set) -> tuple[int, str]:
    best, best_end, run = 0, None, 0
    for d in sorted(days):
        run = run + 1 if (d - timedelta(days=1)) in days else 1
        if run > best:
            best, best_end = run, d
    if not best_end:
        return 0, ""
    start = best_end - timedelta(days=best - 1)
    fmt = lambda d: d.strftime("%b %d").replace(" 0", " ")
    return best, f"{fmt(start)} – {fmt(best_end)}"


def _map(tracks: list[list[list[float]]], size=1000):
    """Project tracks onto an SVG canvas centred on the home area.

    Home = the 0.1° cell holding the most track centroids; tracks whose centroid
    is within HOME_RADIUS degrees of it are drawn, the rest count as trips away.
    """
    HOME_RADIUS = 0.3
    tracks = [t for t in tracks if t]
    if not tracks:
        return {"paths": [], "count": 0, "away": 0}
    centroid = lambda t: (sum(p[0] for p in t) / len(t), sum(p[1] for p in t) / len(t))
    cells = Counter((round(c[0], 1), round(c[1], 1)) for c in map(centroid, tracks))
    home = cells.most_common(1)[0][0]
    near = lambda t: max(abs(a - b) for a, b in zip(centroid(t), home)) <= HOME_RADIUS
    local = [t for t in tracks if near(t)]
    away = len(tracks) - len(local)
    pts = [p for t in local for p in t]
    lats = sorted(p[0] for p in pts)
    lons = sorted(p[1] for p in pts)
    q = lambda xs, f: xs[int(f * (len(xs) - 1))]
    # 5-95% of points = where you usually go; a few far-off routes are clipped.
    lat0, lat1 = q(lats, 0.05), q(lats, 0.95)
    lon0, lon1 = q(lons, 0.05), q(lons, 0.95)
    tracks = local
    kx = math.cos(math.radians((lat0 + lat1) / 2))
    span = max((lon1 - lon0) * kx, lat1 - lat0) * 1.4 or 0.01
    cx, cy = (lon0 + lon1) / 2, (lat0 + lat1) / 2
    paths = []
    for t in tracks:
        xy = [((lon - cx) * kx / span + 0.5) * size for _, lon in t]
        yy = [(0.5 - (lat - cy) / span) * size for lat, _ in t]
        d, pen_down, n = [], False, 0
        for x, y in zip(xy, yy):
            if -50 <= x <= size + 50 and -50 <= y <= size + 50:
                d.append(f"{'L' if pen_down else 'M'}{x:.0f} {y:.0f}")
                pen_down, n = True, n + 1
            else:
                pen_down = False  # break the line where the route leaves the frame
        if n > 5:
            paths.append(" ".join(d))
    return {"paths": paths, "count": len(paths), "away": away}


def compute(acts: list[Activity], tracks: list[list[list[float]]], name: str, year: int, photos: list[str]) -> dict:
    days = {a.start.date() for a in acts}
    runs = [a for a in acts if a.type == "Run"]

    by_type = defaultdict(lambda: {"count": 0, "hours": 0.0, "km": 0.0})
    for a in acts:
        t = by_type[a.type]
        t["count"] += 1
        t["hours"] += a.moving_s / 3600
        t["km"] += a.km
    sports = sorted(({"type": k, "count": v["count"], "hours": round(v["hours"], 1), "km": round(v["km"], 1)}
                     for k, v in by_type.items()), key=lambda s: -s["hours"])

    months = [{"month": m, "km": 0.0, "hours": 0.0, "count": 0} for m in MONTHS]
    for a in acts:
        m = months[a.start.month - 1]
        m["km"] += a.km
        m["hours"] += a.moving_s / 3600
        m["count"] += 1
    for m in months:
        m["km"], m["hours"] = round(m["km"], 1), round(m["hours"], 1)
    top_month = max(months, key=lambda m: m["hours"])

    weekday = Counter(WEEKDAYS[a.start.weekday()] for a in acts)
    part = Counter(_part_of_day(a.start.hour) for a in acts)
    streak, streak_range = _longest_streak(days)

    long_runs = [a for a in runs if a.km >= 5 and a.pace_s_per_km]
    races = [a for a in runs if any(w in a.name.lower() for w in RACE_WORDS)]
    run_hr = [a for a in runs if a.avg_hr > 0]
    hr_avg = sum(a.avg_hr * a.moving_s for a in run_hr) / sum(a.moving_s for a in run_hr) if run_hr else 0

    gear = defaultdict(lambda: {"km": 0.0, "count": 0})
    for a in acts:
        if a.gear:
            gear[a.gear]["km"] += a.km
            gear[a.gear]["count"] += 1
    shoes = sorted(({"name": k, "km": round(v["km"], 1), "count": v["count"]} for k, v in gear.items()),
                   key=lambda s: -s["km"])

    hardest = max(acts, key=lambda a: (a.effort, a.training_load))

    return {
        "name": name,
        "year": year,
        "totals": {
            "activities": len(acts),
            "active_days": len(days),
            "km": round(sum(a.km for a in acts), 1),
            "hours": round(sum(a.moving_s for a in acts) / 3600, 1),
            "elevation": round(sum(a.elev_m for a in acts)),
            "calories": round(sum(a.calories for a in acts)),
        },
        "sports": sports,
        "months": months,
        "top_month": {"month": top_month["month"], "hours": top_month["hours"],
                      "km": top_month["km"], "count": top_month["count"],
                      "full": ["January", "February", "March", "April", "May", "June", "July",
                               "August", "September", "October", "November", "December"][MONTHS.index(top_month["month"])]},
        "rhythm": {
            "weekday": weekday.most_common(1)[0][0],
            "weekday_counts": [weekday.get(d, 0) for d in WEEKDAYS],
            "part_of_day": part.most_common(1)[0][0],
            "part_counts": {k: part.get(k, 0) for k in ("morning", "afternoon", "evening", "night")},
            "streak": streak,
            "streak_range": streak_range,
        },
        "running": {
            "count": len(runs),
            "km": round(sum(a.km for a in runs), 1),
            "longest": _brief(max(runs, key=lambda a: a.km)) if runs else None,
            "fastest": _brief(min(long_runs, key=lambda a: a.pace_s_per_km)) if long_runs else None,
            "avg_pace": _fmt_pace(sum(a.moving_s for a in runs) / sum(a.km for a in runs)) if runs else None,
            "races": [_brief(a) for a in races],
        },
        "effort": {
            "relative_effort": round(sum(a.effort for a in acts)),
            "training_load": round(sum(a.training_load for a in acts)),
            "avg_run_hr": round(hr_avg),
            "max_hr": round(max((a.max_hr for a in acts), default=0)),
            "hardest": {**_brief(hardest), "effort": round(hardest.effort), "type": hardest.type},
        },
        "shoes": shoes,
        "map": _map(tracks),
        "photos": photos,
    }

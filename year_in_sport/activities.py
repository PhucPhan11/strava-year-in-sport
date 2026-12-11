"""Read <year>/activities.csv from a Strava export.

The CSV repeats some column names (Distance, Elapsed Time, ...), so columns are
read by index. The first Distance column is in km; dates are UTC.
"""
import csv
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path

LOCAL_TZ = timezone(timedelta(hours=7))  # Cần Thơ, Vietnam

COL = {
    "id": 0, "date": 1, "name": 2, "type": 3, "elapsed": 5, "km": 6,
    "max_hr": 7, "gear": 11, "file": 12, "moving": 16, "elev_gain": 20,
    "avg_hr": 31, "calories": 34, "effort": 37, "training_load": 88,
    "media": 102,
}


def _num(value: str) -> float:
    try:
        return float(value)
    except ValueError:
        return 0.0


@dataclass
class Activity:
    id: str
    start: datetime  # local time
    name: str
    type: str
    km: float
    moving_s: float
    elev_m: float
    avg_hr: float
    max_hr: float
    calories: float
    effort: float
    training_load: float
    gear: str
    track: Path | None
    media: list[str] = field(default_factory=list)

    @property
    def pace_s_per_km(self) -> float | None:
        return self.moving_s / self.km if self.km > 0 else None


def load(year_dir: Path) -> list[Activity]:
    with open(year_dir / "activities.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))[1:]
    out = []
    for r in rows:
        g = lambda k: r[COL[k]]
        utc = datetime.strptime(g("date"), "%b %d, %Y, %I:%M:%S %p").replace(tzinfo=timezone.utc)
        moving = _num(g("moving")) or _num(g("elapsed"))
        out.append(Activity(
            id=g("id"),
            start=utc.astimezone(LOCAL_TZ),
            name=g("name"),
            type=g("type"),
            km=_num(g("km")),
            moving_s=moving,
            elev_m=_num(g("elev_gain")),
            avg_hr=_num(g("avg_hr")),
            max_hr=_num(g("max_hr")),
            calories=_num(g("calories")),
            effort=_num(g("effort")),
            training_load=_num(g("training_load")),
            gear=g("gear").strip(),
            track=(year_dir / g("file")) if g("file") else None,
            media=[m for m in g("media").split("|") if m],
        ))
    out.sort(key=lambda a: a.start)
    return out


def first_name(export_dir: Path) -> str:
    try:
        with open(export_dir / "profile.csv", newline="", encoding="utf-8") as f:
            return next(csv.DictReader(f)).get("First Name", "").strip() or "Athlete"
    except (OSError, StopIteration):
        return "Athlete"

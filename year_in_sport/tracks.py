"""Decode GPS tracks (.fit.gz / .gpx) into downsampled [lat, lon] lists."""
import gzip
import json
import math
import warnings
import xml.etree.ElementTree as ET
from pathlib import Path

import fitdecode

SEMI = 180 / 2**31
TRIM_M = 200      # hide the first/last 200 m (home / start location)
MAX_POINTS = 300


def _dist_m(a, b) -> float:
    lat = math.radians((a[0] + b[0]) / 2)
    dx = math.radians(b[1] - a[1]) * math.cos(lat)
    dy = math.radians(b[0] - a[0])
    return 6371000 * math.hypot(dx, dy)


def _read_fit(path: Path) -> list[tuple[float, float]]:
    pts = []
    opener = gzip.open if path.suffix == ".gz" else open
    # Base processor: raw values only. The default one crashes on some COROS
    # files with malformed timestamp fields, and we only need positions.
    with warnings.catch_warnings(), opener(path, "rb") as fh, fitdecode.FitReader(
            fh, processor=fitdecode.DataProcessorBase(), check_crc=fitdecode.CrcCheck.DISABLED) as fit:
        warnings.simplefilter("ignore")
        for frame in fit:
            if isinstance(frame, fitdecode.FitDataMessage) and frame.name == "record":
                if frame.has_field("position_lat") and frame.has_field("position_long"):
                    lat, lon = frame.get_value("position_lat"), frame.get_value("position_long")
                    if isinstance(lat, int) and isinstance(lon, int):
                        pts.append((lat * SEMI, lon * SEMI))
    return pts


def _read_gpx(path: Path) -> list[tuple[float, float]]:
    root = ET.parse(path).getroot()
    return [(float(p.get("lat")), float(p.get("lon")))
            for p in root.iter() if p.tag.endswith("trkpt")]


def _trim(pts):
    if len(pts) < 3:
        return []
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + _dist_m(a, b))
    total = cum[-1]
    if total <= 2 * TRIM_M:
        return []
    return [p for p, d in zip(pts, cum) if TRIM_M <= d <= total - TRIM_M]


def read_all(paths: list[Path], cache_file: Path) -> list[list[list[float]]]:
    """Decode tracks, reusing cache_file entries whose source file is unchanged."""
    try:
        cache = json.loads(cache_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    out, fresh = [], {}
    for p in paths:
        key, mtime = p.name, p.stat().st_mtime
        hit = cache.get(key)
        pts = hit["pts"] if hit and hit["mtime"] == mtime else read_track(p)
        fresh[key] = {"mtime": mtime, "pts": pts}
        if pts:
            out.append(pts)
    cache_file.write_text(json.dumps(fresh), encoding="utf-8")
    return out


def read_track(path: Path) -> list[list[float]]:
    try:
        pts = _read_gpx(path) if path.name.endswith(".gpx") else _read_fit(path)
    except Exception as exc:  # a corrupt file should not stop the build
        print(f"  ! skipped track {path.name}: {exc}")
        return []
    pts = _trim(pts)
    step = max(1, len(pts) // MAX_POINTS)
    return [[round(lat, 5), round(lon, 5)] for lat, lon in pts[::step]]

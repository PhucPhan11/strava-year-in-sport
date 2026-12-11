"""Usage: python -m year_in_sport 2026 [--export export_135638375]"""
import argparse
import sys
from pathlib import Path

from . import activities, photos, render, stats, tracks


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Build a Year in Sport story page.")
    p.add_argument("year", type=int, help="year folder to read, e.g. 2026")
    p.add_argument("--root", type=Path, default=Path("."), help="repo root holding the year folder")
    p.add_argument("--export", default="export_135638375", help="full export folder (for profile.csv)")
    args = p.parse_args()

    year_dir = args.root / str(args.year)
    out_dir = year_dir / "report"
    out_dir.mkdir(exist_ok=True)

    acts = activities.load(year_dir)
    print(f"Loaded {len(acts)} activities from {year_dir}")

    track_list = tracks.read_all([a.track for a in acts if a.track and a.track.exists()],
                                 out_dir / ".tracks-cache.json")
    print(f"Decoded {len(track_list)} GPS tracks")

    photo_list = photos.prepare(year_dir, [m for a in acts for m in a.media], out_dir / "photos")
    print(f"Prepared {len(photo_list)} photos")

    data = stats.compute(acts, track_list, activities.first_name(args.root / args.export),
                         args.year, photo_list)
    render.render(data, out_dir / "index.html")

    t = data["totals"]
    print(f"{t['activities']} activities · {t['active_days']} active days · {t['km']} km · "
          f"{t['hours']} h · {t['elevation']} m · top sport {data['sports'][0]['type']} · "
          f"busiest month {data['top_month']['full']}")
    print(f"Wrote {out_dir / 'index.html'}")


if __name__ == "__main__":
    main()

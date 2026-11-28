#!/usr/bin/env python3
"""Download fresh orbit data from CelesTrak and rebuild data/satellites.json.

Follows https://celestrak.org/usage-policy.php: a few requests per run, run only
every few hours, and stop at the first error (existing files stay untouched).
--from-dir DIR reads active.json, gnss.json and satcat.csv from disk (testing).
"""
import csv, datetime as dt, io, json, pathlib, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = {
    "active.json": "https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=json",
    "gnss.json": "https://celestrak.org/NORAD/elements/gp.php?GROUP=gnss&FORMAT=json",
    "satcat.csv": "https://celestrak.org/pub/satcat.csv",
}
FIELDS = ("MEAN_MOTION", "ECCENTRICITY", "INCLINATION", "RA_OF_ASC_NODE", "ARG_OF_PERICENTER",
          "MEAN_ANOMALY", "BSTAR", "MEAN_MOTION_DOT", "MEAN_MOTION_DDOT")
MINIMUM = 10000  # fewer satellites than this means the download is broken

def read(name, folder):
    if folder:
        return (pathlib.Path(folder) / name).read_text(encoding="utf-8")
    req = urllib.request.Request(SOURCES[name], headers={"User-Agent": "TrackSat data updater"})
    with urllib.request.urlopen(req, timeout=120) as resp:  # raises on HTTP errors
        if resp.status != 200:
            raise RuntimeError(f"{name}: HTTP {resp.status}")
        return resp.read().decode("utf-8")

def category(name, sid, nav, mean_motion, ecc):
    if name.startswith("STARLINK"): return 0
    if name.startswith("ONEWEB"): return 1
    if name.startswith(("KUIPER", "QIANFAN", "HULIANWANG")): return 2
    if sid in nav: return 3
    if name.startswith(("ISS (", "CSS (")): return 4
    if 0.99 < mean_motion < 1.01 and ecc < 0.02: return 5
    return 6

def build(active, gnss, satcat, now):
    cat = {int(r["NORAD_CAT_ID"]): r for r in csv.DictReader(io.StringIO(satcat))}
    nav = {int(o["NORAD_CAT_ID"]) for o in json.loads(gnss)}
    rows = {}
    for o in json.loads(active):
        sid, name = int(o["NORAD_CAT_ID"]), str(o["OBJECT_NAME"]).strip()
        epoch = str(o["EPOCH"])[:23]
        if (now - dt.datetime.fromisoformat(epoch)).days > 30:
            continue
        values = [float(o[k]) for k in FIELDS]
        info = cat.get(sid, {})
        rows[sid] = [name, sid, epoch, *values, category(name, sid, nav, values[0], values[1]),
                     info.get("OWNER", ""), info.get("LAUNCH_DATE", ""), info.get("OBJECT_ID") or o.get("OBJECT_ID", "")]
    return [rows[k] for k in sorted(rows)]

def main():
    folder = sys.argv[sys.argv.index("--from-dir") + 1] if "--from-dir" in sys.argv else None
    now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None, microsecond=0)
    rows = build(*(read(n, folder) for n in SOURCES), now)
    if len(rows) < MINIMUM:
        raise SystemExit(f"Only {len(rows)} satellites; keeping the old data.")
    body = ",\n".join(json.dumps(r, separators=(",", ":")) for r in rows)
    (ROOT / "data/satellites.json").write_text(f"[\n{body}\n]\n", encoding="utf-8")
    (ROOT / "data/meta.json").write_text(json.dumps({"updated": now.isoformat() + "Z"}) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} satellites.")

if __name__ == "__main__":
    main()

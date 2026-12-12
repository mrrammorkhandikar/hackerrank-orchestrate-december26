import os
import sqlite3
from collections import Counter

root = r"E:\Hakathons\hackerrank-orchestrate-december26\dataset"
media_root = os.path.join(root, "media")

paths = []
ext_counts = Counter()
brand_counts = Counter()
for dirpath, dirnames, filenames in os.walk(media_root):
    for f in filenames:
        full = os.path.join(dirpath, f)
        rel = os.path.relpath(full, media_root).replace("\\", "/")
        paths.append(rel)
        ext = os.path.splitext(f)[1].lower() or "(no ext)"
        ext_counts[ext] += 1
        brand_counts[rel.split("/")[0]] += 1

paths_set = set(paths)

conn = sqlite3.connect(f"file:{os.path.join(root, 'ads.sqlite')}?mode=ro", uri=True)
cur = conn.cursor()

def normalize(p):
    p = p.strip().replace("\\", "/").lstrip("./")
    if p.startswith("media/"):
        p = p[6:]
    return p

ref_norm = set()
raw_values = 0
for row in cur.execute("SELECT DISTINCT media_path FROM ads WHERE media_path IS NOT NULL AND media_path != ''"):
    raw_values += 1
    cell = row[0]
    for part in cell.replace("\r\n", "\n").split("\n"):
        part = part.strip()
        if part:
            ref_norm.add(normalize(part))

missing = sorted(ref_norm - paths_set)
orphan = sorted(paths_set - ref_norm)

print("EXT_COUNTS", dict(sorted(ext_counts.items())))
print("BRAND_COUNTS", dict(sorted(brand_counts.items())))
print("TOTAL_MEDIA", len(paths))
print("RAW_MEDIA_CELLS", raw_values)
print("REFERENCED_PATHS", len(ref_norm))
print("MISSING_COUNT", len(missing))
print("ORPHAN_COUNT", len(orphan))
print("MISSING", missing)
print("ORPHAN", orphan)

# ads stats by extension and source
for row in cur.execute(
    """
    SELECT ad_source, COUNT(*),
           SUM(CASE WHEN media_path LIKE '%.mp4%' OR media_path LIKE '%.MP4%' THEN 1 ELSE 0 END)
    FROM ads GROUP BY ad_source
    """
):
    print("ADS_BY_SOURCE", row)

cur.execute("SELECT COUNT(*) FROM ads")
print("ADS_TOTAL", cur.fetchone()[0])

for cid in sorted({r[0] for r in cur.execute("SELECT DISTINCT campaign_id FROM ads WHERE ad_source='campaign'")}):
    rows = cur.execute(
        "SELECT ad_id, media_path FROM ads WHERE campaign_id=? AND ad_source='campaign'",
        (cid,),
    ).fetchall()
    exts = set()
    for _, mp in rows:
        for part in mp.replace("\r\n", "\n").split("\n"):
            part = part.strip()
            if part:
                exts.add(os.path.splitext(part)[1].lower())
    print("CAMPAIGN_MEDIA", cid, len(rows), sorted(exts))

conn.close()

# delivery join for video
dconn = sqlite3.connect(f"file:{os.path.join(root, 'delivery_report.sqlite')}?mode=ro", uri=True)
dcur = dconn.cursor()
dcur.execute("SELECT name FROM sqlite_master WHERE type='table'")
print("DELIVERY_TABLES", [r[0] for r in dcur.fetchall()])
for t in ["delivery_report", "deliveries"]:
    try:
        dcur.execute(f"PRAGMA table_info({t})")
        print(f"DELIVERY_SCHEMA_{t}", dcur.fetchall())
    except Exception:
        pass

vconn = sqlite3.connect(
    f"file:{os.path.join(root, 'video_segment_metrics.sqlite')}?mode=ro", uri=True
)
vcur = vconn.cursor()
print("VIDEO_SEGMENT_COUNT", vcur.execute("SELECT COUNT(*) FROM video_segment_metrics").fetchone()[0])

# sample delivery ids with segment ranges
vcur.execute(
    """
    SELECT delivery_id, MIN(segment_start_ms), MAX(segment_end_ms), COUNT(*), SUM(cta_clicks)
    FROM video_segment_metrics GROUP BY delivery_id LIMIT 10
    """
)
for row in vcur.fetchall():
    print("VIDEO_BY_DELIVERY", row)

# try join delivery -> ad if schema allows
tables = [r[0] for r in dcur.execute("SELECT name FROM sqlite_master WHERE type='table'")]
if tables:
    t = tables[0]
    cols = [c[1] for c in dcur.execute(f"PRAGMA table_info({t})").fetchall()]
    print("DELIVERY_MAIN_TABLE", t, cols)
    if "ad_id" in cols or "delivery_id" in cols:
        dcur.execute(f"SELECT * FROM {t} LIMIT 3")
        for row in dcur.fetchall():
            print("DELIVERY_SAMPLE", row)

dconn.close()
vconn.close()

for p in sorted(paths):
    print("PATH", p)
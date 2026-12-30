#!/usr/bin/env python3
"""Print the files of _cache/thumbnail-picks/ as the JSON list a publish needs. With --since SECONDS,
only index.html, data.json and the pictures changed in the last SECONDS."""
import json, pathlib, sys, time
out = pathlib.Path(__file__).resolve().parent.parent.parent / "_cache" / "thumbnail-picks"
since = float(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "--since" else None
files = [out / "index.html", out / "data.json"] + sorted(p for p in (out / "img").iterdir() if since is None or time.time() - p.stat().st_mtime < since)
print(json.dumps([{"as": str(p.relative_to(out)), "path": str(p)} for p in files]))

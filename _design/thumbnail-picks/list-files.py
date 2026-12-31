#!/usr/bin/env python3
"""Print the files of _cache/thumbnail-picks/ as the JSON list a publish needs.

  list-files.py          every file
  list-files.py --new    index.html, data.json and the pictures made since the last --mark
  list-files.py --mark   remember now as the time of the last publish
  add --round N          for _cache/thumbnail-picks-N/ instead
"""
import json, pathlib, sys
name = "thumbnail-picks"
if "--round" in sys.argv:
    name += "-" + sys.argv[sys.argv.index("--round") + 1]
out = pathlib.Path(__file__).resolve().parent.parent.parent / "_cache" / name
mark = out / ".published"
if "--mark" in sys.argv:
    mark.touch(); sys.exit()
since = mark.stat().st_mtime if "--new" in sys.argv and mark.exists() else 0
files = [out / "index.html", out / "data.json"] + sorted(p for p in (out / "img").iterdir() if p.stat().st_mtime > since)
print(json.dumps([{"as": str(p.relative_to(out)), "path": str(p)} for p in files]))

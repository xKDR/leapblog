#!/usr/bin/env python3
"""Build the page where the owner picks a design option for each question.

  .venv/bin/python _design/site-options/build.py

Reads _cache/site-options/part-a/sections.json and part-b/sections.json
(whichever exist; each names screenshots in its own folder) and writes
_cache/site-options/out/: index.html and the pictures, flat, each named with
its question id in front. That folder is what gets published as an artifact.
The page saves each pick and note in the artifact's own database (collection
`picks`, one document per question id), where Claude reads them back.
"""
import json
import pathlib
import shutil

HERE = pathlib.Path(__file__).resolve().parent
WORK = HERE.parent.parent / "_cache" / "site-options"
OUT = WORK / "out"
ORDER = ["left-column", "share-icons", "text-size", "figure-credit", "phone-header"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    questions, problems, used = [], [], {"index.html"}
    for part in ("part-a", "part-b"):
        spec = WORK / part / "sections.json"
        if not spec.exists():
            problems.append(f"{part}: no sections.json yet")
            continue
        for q in json.loads(spec.read_text()):
            for o in q["options"]:
                images = []
                for name in o["images"]:
                    src = WORK / part / name
                    if not src.exists():
                        problems.append(f"{q['id']} {o['key']}: missing picture {name}")
                        continue
                    flat = pathlib.Path(name).name
                    if not flat.startswith(q["id"] + "-"):
                        flat = f"{q['id']}-{flat}"
                    shutil.copy2(src, OUT / flat)
                    used.add(flat)
                    images.append(flat)
                o["images"] = images
            questions.append(q)
    questions.sort(key=lambda q: ORDER.index(q["id"]) if q["id"] in ORDER else len(ORDER))
    for old in OUT.glob("*.png"):
        if old.name not in used:
            old.unlink()
    data = json.dumps(questions, ensure_ascii=False).replace("<", "\\u003c")
    (OUT / "index.html").write_text((HERE / "page.html").read_text().replace("__DATA__", data))
    print(f"{len(questions)} questions, {len(used) - 1} pictures, written to {OUT}")
    for p in problems:
        print("  problem:", p)


if __name__ == "__main__":
    main()

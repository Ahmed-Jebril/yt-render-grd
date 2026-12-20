#!/usr/bin/env python3
"""Turn finished renders into upload jobs for the uploader repo (yt-render-worker).

Usage: python3 tools/to_publish.py [--out out] [--dest handover]
For every jobs/*/manifest.json whose render in out/ reports "ready": true and whose
publish time is still in the future, writes
  <dest>/publish/queue/<YYYY-MM-DD>_GRD_<short|long>-<slug>/{meta.json, video.mp4}
in the uploader's format (see yt-render-worker publish/queue/README.md).
Past slots are skipped, so re-rendering old jobs never re-uploads them."""
import argparse, datetime as dt, glob, json, os, shutil, sys
from zoneinfo import ZoneInfo


def publish_at(slot):
    local = dt.datetime.fromisoformat(f"{slot['date']}T{slot['time']}").replace(
        tzinfo=ZoneInfo(slot.get("timezone", "Australia/Sydney")))
    return local.astimezone(dt.timezone.utc)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out")
    ap.add_argument("--dest", default="handover")
    a = ap.parse_args(argv)
    now = dt.datetime.now(dt.timezone.utc)
    made = []
    for mf in sorted(glob.glob("jobs/*/manifest.json")):
        m = json.load(open(mf, encoding="utf-8"))
        name = m["output_file"][:-4]
        rep_path = os.path.join(a.out, f"{name}.report.json")
        video = os.path.join(a.out, m["output_file"])
        if not (os.path.exists(rep_path) and os.path.exists(video)):
            continue
        if not json.load(open(rep_path)).get("ready"):
            print(f"skip {name}: render not ready"); continue
        when = publish_at(m["slot"])
        if when <= now:
            print(f"skip {name}: slot {when.isoformat()} has passed"); continue
        kind = "long" if m.get("video_type") == "long" else "short"
        slug = os.path.basename(os.path.dirname(mf)).split("_", 1)[-1].replace("short-", "").replace("long-", "")
        job = os.path.join(a.dest, "publish", "queue", f"{m['slot']['date']}_GRD_{kind}-{slug}")
        os.makedirs(job, exist_ok=True)
        shutil.copy(video, os.path.join(job, "video.mp4"))
        meta = {"channel": "GRD", "kind": kind, "title": m["title"], "description": m["description"],
                "tags": m.get("tags", []), "publishAt": when.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "ownerComment": m.get("pinned_comment", ""), "file": "video.mp4"}
        thumb = m.get("thumbnail")
        if thumb and os.path.exists(os.path.join(os.path.dirname(mf), thumb)):
            shutil.copy(os.path.join(os.path.dirname(mf), thumb), os.path.join(job, "thumbnail.png"))
            meta["thumbnail"] = "thumbnail.png"
        if not meta["ownerComment"]:
            del meta["ownerComment"]
        json.dump(meta, open(os.path.join(job, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        made.append(job); print("handover", job, meta["publishAt"])
    print(f"{len(made)} job(s) ready for the uploader")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Collect transcripts + dense frames for the sampled YouTube Shorts, for study/analysis only.
Run on your own computer (home connection), not a cloud server:
    brew install yt-dlp ffmpeg            # macOS (or: pipx install yt-dlp; apt/winget install ffmpeg)
    python3 collect_shorts.py             # reads ids.tsv next to this file
Output: shorts_data/<channel>/<id>/{transcript.vtt, info.json, frames/f_0001.jpg ...} and shorts_data.zip
It keeps only low-res frames (every 1.5 s, plus scene changes) and deletes each video after extracting them.
"""
import csv, json, os, shutil, subprocess, sys, time, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "shorts_data")
def run(cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
YTDLP = [shutil.which("yt-dlp")] if shutil.which("yt-dlp") else [sys.executable, "-m", "yt_dlp"]
if not shutil.which("ffmpeg"): sys.exit("ffmpeg not found: install it first (brew install ffmpeg / sudo apt install ffmpeg / winget install ffmpeg)")
rows = [r for r in csv.reader(open(os.path.join(HERE, "ids.tsv")), delimiter="\t") if len(r) >= 2]
rows.sort(key=lambda r: r[0] != "arjay_the_dev")  # favourite channel first
done = 0
for ch, vid in rows:
    d = os.path.join(OUT, ch, vid); fd = os.path.join(d, "frames")
    if os.path.isdir(fd) and os.listdir(fd): done += 1; continue
    os.makedirs(fd, exist_ok=True)
    url = f"https://www.youtube.com/shorts/{vid}"
    r = run(YTDLP + ["-f", "bv*[height<=480]+ba/b[height<=480]/b", "--merge-output-format", "mp4",
             "--write-auto-subs", "--write-subs", "--sub-langs", "en.*,en", "--sub-format", "vtt",
             "--write-info-json", "--write-comments", "--extractor-args", "youtube:max_comments=40,all,0,0;comment_sort=top", "-o", os.path.join(d, "video.%(ext)s"), url])
    mp4 = os.path.join(d, "video.mp4")
    if not os.path.exists(mp4):
        print(f"[skip] {ch} {vid}: {r.stdout.strip().splitlines()[-1] if r.stdout.strip() else 'download failed'}"); continue
    # every 1.5 s, 480 px tall
    run(["ffmpeg", "-loglevel", "error", "-i", mp4, "-vf", "fps=2/3,scale=-2:480", "-q:v", "5", os.path.join(fd, "f_%04d.jpg")])
    # scene changes (cuts, new diagrams, animations) with their timestamps
    sc = os.path.join(d, "scenes"); os.makedirs(sc, exist_ok=True)
    r2 = run(["ffmpeg", "-i", mp4, "-vf", "select='gt(scene,0.25)',showinfo,scale=-2:480", "-vsync", "vfr", "-q:v", "5", os.path.join(sc, "s_%04d.jpg")])
    times = [l.split("pts_time:")[1].split()[0] for l in r2.stdout.splitlines() if "pts_time:" in l]
    json.dump(times, open(os.path.join(sc, "times.json"), "w"))
    os.remove(mp4)
    for f in os.listdir(d):
        if f.endswith(".info.json"):
            info = json.load(open(os.path.join(d, f)))
            keep = {k: info.get(k) for k in ["id", "title", "description", "duration", "view_count", "like_count", "upload_date", "channel", "chapters", "tags"]}
            cm = info.get("comments") or []
            keep["top_comments"] = [{"text": c.get("text"), "likes": c.get("like_count"), "pinned": c.get("is_pinned")} for c in sorted(cm, key=lambda c: (not c.get("is_pinned"), -(c.get("like_count") or 0)))[:20]]
            json.dump(keep, open(os.path.join(d, "info.json"), "w"), indent=1); os.remove(os.path.join(d, f))
    done += 1; print(f"[ok] {done}/{len(rows)} {ch} {vid}"); time.sleep(2)
zp = os.path.join(HERE, "shorts_data.zip")
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        for f in files: z.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), HERE))
print(f"\nDone: {done}/{len(rows)} shorts. Upload this file back: {zp} ({os.path.getsize(zp)//1_000_000} MB)")

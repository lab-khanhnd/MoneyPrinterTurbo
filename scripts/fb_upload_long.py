#!/usr/bin/env python3
"""Đăng video dài 16:9 (series video-dai) lên Facebook Page dạng VIDEO THƯỜNG (không phải Reel).

Tiêu đề + mô tả lấy từ video-dai-tieu-de.md, ảnh bìa = NN-slug.thumb.jpg, phụ đề = NN-slug.vi.srt (nếu có).
Ghi log vào ~/Downloads/video-fb/<series>/fb_uploaded.json (chung file với fb_upload_reels.py).

  .venv/bin/python scripts/fb_upload_long.py video-dai --only 2 --at "2026-12-04 18:00" --dry-run
  .venv/bin/python scripts/fb_upload_long.py video-dai --only 2 --now
"""
import argparse
import datetime as dt
import json
import os
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fb_upload_reels import API, VIDEO_ROOT, load_cfg, load_log, log_path, parse_titles, set_cover  # noqa: E402

CHUNK = 8 * 1024 * 1024


def upload_video(page_id, token, path, title, desc, publish_ts=None):
    size = os.path.getsize(path)
    r = requests.post(f"{API}/{page_id}/videos", data={
        "upload_phase": "start", "file_size": size, "access_token": token}, timeout=60).json()
    if "upload_session_id" not in r:
        raise RuntimeError(f"start lỗi: {r}")
    sid, vid = r["upload_session_id"], r["video_id"]
    start, end = int(r["start_offset"]), int(r["end_offset"])
    with open(path, "rb") as f:
        while start < end:
            f.seek(start)
            chunk = f.read(end - start)
            r = requests.post(f"{API}/{page_id}/videos", data={
                "upload_phase": "transfer", "upload_session_id": sid, "start_offset": start,
                "access_token": token}, files={"video_file_chunk": ("chunk", chunk)}, timeout=600).json()
            if "start_offset" not in r:
                raise RuntimeError(f"transfer lỗi: {r}")
            start, end = int(r["start_offset"]), int(r["end_offset"])
            print(f"   đã tải {start * 100 // size}%")
    data = {"upload_phase": "finish", "upload_session_id": sid, "title": title,
            "description": desc, "access_token": token}
    if publish_ts:
        data.update(published="false", scheduled_publish_time=str(publish_ts))
    r = requests.post(f"{API}/{page_id}/videos", data=data, timeout=120).json()
    if not r.get("success"):
        raise RuntimeError(f"finish lỗi: {r}")
    return vid


def add_captions(token, vid, srt):
    if not os.path.exists(srt):
        return "không có .vi.srt"
    r = requests.post(f"{API}/{vid}/captions", data={"access_token": token, "default_locale": "vi_VN"},
                      files={"captions_file": ("video.vi_VN.srt", open(srt, "rb"), "text/plain")}, timeout=60).json()
    return "OK" if r.get("success") else f"LỖI {r}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("series")
    ap.add_argument("--only", required=True, type=int)
    ap.add_argument("--at", help='Hẹn giờ "YYYY-MM-DD HH:MM" (giờ máy)')
    ap.add_argument("--now", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if not (a.at or a.now):
        ap.error("cần --at hoặc --now")

    page_id, token = load_cfg()
    it = parse_titles(a.series)[a.only]
    path = os.path.join(VIDEO_ROOT, a.series, it["file"])
    done = load_log(a.series)
    if it["file"] in done:
        sys.exit(f"Đã đăng rồi: {done[it['file']]}")
    when = None if a.now else dt.datetime.strptime(a.at, "%Y-%m-%d %H:%M")
    base = os.path.splitext(path)[0]
    print(f"#{a.only} {it['file']} -> {when or 'ĐĂNG NGAY'}\n   tiêu đề: {it['title']}")
    print(f"   thumb: {os.path.exists(base + '.thumb.jpg')}  srt: {os.path.exists(base + '.vi.srt')}")
    if a.dry_run:
        print("   " + it["desc"][:300].replace("\n", "\n   ") + "...")
        return
    vid = upload_video(page_id, token, path, it["title"], it["desc"], int(when.timestamp()) if when else None)
    print(f"   OK video_id={vid}")
    print(f"   ảnh bìa: {set_cover(token, vid, path)}")
    print(f"   phụ đề: {add_captions(token, vid, base + '.vi.srt')}")
    done[it["file"]] = {"video_id": vid, "state": "SCHEDULED" if when else "PUBLISHED", "episode": a.only,
                        "publish_at": when.strftime("%Y-%m-%d %H:%M") if when else "",
                        "uploaded": dt.datetime.now().isoformat(timespec="seconds"), "type": "video"}
    json.dump(done, open(log_path(a.series), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()

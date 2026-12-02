#!/usr/bin/env python3
"""Đăng video của 1 series lên Facebook Page dưới dạng Reels qua Graph API.

Đọc token từ config.toml [facebook] (page_id, page_token). Lấy tiêu đề + mô tả
từ <series>-tieu-de.md ở thư mục gốc dự án, video từ ~/Downloads/video-fb/<series>/.
Ghi lại video đã đăng vào ~/Downloads/video-fb/<series>/fb_uploaded.json để không đăng trùng.

Ví dụ:
  python scripts/fb_upload_reels.py dong-vat-ky-thu --dry-run
  python scripts/fb_upload_reels.py dong-vat-ky-thu --start "2026-11-24" --slots 08:00,12:00,19:30
  python scripts/fb_upload_reels.py dong-vat-ky-thu --only 7 --now
  python scripts/fb_upload_reels.py dong-vat-ky-thu --only 1 --draft
  python scripts/fb_upload_reels.py --status            # xem trạng thái các video đã đăng
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time

import requests
import toml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO_ROOT = os.path.expanduser("~/Downloads/video-fb")
API = "https://graph.facebook.com/v21.0"


def load_cfg():
    cfg = toml.load(os.path.join(ROOT, "config.toml")).get("facebook", {})
    if not cfg.get("page_id") or not cfg.get("page_token"):
        sys.exit("Thiếu [facebook] page_id / page_token trong config.toml")
    return cfg["page_id"], cfg["page_token"]


def parse_titles(series):
    """Trả về {số_tập: {"file", "title", "desc"}} từ <series>-tieu-de.md."""
    path = os.path.join(ROOT, f"{series}-tieu-de.md")
    if not os.path.exists(path):
        sys.exit(f"Không thấy {path}")
    text = open(path, encoding="utf-8").read()
    items = {}
    for m in re.finditer(r"^\|\s*(\d+)\s*\|\s*([^|]+?\.mp4)\s*\|\s*([^|]+?)\s*\|", text, re.M):
        items[int(m.group(1))] = {"file": m.group(2).strip(), "title": m.group(3).strip(), "desc": ""}
    for m in re.finditer(r"^###\s*(\d+)\.[^\n]*\n```[^\n]*\n(.*?)\n```", text, re.M | re.S):
        n = int(m.group(1))
        if n in items:
            items[n]["desc"] = m.group(2).strip()
    return items


def build_description(item):
    desc = item["desc"]
    # Bỏ hashtag #Shorts (dành cho YouTube), thêm #Reels
    desc = re.sub(r"\s*#Shorts\b", "", desc).rstrip()
    if "#Reels" not in desc:
        desc += " #Reels"
    return f"{item['title']}\n\n{desc}"


def upload_reel(page_id, token, video_path, description, state, publish_ts=None):
    r = requests.post(f"{API}/{page_id}/video_reels",
                      data={"upload_phase": "start", "access_token": token}, timeout=60)
    r.raise_for_status()
    start = r.json()
    video_id = start["video_id"]
    upload_url = start.get("upload_url") or f"https://rupload.facebook.com/video-upload/v21.0/{video_id}"

    size = os.path.getsize(video_path)
    with open(video_path, "rb") as f:
        r = requests.post(upload_url, data=f, timeout=600, headers={
            "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size)})
    r.raise_for_status()
    if not r.json().get("success"):
        raise RuntimeError(f"Upload thất bại: {r.text}")

    data = {"upload_phase": "finish", "video_id": video_id, "video_state": state,
            "description": description, "access_token": token}
    if state == "SCHEDULED":
        data["scheduled_publish_time"] = str(publish_ts)
    r = requests.post(f"{API}/{page_id}/video_reels", data=data, timeout=120)
    if r.status_code != 200:
        raise RuntimeError(f"Finish lỗi: {r.text}")
    return video_id


def make_schedule(n, start_date, slots):
    day = dt.datetime.strptime(start_date, "%Y-%m-%d")
    times = [dt.datetime.strptime(s, "%H:%M").time() for s in slots]
    out, d = [], 0
    min_ts = time.time() + 15 * 60  # Facebook yêu cầu hẹn giờ >= 10 phút sau
    while len(out) < n:
        for t in times:
            when = dt.datetime.combine(day + dt.timedelta(days=d), t)
            if when.timestamp() >= min_ts and len(out) < n:
                out.append(when)
        d += 1
    return out


def log_path(series):
    return os.path.join(VIDEO_ROOT, series, "fb_uploaded.json")


def load_log(series):
    p = log_path(series)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def show_status(token):
    for series in sorted(os.listdir(VIDEO_ROOT)):
        p = log_path(series)
        if not os.path.exists(p):
            continue
        print(f"== {series}")
        for fname, rec in sorted(json.load(open(p, encoding="utf-8")).items()):
            r = requests.get(f"{API}/{rec['video_id']}",
                             params={"fields": "status,permalink_url", "access_token": token}, timeout=30).json()
            st = r.get("status", {})
            print(f"  {fname}: {rec['state']} {rec.get('publish_at', '')} | "
                  f"video={st.get('video_status')} publish={st.get('publishing_phase', {}).get('status')} "
                  f"{r.get('error', {}).get('message', '')}")


def set_cover(token, vid, video_path):
    """Đặt ảnh bìa Reel = NN-slug.thumb.jpg cạnh video (nếu có). Trả về chuỗi trạng thái."""
    th = os.path.splitext(video_path)[0] + ".thumb.jpg"
    if not os.path.exists(th):
        return "không có .thumb.jpg"
    r = requests.post(f"{API}/{vid}/thumbnails", params={"access_token": token, "is_preferred": "true"},
                      files={"source": open(th, "rb")}, timeout=60).json()
    return "OK " + os.path.basename(th) if r.get("success") else f"LỖI {r}"


def delete_uploaded(a, token):
    """Xoá reel đã tải lên (đọc fb_uploaded.json) rồi bỏ khỏi log, để đăng lại bản mới."""
    done = load_log(a.series)
    eps = {int(x) for x in a.only.split(",")} if a.only else None
    for fname, rec in sorted(done.items()):
        if eps and rec.get("episode") not in eps:
            continue
        print(f"XOÁ {fname} video_id={rec['video_id']} ({rec['state']} {rec.get('publish_at', '')})")
        if a.dry_run:
            continue
        r = requests.delete(f"{API}/{rec['video_id']}", params={"access_token": token}, timeout=30).json()
        if r.get("success") or r.get("error", {}).get("code") == 100:  # 100 = không còn tồn tại
            done.pop(fname)
            json.dump(done, open(log_path(a.series), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            print("   đã xoá")
        else:
            print(f"   LỖI: {r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("series", nargs="?")
    ap.add_argument("--start", help="Ngày bắt đầu hẹn giờ YYYY-MM-DD (mặc định: hôm nay)")
    ap.add_argument("--slots", default="08:00,12:00,19:30", help="Giờ đăng mỗi ngày (tối đa 3/ngày theo quy tắc 7)")
    ap.add_argument("--only", help="Chỉ đăng các tập này, vd 1,2,7")
    ap.add_argument("--now", action="store_true", help="Đăng ngay thay vì hẹn giờ")
    ap.add_argument("--draft", action="store_true", help="Chỉ tải lên làm bản nháp (để thử)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--delete", action="store_true",
                    help="XOÁ HẲN các reel đã tải lên của series (theo fb_uploaded.json), kết hợp --only; để đăng lại bản sửa")
    a = ap.parse_args()

    page_id, token = load_cfg()
    if a.status:
        return show_status(token)
    if not a.series:
        ap.error("cần tên series")

    if a.delete:
        return delete_uploaded(a, token)

    items = parse_titles(a.series)
    done = load_log(a.series)
    eps = sorted(items)
    if a.only:
        eps = [int(x) for x in a.only.split(",")]
    todo = []
    for n in eps:
        it = items.get(n)
        if not it:
            print(f"#{n}: không có trong file tiêu đề, bỏ qua")
            continue
        path = os.path.join(VIDEO_ROOT, a.series, it["file"])
        if not os.path.exists(path):
            print(f"#{n}: thiếu file {path}, bỏ qua")
            continue
        if it["file"] in done and done[it["file"]]["state"] != "DRAFT":
            print(f"#{n}: đã đăng rồi ({done[it['file']]['state']}), bỏ qua")
            continue
        todo.append((n, it, path))

    state = "DRAFT" if a.draft else ("PUBLISHED" if a.now else "SCHEDULED")
    slots = [s.strip() for s in a.slots.split(",") if s.strip()]
    sched = make_schedule(len(todo), a.start or dt.date.today().isoformat(), slots) if state == "SCHEDULED" else []

    for i, (n, it, path) in enumerate(todo):
        when = sched[i] if sched else None
        desc = build_description(it)
        label = when.strftime("%Y-%m-%d %H:%M") if when else state
        print(f"#{n} {it['file']} -> {label}")
        if a.dry_run:
            print("   " + desc.replace("\n", "\n   ")[:400] + ("..." if len(desc) > 400 else ""))
            continue
        vid = upload_reel(page_id, token, path, desc, state, int(when.timestamp()) if when else None)
        done[it["file"]] = {"video_id": vid, "state": state, "episode": n,
                            "publish_at": label if when else "", "uploaded": dt.datetime.now().isoformat(timespec="seconds")}
        json.dump(done, open(log_path(a.series), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"   OK video_id={vid}")
        print(f"   ảnh bìa: {set_cover(token, vid, path)}")


if __name__ == "__main__":
    main()

"""Đọc số liệu YouTube Analytics của kênh (giữ chân người xem, giờ xem, đăng ký theo từng video).

    .venv/bin/python scripts/yt_analytics.py [--days 28] [--top 40] [--out file.json]

Cuối báo cáo in BẢNG MỤC TIÊU theo quy tắc 13 (CLAUDE.md): tỉ lệ ở lại, đăng ký/chia sẻ/bình luận trên
1.000 lượt xem, tiến độ YPP (đăng ký + giờ xem video dài 12 tháng). Chạy mỗi thứ Hai.

Dùng chung token với yt_upload.py (scope yt-analytics.readonly). Lần đầu chạy sẽ mở trình duyệt để đăng nhập lại.
Nếu báo 403 "YouTube Analytics API has not been used" → bật API trong GCP project yt-uploader rồi chạy lại.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yt_upload as Y  # noqa: E402

BASE = ["views", "estimatedMinutesWatched", "averageViewDuration", "averageViewPercentage",
        "subscribersGained", "subscribersLost", "likes", "shares", "comments"]
OPTIONAL = ["engagedViews"]  # chỉ số mới, có thể chưa có ở mọi kênh


def secs(iso):
    h, m, s = (int(x or 0) for x in re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso).groups())
    return h * 3600 + m * 60 + s


def query(ya, **kw):
    try:
        return ya.reports().query(ids="channel==MINE", **kw).execute()
    except Y.HttpError as e:
        return {"error": str(e)}


def table(r):
    if "error" in r:
        return r
    cols = [c["name"] for c in r["columnHeaders"]]
    return [dict(zip(cols, row)) for row in r.get("rows", [])]


TARGETS = [  # quy tắc 13 trong CLAUDE.md (2026-12-01)
    ("Shorts: tỉ lệ ở lại (engaged/views, trung vị)", "engaged_pct", 60, "%"),
    ("Đăng ký mới / 1.000 lượt xem", "subs_per_1k", 2, ""),
    ("Chia sẻ / 1.000 lượt xem", "shares_per_1k", 0.5, ""),
    ("Bình luận / 1.000 lượt xem", "comments_per_1k", 0.5, ""),
]


def scorecard(ya, yt, vids, out, end):
    import statistics as S
    shorts = [v for v in vids if 0 < v.get("dur", 0) <= 180 and v["views"] >= 300]
    ch = (out["channel"] or [{}])[0] if isinstance(out["channel"], list) else {}
    views = ch.get("views") or 1
    sc = dict(
        engaged_pct=round(S.median(100 * v.get("engagedViews", 0) / v["views"] for v in shorts), 1) if shorts else None,
        subs_per_1k=round(1000 * (ch.get("subscribersGained", 0) - ch.get("subscribersLost", 0)) / views, 2),
        shares_per_1k=round(1000 * ch.get("shares", 0) / views, 2),
        comments_per_1k=round(1000 * ch.get("comments", 0) / views, 2),
    )
    # Điều kiện YPP: 1.000 đăng ký + 4.000 giờ xem video dài công khai trong 12 tháng
    yr = dict(startDate=(end - dt.timedelta(days=364)).isoformat(), endDate=end.isoformat())
    long_rows = table(query(ya, dimensions="creatorContentType", metrics="estimatedMinutesWatched", **yr))
    mins = sum(r["estimatedMinutesWatched"] for r in long_rows if isinstance(long_rows, list)
               and r["creatorContentType"] == "videoOnDemand") if isinstance(long_rows, list) else 0
    sc["long_hours_12m"] = round(mins / 60, 1)
    sc["subscribers"] = int(yt.channels().list(part="statistics", mine=True).execute()["items"][0]
                            ["statistics"]["subscriberCount"])
    sc["weakest"] = [(round(100 * v.get("engagedViews", 0) / v["views"]), v.get("title", "")[:50])
                     for v in sorted(shorts, key=lambda v: v.get("engagedViews", 0) / v["views"])[:5]]
    sc["strongest"] = [(round(100 * v.get("engagedViews", 0) / v["views"]), v.get("title", "")[:50])
                       for v in sorted(shorts, key=lambda v: -v.get("engagedViews", 0) / v["views"])[:5]]
    return sc


def print_scorecard(sc):
    print("\n=== BẢNG MỤC TIÊU (quy tắc 13) ===")
    for label, key, goal, unit in TARGETS:
        val = sc.get(key)
        ok = "✅" if val is not None and val >= goal else "❌"
        print(f"{ok} {label}: {val}{unit}  (mục tiêu ≥ {goal}{unit})")
    print(f"YPP: {sc['subscribers']}/1.000 đăng ký · {sc['long_hours_12m']}/4.000 giờ xem video dài (12 tháng)")
    print("Giữ người xem tốt nhất:", *[f"  {p}% {t}" for p, t in sc["strongest"]], sep="\n")
    print("Kém nhất (tránh kiểu chủ đề/cảnh mở này):", *[f"  {p}% {t}" for p, t in sc["weakest"]], sep="\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=28)
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    ya = Y.get_service("youtubeAnalytics", "v2")
    yt = Y.get_service()
    end = dt.date.today() - dt.timedelta(days=1)
    start = end - dt.timedelta(days=a.days - 1)
    span = dict(startDate=start.isoformat(), endDate=end.isoformat())

    metrics = BASE + OPTIONAL
    vids = query(ya, dimensions="video", metrics=",".join(metrics), sort="-views", maxResults=200, **span)
    if "error" in vids:
        metrics = BASE
        vids = query(ya, dimensions="video", metrics=",".join(metrics), sort="-views", maxResults=200, **span)
    vids = table(vids)
    if isinstance(vids, dict):
        sys.exit(vids["error"])

    info = {}
    ids = [v["video"] for v in vids]
    for i in range(0, len(ids), 50):
        for it in yt.videos().list(part="snippet,contentDetails", id=",".join(ids[i:i + 50])).execute()["items"]:
            info[it["id"]] = dict(title=it["snippet"]["title"], published=it["snippet"]["publishedAt"][:10],
                                  dur=secs(it["contentDetails"]["duration"]))
    for v in vids:
        v.update(info.get(v["video"], {}))
        v["subs_per_1k"] = round(1000 * v["subscribersGained"] / v["views"], 2) if v["views"] else 0

    out = dict(
        period=span,
        channel=table(query(ya, metrics=",".join(BASE), **span)),
        traffic=table(query(ya, dimensions="insightTrafficSourceType", metrics="views,estimatedMinutesWatched",
                            sort="-views", **span)),
        creator_content=table(query(ya, dimensions="creatorContentType",
                                    metrics="views,estimatedMinutesWatched,averageViewDuration", **span)),
        weekly=table(query(ya, dimensions="day", metrics="views,estimatedMinutesWatched,subscribersGained",
                           sort="day", **span)),
        videos=vids,
    )
    out["scorecard"] = scorecard(ya, yt, vids, out, end)
    path = a.out or os.path.join(Y.ROOT, f".claude/upload-tmp/analytics-{end.isoformat()}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(out, open(path, "w"), ensure_ascii=False, indent=1)

    print(f"Kỳ {start} → {end}  ({path})")
    print("Kênh:", out["channel"])
    print("Nguồn lưu lượng:", out["traffic"])
    print("Theo loại nội dung:", out["creator_content"])
    print(f"\n{'views':>6} {'avgDur':>6} {'%xem':>5} {'sub':>4} {'sub/1k':>6} {'eng':>6}  dur  ngày        tiêu đề")
    for v in vids[:a.top]:
        print(f"{v['views']:>6} {v['averageViewDuration']:>6} {v['averageViewPercentage']:>5.0f} "
              f"{v['subscribersGained']:>4} {v['subs_per_1k']:>6} {v.get('engagedViews', '-'):>6} "
              f"{v.get('dur', 0):>4} {v.get('published', '')}  {v.get('title', v['video'])[:55]}")
    print_scorecard(out["scorecard"])


if __name__ == "__main__":
    main()

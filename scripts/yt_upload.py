#!/usr/bin/env python3
"""Đăng video Shorts của 1 series lên YouTube qua YouTube Data API v3.

Lấy tiêu đề + mô tả từ <series>-tieu-de.md ở thư mục gốc dự án (dùng chung parser với
fb_upload_reels.py), video từ ~/Downloads/video-fb/<series>/. Ghi lại video đã đăng vào
~/Downloads/video-fb/<series>/yt_uploaded.json để không đăng trùng.

Xác thực: client_secret.json (OAuth Desktop client, project yt-uploader) ở thư mục gốc.
Lần đầu sẽ mở trình duyệt để chọn kênh "Hãy Thử Tưởng Tượng"; nếu Google báo
"Google hasn't verified this app" thì bấm Advanced -> Go to yt-uploader. Token lưu ở
yt_token.json (đã gitignore), các lần sau không hỏi lại.

Chạy bằng .venv/bin/python (đã cài google-api-python-client, google-auth-oauthlib).

Ví dụ:
  .venv/bin/python scripts/yt_upload.py dong-vat-ky-thu --dry-run
  .venv/bin/python scripts/yt_upload.py dong-vat-ky-thu --only 7,8,9 --start 2026-11-24
  .venv/bin/python scripts/yt_upload.py dong-vat-ky-thu --only 10 --now
  .venv/bin/python scripts/yt_upload.py dong-vat-ky-thu --only 1 --private   # thử, để riêng tư
  .venv/bin/python scripts/yt_upload.py --status                             # trạng thái đã đăng
  .venv/bin/python scripts/yt_upload.py --auth                               # chỉ đăng nhập
  .venv/bin/python scripts/yt_upload.py video-dai --set-thumbs --only 1      # đặt thumbnail cho video đã đăng

Thumbnail: nếu cạnh video có NN-slug.thumb.jpg/.png (hoặc NN-slug.jpg/.png) thì tự đặt sau khi upload
(ảnh > 2 MB tự nén lại). Kênh phải xác minh số điện thoại mới được đặt thumbnail tuỳ chỉnh; lỗi đặt
thumbnail không làm dừng batch. --no-thumb để bỏ qua.

Lưu ý: project API chưa qua YouTube API audit thì video tải lên bị YouTube khoá ở chế độ
riêng tư (kể cả khi hẹn giờ). Khi đó vào Studio đổi chế độ hiển thị bằng tay.
Hạn mức mặc định 10.000 đơn vị/ngày, mỗi lần upload ~1.600 → khoảng 6 video/ngày.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fb_upload_reels import ROOT, VIDEO_ROOT, make_schedule, parse_titles  # noqa: E402

from google.auth.transport.requests import Request  # noqa: E402
from google.oauth2.credentials import Credentials  # noqa: E402
from google_auth_oauthlib.flow import InstalledAppFlow  # noqa: E402
from googleapiclient.discovery import build  # noqa: E402
from googleapiclient.errors import HttpError  # noqa: E402
from googleapiclient.http import MediaFileUpload  # noqa: E402

THUMB_MAX = 2 * 1024 * 1024  # giới hạn 2 MB của YouTube

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly",
          "https://www.googleapis.com/auth/youtube.force-ssl",  # xoá video (--delete), tải phụ đề
          "https://www.googleapis.com/auth/yt-analytics.readonly"]  # scripts/yt_analytics.py
CLIENT_SECRET = os.path.join(ROOT, "client_secret.json")
TOKEN = os.path.join(ROOT, "yt_token.json")
CHANNEL_ID = "UCVsjfklGcdh0yI-eE_EuteA"  # Hãy Thử Tưởng Tượng
CATEGORY_EDUCATION = "27"
TZ = dt.timezone(dt.timedelta(hours=7))  # giờ Việt Nam


def get_service(api="youtube", version="v3"):
    """api="youtubeAnalytics", version="v2" để đọc số liệu Analytics."""
    creds = None
    if os.path.exists(TOKEN):
        creds = Credentials.from_authorized_user_file(TOKEN, SCOPES)
        if not set(SCOPES) <= set(json.load(open(TOKEN)).get("scopes") or []):  # token cũ thiếu quyền mới → đăng nhập lại
            print("Token thiếu quyền mới, cần đăng nhập lại...")
            creds = None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:  # token bị thu hồi/hết hạn → đăng nhập lại
                print(f"Làm mới token lỗi ({e}), đăng nhập lại...")
                creds = None
        if not creds or not creds.valid:
            if not os.path.exists(CLIENT_SECRET):
                sys.exit(f"Thiếu {CLIENT_SECRET}")
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET, SCOPES)
            creds = flow.run_local_server(port=0, prompt="consent",
                                          authorization_prompt_message="Mở trình duyệt để đăng nhập: {url}")
        with open(TOKEN, "w") as f:
            f.write(creds.to_json())
        os.chmod(TOKEN, 0o600)
    return build(api, version, credentials=creds, cache_discovery=False)


def check_channel(yt):
    ch = yt.channels().list(part="snippet", mine=True).execute().get("items", [])
    if not ch:
        sys.exit("Tài khoản đã đăng nhập không có kênh YouTube.")
    cid, name = ch[0]["id"], ch[0]["snippet"]["title"]
    if cid != CHANNEL_ID:
        sys.exit(f"Đang đăng nhập kênh '{name}' ({cid}), không phải kênh Hãy Thử Tưởng Tượng. "
                 f"Xoá {TOKEN} rồi chạy lại --auth để chọn đúng kênh.")
    return name


LONG = False  # --long: video dài 16:9 (không gắn #Shorts, link watch?v=)


def vlink(vid):
    return f"https://youtube.com/watch?v={vid}" if LONG else f"https://youtube.com/shorts/{vid}"


def build_meta(item):
    title = item["title"]
    if len(title) > 100:  # giới hạn của YouTube
        title = title[:99].rstrip() + "…"
    desc = item["desc"]
    if not LONG and "#Shorts" not in desc:
        desc = desc.rstrip() + " #Shorts"
    tags = list(dict.fromkeys(t for t in re.findall(r"#(\w+)", desc) if t.lower() != "shorts"))
    # YouTube cấm ký tự < > trong tiêu đề/mô tả
    title, desc = title.replace("<", "‹").replace(">", "›"), desc.replace("<", "‹").replace(">", "›")
    return title, desc, tags[:15]


def upload(yt, path, title, desc, tags, privacy, publish_at=None):
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "embeddable": True}
    if publish_at:
        status["privacyStatus"] = "private"
        status["publishAt"] = publish_at.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    body = {
        "snippet": {"title": title, "description": desc, "tags": tags, "categoryId": CATEGORY_EDUCATION,
                    "defaultLanguage": "vi", "defaultAudioLanguage": "vi"},
        "status": status,
    }
    media = MediaFileUpload(path, mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media, notifySubscribers=True)
    resp, retries = None, 0
    while resp is None:
        try:
            st, resp = req.next_chunk()
            if st:
                print(f"   {int(st.progress() * 100)}%", end="\r", flush=True)
        except HttpError as e:
            if e.resp.status in (500, 502, 503, 504) and retries < 5:
                retries += 1
                time.sleep(2 ** retries)
                continue
            raise
    return resp


def find_thumb(video_path):
    """Thumbnail cạnh video: NN-slug.thumb.jpg/.png (ưu tiên) hoặc NN-slug.jpg/.png."""
    base = os.path.splitext(video_path)[0]
    for suf in (".thumb.jpg", ".thumb.jpeg", ".thumb.png", ".jpg", ".jpeg", ".png"):
        if os.path.exists(base + suf):
            return base + suf
    return None


def prepare_thumb(path):
    """Trả về (đường dẫn file ≤ 2 MB, mimetype). Ảnh quá nặng thì nén lại JPEG 1280x720 vào file tạm."""
    mime = "image/png" if path.lower().endswith(".png") else "image/jpeg"
    if os.path.getsize(path) <= THUMB_MAX:
        return path, mime
    from PIL import Image
    out = os.path.join("/tmp", os.path.basename(os.path.splitext(path)[0]) + ".yt-thumb.jpg")
    im = Image.open(path).convert("RGB")
    im.thumbnail((1280, 720))
    for q in (90, 82, 74, 66, 58):
        im.save(out, "JPEG", quality=q, optimize=True)
        if os.path.getsize(out) <= THUMB_MAX:
            return out, "image/jpeg"
    raise ValueError(f"không nén được {path} xuống dưới 2 MB")


def set_thumb(yt, vid, path):
    """Đặt thumbnail; trả về None nếu OK, ngược lại là chuỗi lý do lỗi (không làm dừng cả batch)."""
    try:
        f, mime = prepare_thumb(path)
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(f, mimetype=mime)).execute()
        return None
    except HttpError as e:
        try:
            err = json.loads(e.content)["error"]
            reason = f"{err['errors'][0].get('reason')}: {err.get('message')}"
        except Exception:
            reason = str(e)
        if e.resp.status == 403:
            reason += " (kênh có thể chưa xác minh số điện thoại — youtube.com/verify)"
        return reason
    except Exception as e:
        return str(e)


def channel_videos(yt, pages=2):
    """50*pages video mới nhất của kênh (snippet + status)."""
    up = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]
    up = up["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    for _ in range(pages):
        r = yt.playlistItems().list(part="contentDetails", playlistId=up, maxResults=50, pageToken=tok).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]
        tok = r.get("nextPageToken")
        if not tok:
            break
    out = []
    for i in range(0, len(ids), 50):
        out += yt.videos().list(part="snippet,status", id=",".join(ids[i:i + 50])).execute()["items"]
    return out


def scheduled_times(yt):
    """[(giờ VN, tiêu đề)] của các video đang hẹn giờ trong tương lai, đã sắp xếp."""
    now = dt.datetime.now(TZ)
    res = []
    for v in channel_videos(yt):
        pa = v["status"].get("publishAt")
        if pa:
            t = dt.datetime.fromisoformat(pa.replace("Z", "+00:00")).astimezone(TZ)
            if t > now:
                res.append((t, v["snippet"]["title"]))
    return sorted(res)


def show_calendar(yt):
    sched = scheduled_times(yt)
    if not sched:
        print("Không có video nào đang hẹn giờ.")
    for t, title in sched:
        print(f"  {t:%Y-%m-%d %H:%M}  {title[:70]}")


def schedule_after_last(n, slots, taken, per_day=3):
    """n mốc giờ (VN) sau video hẹn giờ cuối cùng trên kênh, tối đa per_day video/ngày (tính cả video đã hẹn)."""
    times = [dt.datetime.strptime(s, "%H:%M").time() for s in slots]
    floor = max([dt.datetime.now(TZ) + dt.timedelta(minutes=30)] + [t for t, _ in taken])
    per = {}
    for t, _ in taken:
        per[t.date()] = per.get(t.date(), 0) + 1
    out, day = [], floor.date()
    while len(out) < n:
        for tm in times:
            w = dt.datetime.combine(day, tm, tzinfo=TZ)
            if w > floor and per.get(day, 0) < per_day and len(out) < n:
                out.append(w)
                per[day] = per.get(day, 0) + 1
        day += dt.timedelta(days=1)
    return out


def log_path(series):
    return os.path.join(VIDEO_ROOT, series, "yt_uploaded.json")


def load_log(series):
    p = log_path(series)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def show_status(yt):
    for series in sorted(os.listdir(VIDEO_ROOT)):
        p = log_path(series)
        if not os.path.exists(p):
            continue
        log = json.load(open(p, encoding="utf-8"))
        ids = [r["video_id"] for r in log.values()]
        info = {}
        for i in range(0, len(ids), 50):
            for v in yt.videos().list(part="status", id=",".join(ids[i:i + 50])).execute().get("items", []):
                info[v["id"]] = v["status"]
        print(f"== {series}")
        for fname, rec in sorted(log.items()):
            st = info.get(rec["video_id"])
            if not st:
                print(f"  {fname}: không tìm thấy (đã xoá?) id={rec['video_id']}")
                continue
            extra = f" publishAt={st['publishAt']}" if st.get("publishAt") else ""
            print(f"  {fname}: {st.get('uploadStatus')} / {st.get('privacyStatus')}{extra}"
                  f"{' | ' + st['rejectionReason'] if st.get('rejectionReason') else ''}"
                  f" {vlink(rec['video_id'])}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("series", nargs="?")
    ap.add_argument("--start", help="Ngày bắt đầu hẹn giờ YYYY-MM-DD (mặc định: hôm nay)")
    ap.add_argument("--per-day", type=int, default=None,
                    help="Tối đa video/ngày (mặc định = số khung giờ trong --slots; quy tắc 13: Shorts 2/ngày)")
    ap.add_argument("--slots", default="11:00,19:00",  # quy tắc 13 (2026-12-01): 2 Shorts/ngày, trước đó 07:00,11:00,19:00
                    help="Giờ đăng mỗi ngày, giờ VN (Shorts 2/ngày theo quy tắc 13)")
    ap.add_argument("--after-last", action="store_true",
                    help="Tự xếp lịch nối tiếp sau video hẹn giờ cuối cùng trên kênh (bỏ qua --start)")
    ap.add_argument("--calendar", action="store_true", help="Xem các video đang hẹn giờ trên kênh")
    ap.add_argument("--only", help="Chỉ đăng các tập này, vd 1,2,7")
    ap.add_argument("--now", action="store_true", help="Đăng công khai ngay")
    ap.add_argument("--private", action="store_true", help="Tải lên ở chế độ riêng tư, không hẹn giờ")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--auth", action="store_true", help="Chỉ đăng nhập và kiểm tra kênh")
    ap.add_argument("--long", action="store_true", help="Video dài 16:9: không thêm #Shorts (vd series video-dai)")
    ap.add_argument("--set-thumbs", action="store_true",
                    help="Chỉ đặt thumbnail cho video ĐÃ đăng của series (theo yt_uploaded.json), kết hợp --only")
    ap.add_argument("--no-thumb", action="store_true", help="Không đặt thumbnail khi đăng")
    ap.add_argument("--delete", action="store_true",
                    help="XOÁ HẲN trên kênh các video ĐÃ đăng của series (theo yt_uploaded.json), kết hợp --only; "
                         "để đăng lại bản sửa. Không hoàn tác được — luôn --dry-run trước")
    a = ap.parse_args()
    global LONG
    LONG = a.long or a.series == "video-dai"

    if not a.series and not (a.status or a.auth or a.calendar):
        ap.error("cần tên series")

    if a.set_thumbs:
        return set_thumbs_only(a)
    if a.delete:
        return delete_uploaded(a)

    items = parse_titles(a.series) if a.series else {}
    done = load_log(a.series) if a.series else {}
    todo = []
    for n in ([int(x) for x in a.only.split(",")] if a.only else sorted(items)):
        it = items.get(n)
        if not it:
            print(f"#{n}: không có trong file tiêu đề, bỏ qua")
            continue
        path = os.path.join(VIDEO_ROOT, a.series, it["file"])
        if not os.path.exists(path):
            print(f"#{n}: thiếu file {path}, bỏ qua")
            continue
        if it["file"] in done:
            print(f"#{n}: đã đăng rồi (id={done[it['file']]['video_id']}), bỏ qua")
            continue
        if not it["desc"]:
            print(f"#{n}: chưa có mô tả trong file tiêu đề, bỏ qua")
            continue
        todo.append((n, it, path))

    mode = "private" if a.private else ("public" if a.now else "scheduled")
    slots = [s.strip() for s in a.slots.split(",") if s.strip()]
    sched, yt = [], None
    if todo or a.calendar or not a.dry_run:
        yt = get_service()
        print(f"Kênh: {check_channel(yt)}")
    if a.calendar:
        return show_calendar(yt)
    if todo:  # bỏ video đã có trên kênh (vd đăng tay qua Studio) — so theo tiêu đề
        on_channel = {v["snippet"]["title"].strip() for v in channel_videos(yt, pages=4)}
        keep = []
        for n, it, path in todo:
            if build_meta(it)[0] in on_channel:
                print(f"#{n}: đã có trên kênh (cùng tiêu đề), bỏ qua")
            else:
                keep.append((n, it, path))
        todo = keep
    if a.series and mode == "scheduled":
        if a.after_last:
            sched = schedule_after_last(len(todo), slots, scheduled_times(yt),
                                        per_day=a.per_day or len(slots)) if todo else []
        else:
            sched = [w.replace(tzinfo=TZ) for w in make_schedule(len(todo), a.start or dt.date.today().isoformat(), slots)]

    if a.dry_run:
        for i, (n, it, path) in enumerate(todo):
            title, desc, tags = build_meta(it)
            label = sched[i].strftime("%Y-%m-%d %H:%M") if sched else mode
            th = find_thumb(path)
            th_s = (f"{os.path.basename(th)} ({os.path.getsize(th) / 1e6:.1f} MB)" if th
                    else ("THIẾU — quy tắc 10 bắt buộc có thumbnail!" if LONG else "không có (YouTube tự chọn)"))
            print(f"#{n} {it['file']} -> {label}\n   {title}\n   tags: {', '.join(tags)}\n   thumbnail: {th_s}")
        return

    if a.status:
        return show_status(yt)
    if a.auth:
        return

    for i, (n, it, path) in enumerate(todo):
        when = sched[i] if sched else None
        title, desc, tags = build_meta(it)
        label = when.strftime("%Y-%m-%d %H:%M") if when else mode
        print(f"#{n} {it['file']} -> {label}")
        try:
            resp = upload(yt, path, title, desc, tags, "public" if mode == "public" else "private", when)
        except HttpError as e:
            reason = ""
            try:
                reason = json.loads(e.content)["error"]["errors"][0]["reason"]
            except Exception:
                pass
            if reason in ("quotaExceeded", "uploadLimitExceeded", "rateLimitExceeded"):
                sys.exit(f"   Dừng: {reason} — hết hạn mức hôm nay, chạy lại lệnh này vào ngày mai "
                         f"(các video đã đăng được ghi trong {log_path(a.series)}).")
            raise
        vid = resp["id"]
        st = resp.get("status", {})
        done[it["file"]] = {"video_id": vid, "episode": n, "mode": mode,
                            "publish_at": label if when else "",
                            "uploaded": dt.datetime.now().isoformat(timespec="seconds")}
        print(f"   OK {vlink(vid)} ({st.get('privacyStatus')}"
              f"{', publishAt ' + st['publishAt'] if st.get('publishAt') else ''})")
        th = None if a.no_thumb else find_thumb(path)
        if th:
            err = set_thumb(yt, vid, th)
            done[it["file"]]["thumb"] = os.path.basename(th) if not err else ""
            print(f"   thumbnail: {'OK ' + os.path.basename(th) if not err else 'LỖI ' + err}")
        elif LONG and not a.no_thumb:
            print("   CẢNH BÁO: video dài chưa có thumbnail (NN-slug.thumb.jpg) — quy tắc 10")
        json.dump(done, open(log_path(a.series), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def delete_uploaded(a):
    """Xoá hẳn video đã đăng qua script (đọc yt_uploaded.json) rồi bỏ khỏi log, để đăng lại bản mới."""
    done = load_log(a.series)
    eps = {int(x) for x in a.only.split(",")} if a.only else None
    jobs = [(f, r) for f, r in sorted(done.items()) if not eps or r.get("episode") in eps]
    for fname, rec in jobs:
        print(f"XOÁ {fname} id={rec['video_id']} {vlink(rec['video_id'])}")
    if a.dry_run or not jobs:
        return
    yt = get_service()
    print(f"Kênh: {check_channel(yt)}")
    for fname, rec in jobs:
        try:
            yt.videos().delete(id=rec["video_id"]).execute()
            print(f"   đã xoá {fname}")
        except HttpError as e:
            if e.resp.status != 404:
                print(f"   LỖI {fname}: {e}")
                continue
            print(f"   {fname}: không còn trên kênh")
        done.pop(fname)
        json.dump(done, open(log_path(a.series), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


def set_thumbs_only(a):
    """Đặt thumbnail cho video đã đăng (đọc video_id từ yt_uploaded.json)."""
    done = load_log(a.series)
    eps = {int(x) for x in a.only.split(",")} if a.only else None
    jobs = []
    for fname, rec in sorted(done.items()):
        if eps and rec.get("episode") not in eps:
            continue
        th = find_thumb(os.path.join(VIDEO_ROOT, a.series, fname))
        if not th:
            print(f"{fname}: không có file thumbnail, bỏ qua")
            continue
        jobs.append((fname, rec, th))
        print(f"{fname} (id={rec['video_id']}) <- {os.path.basename(th)} ({os.path.getsize(th) / 1e6:.1f} MB)")
    if a.dry_run or not jobs:
        return
    yt = get_service()
    print(f"Kênh: {check_channel(yt)}")
    for fname, rec, th in jobs:
        err = set_thumb(yt, rec["video_id"], th)
        print(f"   {fname}: {'OK' if not err else 'LỖI ' + err}")
        if not err:
            rec["thumb"] = os.path.basename(th)
    json.dump(done, open(log_path(a.series), "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()

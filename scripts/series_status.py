"""Xem một series Shorts đang ở bước nào, để làm tiếp hoặc giao cho agent khác.

    python3 -I scripts/series_status.py <series>          # vd ky-luc-doi-that

Đọc <series>_topics.json + <series>_result.json (thư mục gốc dự án), rồi kiểm tra từng tập:
audio (storage/tasks/<id>/audio.mp3) → ghép cảnh (combined-1.mp4) → render (final-1.mp4) → file ở Downloads
(~/Downloads/video-fb/<series>/NN-slug.mp4) → thumbnail (.thumb.jpg) → đã ghép thumbnail vào đầu (_goc/NN-slug.mp4).
Cuối cùng in bước tiếp theo nên làm.
"""
import json, os, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def dur(f):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                             capture_output=True, text=True, timeout=20).stdout.strip()
        return float(out)
    except Exception:
        return None


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    s = sys.argv[1]
    tp = os.path.join(ROOT, f"{s}_topics.json")
    if not os.path.exists(tp):
        sys.exit(f"Không thấy {tp}. Series chưa có kịch bản → bắt đầu từ skill kich-ban-video-ngan (tab Opus).")
    topics = json.load(open(tp))
    rp = os.path.join(ROOT, f"{s}_result.json")
    res = {r["index"]: r for r in json.load(open(rp))} if os.path.exists(rp) else {}
    dl = os.path.expanduser(f"~/Downloads/video-fb/{s}")
    cols = ["audio", "ghép", "render", "Downloads", "thumb", "thumb đầu video"]
    print(f"Series: {s} · {len(topics)} tập · topics: {os.path.basename(tp)} · result: {'có' if res else 'CHƯA CÓ'}")
    print(f"{'#':>3}  {'slug':42} " + " ".join(f"{c:>10}" for c in cols) + "   ghi chú")
    todo = {c: [] for c in cols}
    for t in topics:
        n, slug = t["n"], t["slug"]
        r = res.get(n) or {}
        tid = r.get("task_id")
        td = os.path.join(ROOT, "storage/tasks", tid) if tid else None
        ok = {
            "audio": bool(td and os.path.exists(f"{td}/audio.mp3") and os.path.exists(f"{td}/subtitle.srt")),
            "ghép": bool(td and os.path.exists(f"{td}/combined-1.mp4")),
            "render": bool(td and os.path.exists(f"{td}/final-1.mp4")),
            "Downloads": os.path.exists(f"{dl}/{slug}.mp4"),
            "thumb": os.path.exists(f"{dl}/{slug}.thumb.jpg"),
            "thumb đầu video": os.path.exists(f"{dl}/_goc/{slug}.mp4"),
        }
        note = []
        if ok["audio"]:
            d = dur(f"{td}/audio.mp3")
            if d:
                note.append(f"audio {d:.0f}s")
        if r.get("bgm"):
            note.append(r["bgm"].split(" - ")[0])
        # Video đã ở Downloads thì các bước trong storage coi như xong (task dir có thể đã bị dọn)
        if ok["Downloads"]:
            ok["audio"] = ok["ghép"] = ok["render"] = True
        for c in cols:
            if not ok[c]:
                todo[c].append(n)
        print(f"{n:>3}  {slug[:42]:42} " + " ".join(f"{'✅' if ok[c] else '·':>10}" for c in cols) + "   " + ", ".join(note))
    td_md = os.path.exists(os.path.join(ROOT, f"{s}-tieu-de.md"))
    ho_md = os.path.exists(os.path.join(ROOT, f"{s}-kich-ban-chi-tiet.md"))
    print(f"\nFile tiêu đề {s}-tieu-de.md: {'✅' if td_md else 'chưa có'} · File bàn giao {s}-kich-ban-chi-tiet.md: {'✅' if ho_md else 'chưa có'}")
    print("\nBƯỚC TIẾP THEO:")
    if todo["audio"]:
        print(f"- Tạo giọng đọc cho tập {todo['audio']} (bước 1 skill dung-video-ngan: generate_audio_batch.py, topics chỉ gồm các tập này).")
    rest = [n for n in todo["Downloads"] if n not in todo["audio"]]
    if rest:
        print(f"- Dựng storyboard + render tập {rest} (bước 2 skill dung-video-ngan, mỗi lần 1 video).")
    if not todo["Downloads"] and todo["thumb"]:
        print(f"- Làm thumbnail tập {todo['thumb']} (bước 4 skill dung-video-ngan).")
    if not todo["thumb"] and todo["thumb đầu video"]:
        print(f"- Ghép thumbnail vào 0,1 giây đầu tập {todo['thumb đầu video']} (bước 4 skill dung-video-ngan).")
    if not todo["Downloads"] and not td_md:
        print(f"- Tạo {s}-tieu-de.md (bước 5 skill dung-video-ngan).")
    if not any(todo.values()) and td_md:
        print("- Series đã xong. Đăng bằng skill dang-youtube (bước 6 skill dung-video-ngan).")


if __name__ == "__main__":
    main()

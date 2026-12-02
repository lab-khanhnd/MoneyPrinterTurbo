"""Sinh file bàn giao <series>-kich-ban-chi-tiet.md từ <series>_topics.json, để một agent khác dựng tiếp series Shorts.

    python3 -I scripts/make_handoff.py <series> [--out đường-dẫn.md]

Ngoài các trường bắt buộc của topics.json (n, episode, slug, t1, t2, highlight, source, hook_type, nhom, canh_mo, script),
script dùng thêm các trường TUỲ CHỌN nếu có:
  "voice":      giọng đã gán (vd "gemini:Puck-Bac")
  "canh":       kế hoạch cảnh, 1 phần tử cho mỗi câu thoại (tách câu theo . ! ?), mỗi phần tử ["hình ảnh", "chữ trên màn hình"]
                Ký hiệu nguồn: [C] clip Pexels/Pixabay · [P] ảnh Pexels · [W] ảnh Wikimedia Commons · [MH] minh hoạ gần đúng
  "do_kho":     ghi chú độ khó cảnh quay (vd "KHÓ: không có clip thật, dùng ảnh Commons ...")
  "kiem_chung": ghi chú kiểm chứng số liệu / điều không được nói
Thiếu "canh" thì bảng để trống cột Hình ảnh/Chữ cho agent dựng tự điền.
Trạng thái từng tập lấy từ <series>_result.json + series_status.py.
"""
import argparse, json, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def sents(t):
    return [x for x in re.split(r"(?<=[.!?])\s+", t.strip()) if x]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("series")
    ap.add_argument("--out")
    a = ap.parse_args()
    s = a.series
    topics = json.load(open(os.path.join(ROOT, f"{s}_topics.json")))
    rp = os.path.join(ROOT, f"{s}_result.json")
    res = {r["index"]: r for r in json.load(open(rp))} if os.path.exists(rp) else {}
    status = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "scripts/series_status.py"), s],
                            capture_output=True, text=True).stdout.strip()
    ep = topics[0]["episode"].split(" · ")[0]
    o = [f"# {ep} — Hướng dẫn dựng + Kịch bản chi tiết ({len(topics)} Shorts)", "",
         f"File bàn giao sinh tự động bằng `scripts/make_handoff.py {s}`. Dữ liệu chuẩn: `{s}_topics.json` — "
         "**không sửa nội dung kịch bản** (đã duyệt); muốn sửa thì báo người dùng.", "",
         "## 1. Trạng thái hiện tại", "", "```", status, "```", "",
         "Xem lại bất cứ lúc nào: `python3 -I scripts/series_status.py " + s + "`.", "",
         "## 2. Cách làm", "",
         "File này do tab Opus (skill `kich-ban-video-ngan`) viết. Tab Sonnet làm theo skill **`dung-video-ngan`** "
         "(`.claude/skills/dung-video-ngan/SKILL.md`), từ bước đang dở ở bảng trên. Tóm tắt:",
         "1. Đọc `CLAUDE.md` (quy tắc kênh), `.claude/skills/tao-series-dong-vat/references/agent_brief.md` (dựng 1 video), "
         "`HUONG-DAN-VIDEO-KHO-TIM-CANH.md` mục 1–3 (nguồn hình, ảnh tĩnh).",
         "2. Thiếu giọng đọc → `generate_audio_batch.py` (bước 4 của skill), topics chỉ gồm các tập còn thiếu, giữ trường `voice`.",
         "3. Dựng **từng video một** (không song song, tránh lỗi 429), theo bảng cảnh bên dưới; mốc thời gian thật lấy từ `subtitle.srt`; "
         "mỗi cảnh 1,5–2,5 giây; cảnh 0–2 giây phải động.",
         f"4. Copy ra `~/Downloads/video-fb/{s}/NN-slug.mp4`, làm thumbnail + ghép 0,1 giây đầu (quy tắc 12), "
         f"tạo `{s}-tieu-de.md`, dọn `storage/cache_videos/`.",
         "5. **Không** đăng video, không đổi `config.toml`, không tải nhạc ngoài `resource/songs/`. "
         "Không dùng khung hình phim/hoạt hình, logo, watermark, ảnh không rõ giấy phép.", "",
         "---", "", "## 3. Kịch bản chi tiết từng tập", ""]
    for t in topics:
        n = t["n"]; r = res.get(n) or {}
        ss = sents(t["script"]); canh = t.get("canh") or []
        if not canh:
            print(f"CẢNH BÁO tập {n}: chưa có trường canh — tab Sonnet sẽ phải tự chọn cảnh", file=sys.stderr)
        elif len(canh) != len(ss):
            print(f"CẢNH BÁO tập {n}: {len(canh)} cảnh nhưng {len(ss)} câu — bảng có thể lệch", file=sys.stderr)
        o += [f"### {n}. {t['t1']} → {t['t2']}", "",
              f"- **File:** `{t['slug']}.mp4` · **Nhãn tập (--episode):** `{t['episode']}`",
              f"- **T1:** `{t['t1']}` · **T2:** `{t['t2']}`",
              f"- **--highlight:** `{t['highlight']}`",
              f"- **--source:** `{t['source']}` (có ảnh minh hoạ thì thêm `· Ảnh: … (minh hoạ)`)",
              f"- **hook_type:** {t.get('hook_type')} · **nhom:** {t.get('nhom')} · **Giọng:** {r.get('voice') or t.get('voice', '?')}"
              f" · **BGM:** \"{r.get('bgm', '?')}\"",
              f"- **task_id:** {('`' + r['task_id'] + '`') if r.get('task_id') else 'chưa có'}",
              f"- **Cảnh mở 0–2s:** {t.get('canh_mo', '?')}"]
        if t.get("do_kho"):
            o.append(f"- **Độ khó cảnh quay:** {t['do_kho']}")
        if t.get("kiem_chung"):
            o.append(f"- **Kiểm chứng:** {t['kiem_chung']}")
        o += ["", "**Kịch bản (đọc TTS nguyên văn):**", "", f"> {t['script']}", "",
              "| # | Lời đọc | Hình ảnh | Chữ |", "|---|---|---|---|"]
        for i, x in enumerate(ss):
            img, txt = (canh[i] + ["", ""])[:2] if i < len(canh) else ("", "")
            o.append(f"| {i + 1} | {x} | {img} | {txt} |")
        o += ["", "---", ""]
    out = a.out or os.path.join(ROOT, f"{s}-kich-ban-chi-tiet.md")
    open(out, "w").write("\n".join(o))
    print("wrote", out)


if __name__ == "__main__":
    main()

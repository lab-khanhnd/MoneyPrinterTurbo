"""Kiểm tra kịch bản Shorts trong <series>_topics.json theo quy tắc 1, 4, 6, 7, 11, 13 (CLAUDE.md) TRƯỚC khi dựng.

    .venv/bin/python -I scripts/check_topics.py <series>_topics.json [--only 1,2]

Mỗi topic cần các trường: n, episode, slug, t1, t2, highlight, source, hook_type, script,
và từ 2026-12-01 thêm:
  "nhom":    vu-tru | thien-nhien | dong-vat | dia-danh | ky-luc   (nhóm chủ đề đã chứng minh giữ người xem)
  "canh_mo": mô tả cảnh 0–2 giây (động, chủ thể rõ, "wow")      vd "drone bay qua miệng hố sụt khổng lồ"
LỖI = phải sửa trước khi dựng. CẢNH BÁO = xem lại, có lý do thì giữ.
"""
import argparse
import json
import re
import sys

NHOM_OK = {"vu-tru", "thien-nhien", "dong-vat", "dia-danh", "ky-luc"}
BANNED = ["giết", "chém", "máu", "xác chết", "tra tấn"]
BAD_OPENINGS = ["hãy thử tưởng tượng", "xin chào", "chào các bạn", "bạn có biết", "ngày "]
# Chủ đề/cảnh mở giữ người xem kém (Analytics 11/2026: 16–33% ở lại) — chỉ cảnh báo
WEAK_WORDS = ["nhiệt kế", "độ ẩm", "sữa bò", "tiền lương", "tiết kiệm", "giấc ngủ", "điện thoại", "nước ngọt",
              "cắt tóc", "con khỉ đột", "ăn tre", "thu nhập"]
AB_PATTERNS = [r"\bhay\b", r"\bhoặc\b", r"\b1 hay 2\b", r"\bA hay B\b", r"\bđoán\b"]


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?…])\s+", text.strip()) if s.strip()]


def words(s):
    return len(re.findall(r"\w+", s))


def check(t, errs, warns):
    sc = t.get("script", "")
    ss = sentences(sc)
    nw = words(sc)
    if not 170 <= nw <= 200:
        (errs if not 150 <= nw <= 215 else warns).append(f"kịch bản {nw} từ (chuẩn 170–200)")
    if not ss:
        errs.append("không có kịch bản")
        return
    first = ss[0]
    if words(first) > 20:
        errs.append(f"câu đầu {words(first)} từ (tối đa 20)")
    if not re.search(r"\d", first):
        warns.append("câu đầu không có con số — cú sốc có số giữ người xem tốt hơn")
    if any(first.lower().startswith(b) for b in BAD_OPENINGS):
        errs.append(f"câu đầu mở bằng câu dẫn/chào hỏi/ngày tháng: «{first[:40]}»")
    last = ss[-1]
    if words(last) > 12 or not re.search(r"theo dõi|đăng ký", last.lower()):
        errs.append(f"câu cuối phải là câu theo dõi ≤ 12 từ (đang {words(last)} từ): «{last[:50]}»")
    q = ss[-2] if len(ss) > 1 else ""
    if not q.endswith("?"):
        errs.append("câu áp chót phải là câu hỏi CTA")
    elif not any(re.search(p, q, re.I) for p in AB_PATTERNS):
        warns.append(f"câu hỏi CTA nên dạng chọn A/B dễ trả lời (vd '... 1 hay 2?'): «{q[:60]}»")
    if "..." not in sc and "…" not in sc:
        warns.append("chưa có '...' trước cú chốt")
    low = sc.lower()
    for b in BANNED:
        if re.search(rf"\b{b}\b", low):
            errs.append(f"từ nhạy cảm: «{b}»")
    weak = [w for w in WEAK_WORDS if w in (low + " " + t.get("t1", "").lower())]
    if weak:
        warns.append(f"có dấu hiệu chủ đề/cảnh đời thường giữ người xem kém: {weak}")
    for k in ("t1", "t2", "highlight", "source", "hook_type", "slug", "episode"):
        if not t.get(k):
            errs.append(f"thiếu trường «{k}»")
    if t.get("slug") and not re.match(r"^\d{2}-", t["slug"]):
        errs.append("slug phải có tiền tố NN- (quy tắc 2b)")
    if words(t.get("t1", "")) > 6:
        warns.append(f"dòng 1 tiêu đề dài {words(t['t1'])} từ (nên 3–5)")
    if t.get("t2") and not t["t2"].strip().endswith("?"):
        warns.append(f"dòng 2 nên là câu hỏi gợi tò mò, không lộ đáp án: «{t['t2']}»")
    hl = [h for h in t.get("highlight", "").split("|") if h]
    if not 3 <= len(hl) <= 5:
        warns.append(f"highlight có {len(hl)} cụm (nên 3–5)")
    for h in hl:
        if h.lower() not in low:
            errs.append(f"cụm highlight không có trong kịch bản: «{h}»")
    if t.get("nhom") not in NHOM_OK:
        errs.append(f"thiếu/sai «nhom» (một trong {sorted(NHOM_OK)})")
    if not t.get("canh_mo"):
        errs.append("thiếu «canh_mo» — mô tả cảnh 0–2 giây động & 'wow'; không tìm được cảnh mạnh thì đừng làm chủ đề này")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("topics")
    ap.add_argument("--only")
    a = ap.parse_args()
    topics = json.load(open(a.topics, encoding="utf-8"))
    if a.only:
        keep = {int(x) for x in a.only.split(",")}
        topics = [t for t in topics if t.get("n") in keep]
    total_err = 0
    for t in topics:
        errs, warns = [], []
        check(t, errs, warns)
        total_err += len(errs)
        mark = "❌" if errs else ("⚠️ " if warns else "✅")
        print(f"{mark} #{t.get('n')} {t.get('slug', '')}  ({words(t.get('script', ''))} từ, {t.get('hook_type')}, {t.get('nhom')})")
        for e in errs:
            print(f"     LỖI: {e}")
        for w in warns:
            print(f"     cảnh báo: {w}")
    # kiểm tra cả batch
    types = {t.get("hook_type") for t in topics}
    if len(topics) >= 5 and len(types) < 3:
        print(f"❌ BATCH: chỉ {len(types)} hook_type khác nhau (cần ≥ 3)"); total_err += 1
    neu = sum(1 for t in topics if t.get("script", "").strip().lower().startswith("nếu")
              or t.get("t1", "").strip().upper().startswith("NẾU"))
    if neu > 2:
        print(f"❌ BATCH: {neu} video mở bằng khuôn 'Nếu...' (tối đa 2)"); total_err += 1
    print(f"\n{len(topics)} topic · {total_err} lỗi")
    sys.exit(1 if total_err else 0)


if __name__ == "__main__":
    main()

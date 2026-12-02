---
name: kich-ban-video-ngan
description: TAB OPUS — lên kịch bản cho một series 10 Shorts của kênh "Hãy Thử Tưởng Tượng" và viết hướng dẫn dựng chi tiết từng câu để tab Sonnet làm video. Gồm chọn chủ đề, viết + kiểm chứng kịch bản, chờ người dùng duyệt, lên cảnh cho từng câu, sinh file bàn giao <series>-kich-ban-chi-tiet.md. DỪNG ở đó, không thu giọng/dựng/đăng. Dùng khi người dùng nói "làm series mới", "viết kịch bản series", "làm thêm phần X", "lên kịch bản Shorts về ...", hoặc đưa danh sách chủ đề muốn làm video ngắn. Dựng video thì dùng skill dung-video-ngan (tab Sonnet); video dài dùng kich-ban-video-dai.
---

# Lên kịch bản + hướng dẫn dựng series Shorts (tab Opus)

**Cách làm việc của người dùng:** 2 tab. Tab **Opus** (skill này) viết kịch bản và hướng dẫn dựng chi tiết rồi **dừng**.
Tab **Sonnet** (skill `dung-video-ngan`) thu giọng, dựng, làm thumbnail, file tiêu đề và đăng.
→ Ở tab này **không** chạy TTS, không tìm clip, không render, không đăng. Mọi quyết định sáng tạo (chủ đề, lời thoại, cảnh,
chữ trên màn hình, nguồn ảnh) phải được chốt ở đây và ghi đủ rõ để Sonnet làm theo mà không phải tự sáng tác.

Quy tắc gốc: `CLAUDE.md` 1–13 (khi mâu thuẫn, theo `CLAUDE.md`).

## Bước 0 — Chuẩn bị
- Còn việc dở? `ls ~/Downloads/video-fb/`, `ls *-kich-ban-duyet.md *_topics.json`, `python3 -I scripts/series_status.py <series>` cho
  series gần nhất. Có series render dở / kịch bản chờ duyệt → **hỏi người dùng** làm nốt hay mở series mới.
- `ls resource/songs/*.mp3` (để gán nhạc). Có `.claude/upload-tmp/analytics-*.json` mới thì đọc chủ đề mạnh/yếu.

## Bước 1 — Chọn 10 chủ đề (cổng duyệt 1)
- Chỉ nhóm `vu-tru | thien-nhien | dong-vat | dia-danh | ky-luc` (quy tắc 13A). Ưu tiên phần 2/góc mới của video thắng lớn.
- Mỗi chủ đề: cú sốc có con số kiểm chứng được + nguồn chính thống; **cảnh mở 0–2 giây động, "wow"** có thật trên Pexels/NASA/Commons
  (đánh giá theo hiểu biết, không chạy tìm ảnh ở tab này). Không có cảnh mở mạnh → thay chủ đề.
- Kiểm tra trùng (`grep -i`): `chu-de-da-lam.md`, `*-tieu-de.md`, `*-kich-ban-duyet.md`, `chu-de-tiep-theo.md`, `y-tuong-chu-de/*.md`.
- Gửi bảng `# | chủ đề | cú sốc (con số) | cảnh mở | nhóm | hook_type` (≥ 3 hook_type, ≤ 2 khuôn "Nếu..."), **chờ duyệt**.

## Bước 2 — Viết kịch bản (cổng duyệt 2)
Mỗi kịch bản:
- **170–200 từ** (≈ 45 giây), câu ngắn 1 ý, số viết bằng chữ số, tránh từ nhạy cảm (quy tắc 4).
- Câu 1 = cú sốc có số, ≤ 20 từ, không câu dẫn → nêu ngộ nhận → 2–3 bằng chứng tăng dần → "Và đây là điều bất ngờ..." + cú chốt
  → câu kết dễ chia sẻ → **câu hỏi chọn 1/2** (một câu duy nhất kết bằng "?", vd "..., 1 hay 2?") → **câu theo dõi ≤ 12 từ nêu lời hứa series**.
- Mọi số liệu kiểm chứng bằng web (có thể giao 2–3 subagent kiểm chứng song song); điều dễ sai ghi vào `kiem_chung`.

`<series>_topics.json` ở gốc dự án, mỗi phần tử:
```json
{"n": 1, "episode": "TÊN SERIES · #1", "slug": "01-slug-khong-dau", "t1": "DÒNG 1 ≤ 5 TỪ?", "t2": "DÒNG 2 GỢI TÒ MÒ?",
 "highlight": "cụm 1|cụm 2|cụm 3", "source": "Nguồn: ...", "hook_type": "con-so-soc", "nhom": "vu-tru",
 "canh_mo": "mô tả cảnh 0–2s", "script": "...", "kiem_chung": "...", "do_kho": "..."}
```
- `slug` có tiền tố `NN-` = thứ tự đăng (quy tắc 2b). `t2` gợi tò mò, không lộ đáp án. `highlight` 3–5 cụm có nguyên văn trong kịch bản.
- Nên sinh topics.json bằng 1 script Python trong `.claude/upload-tmp/` (vd `build_<series>_topics.py`) để sửa lại dễ.
- `.venv/bin/python -I scripts/check_topics.py <series>_topics.json` → hết LỖI.
- Viết `<series>-kich-ban-duyet.md` (mẫu: `ky-luc-doi-that-kich-ban-duyet.md`), thêm chủ đề vào `chu-de-da-lam.md` ("chờ duyệt").
- **Dừng, gửi người dùng duyệt.**

## Bước 3 — Hướng dẫn dựng chi tiết (sau khi kịch bản được duyệt)

Đây là phần quyết định chất lượng video ở tab Sonnet. Với **mỗi tập**, thêm vào topics.json:

1. `"canh"`: **1 phần tử cho mỗi câu** (tách theo `. ! ?`; "Và đây là điều bất ngờ..." cũng là 1 câu), dạng `["hình ảnh", "chữ"]`.
   - Hình ảnh ghi rõ nguồn + cách tìm: `[C] "query tiếng Anh"` clip Pexels/Pixabay · `[P] "query"` ảnh Pexels ·
     `[W] \`Tên file.jpg\` (kích thước, giấy phép)` ảnh Commons · `[MH]` minh hoạ gần đúng (bắt buộc ghi để Sonnet thêm "minh hoạ" vào nguồn).
   - Câu dài (> 2,5 giây đọc) → ghi "2 cảnh: A → B". Câu 1 ghi mốc "0–1,2s ... → 1,2s ...".
   - Nói gì thấy nấy (con số → vật so sánh: quả bóng, toà nhà, người chạy nước rút); chủ thể chỉ có ảnh tĩnh → mở bằng clip bối cảnh
     0–1,2s rồi cắt vào ảnh; không đặt 2 vùng cắt cùng 1 ảnh liền nhau; câu cuối quay lại chủ thể chính.
   - Ghi rõ điều **cấm** ngay trong ô khi có rủi ro: "KHÔNG khung hình phim X", "KHÔNG ảnh người thật Y", "KHÔNG clip Schmidt Ocean".
   - Chữ: 3–5 từ viết hoa (con số / từ khoá), "—" nếu không cần.
2. `"do_kho"`: dễ / trung bình / KHÓ + vì sao + phương án (vd "không có clip thật → ảnh tiêu bản Commons X, Y").
3. `"kiem_chung"`: số liệu dễ nói sai, điều không được nói.
4. **Gán sẵn `"voice"`** (nhạc nền thì Sonnet tự xoay vòng) nối tiếp vòng giọng của series trước
   (`Charon-Bac → Puck-Nam → Puck-Bac → Charon-Nam`, xem giọng cuối ở `<series-trước>_result.json`).

Cảnh khó: đọc `HUONG-DAN-VIDEO-KHO-TIM-CANH.md` (nếu đã có tên file sẵn thì ghi vào), còn lại ghi 2–3 query + phương án dự phòng.
**Tiết kiệm token (người dùng yêu cầu 01/12/2026): tab Opus KHÔNG chạy tìm ảnh/clip, không xem contact sheet** — tab Sonnet tìm theo `canh`.

Rồi sinh file bàn giao:
```bash
python3 -I scripts/make_handoff.py <series>     # → <series>-kich-ban-chi-tiet.md (trạng thái + cách làm + bảng Lời đọc | Hình ảnh | Chữ)
```
Script cảnh báo nếu số cảnh ≠ số câu hoặc thiếu `canh` → sửa đến khi hết cảnh báo. Đọc lại file 1 lượt.

## Bước 4 — Bàn giao rồi DỪNG

Báo người dùng (ngắn): danh sách tập, file `<series>-kich-ban-chi-tiet.md`, tập nào cảnh khó, rồi đưa đoạn lệnh dán vào **tab Sonnet**:
```
Dựng series Shorts <series> theo skill dung-video-ngan.
File hướng dẫn: <series>-kich-ban-chi-tiet.md. Không sửa lời thoại.
```
Cập nhật memory (series, trạng thái "đã bàn giao cho tab Sonnet"). Không tự bắt đầu thu giọng hay dựng.

Nếu tab Sonnet báo cảnh không tìm được / kịch bản có vấn đề: sửa `canh` (hoặc lời thoại nếu người dùng đồng ý) trong script sinh
topics, chạy lại `check_topics.py` + `make_handoff.py`, báo Sonnet tập nào đổi.

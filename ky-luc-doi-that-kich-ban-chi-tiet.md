# Kỷ lục & Đời thật — Hướng dẫn dựng + Kịch bản chi tiết (10 Shorts)

Soạn 2026-12-01 để giao cho agent khác dựng. Kịch bản đã kiểm chứng số liệu (26/11) và đã chỉnh theo quy tắc 13 (CTA chọn 1/2, câu theo dõi nêu lời hứa series, `nhom`, `canh_mo`).
`check_topics.py`: **0 lỗi** (cảnh báo nhỏ: #2/#3 dài 201/203 từ, #9 câu đầu không có số, #10 dòng 1 dài 7 âm tiết — giữ nguyên có chủ đích).

## 0. File nguồn

- Dữ liệu chuẩn: `ky-luc-doi-that_topics.json` (gốc dự án) — sinh bằng `.claude/upload-tmp/build_kyluc_topics.py`. Sửa kịch bản thì sửa script đó rồi chạy lại, không sửa tay json.
- File này sinh bằng `.claude/upload-tmp/build_kyluc_handoff.py`.
- Quy tắc: `CLAUDE.md` (đặc biệt 1, 2, 2b, 3, 4, 5, 5b, 6, 7, 11, 12, 13). Brief dựng từng video: `.claude/skills/tao-series-dong-vat/references/agent_brief.md`. Kế hoạch cảnh khó: `HUONG-DAN-VIDEO-KHO-TIM-CANH.md` mục K3, K4, K7, K10.

## 1. Trạng thái khi bàn giao

| # | Audio (TTS) | task_id | Giọng | BGM |
|---|---|---|---|---|
| 1 | ✅ xong | `92c3c705-6947-4473-8f22-d7b1d7a72ec0` | gemini:Puck-Bac | Fun in the Sun - Chris Haugen.mp3 |
| 2 | ✅ xong | `594814eb-4b01-4975-94d7-3ce896a9569a` | gemini:Charon-Nam | Girasol - Quincas Moreira.mp3 |
| 3 | ✅ xong | `3e72b477-7ab9-4e76-9f9d-fe4dc7759b98` | gemini:Charon-Bac | Little Samba - Quincas Moreira.mp3 |
| 4 | ✅ xong | `d75aee76-cf92-4325-9cb0-463c9a730cd9` | gemini:Puck-Nam | Old MacDonald - The Green Orbs.mp3 |
| 5 | ✅ xong | `b4d6e39d-8dc4-4ea8-b4f9-69efdfeb2103` | gemini:Puck-Bac | Sad Eyed Waltz - Telecasted.mp3 |
| 6 | ⏳ chưa | — | gemini:Charon-Nam | Snack Time - The Green Orbs.mp3 |
| 7 | ⏳ chưa | — | gemini:Charon-Bac | Brain Trust - Wayne Jones.mp3 |
| 8 | ⏳ chưa | — | gemini:Puck-Nam | Dove Love - Quincas Moreira.mp3 |
| 9 | ⏳ chưa | — | gemini:Puck-Bac | Fun in the Sun - Chris Haugen.mp3 |
| 10 | ⏳ chưa | — | gemini:Charon-Nam | Girasol - Quincas Moreira.mp3 |

- Audio #1–#5 đã có `storage/tasks/<task_id>/audio.mp3` + `subtitle.srt`. **Lưu ý:** dài 48–53 giây (dài hơn chuẩn 38–45s vì kịch bản ~195–200 từ). Chấp nhận được; nếu muốn ngắn hơn thì cắt câu ở `build_kyluc_topics.py` rồi tạo lại audio.
- Chưa có video nào được dựng. `/tmp/kl_01_cand/` có 5 contact sheet Pexels cho #1 (dùng lại được).
- `ky-luc-doi-that_result.json` chỉ có #1–#5.

## 2. Các bước dựng

**B1 — Tạo audio #6–#10** (Gemini TTS, ~30s/video). Tạo topics chỉ gồm n=6..10 (giữ trường `voice` đã gán sẵn), BGM nối tiếp vòng xoay:
```bash
cd /Users/duykhanhnguyen/Workspace/Caerux/AI/MoneyPrinterTurbo
python3 -c "import json;d=json.load(open('ky-luc-doi-that_topics.json'));json.dump([x for x in d if x['n']>=6],open('/tmp/kl_6_10.json','w'),ensure_ascii=False)"
.venv/bin/python -I .claude/skills/tao-series-dong-vat/scripts/generate_audio_batch.py /tmp/kl_6_10.json /tmp/kl_6_10_result.json \
  "Snack Time - The Green Orbs.mp3" "Brain Trust - Wayne Jones.mp3" "Dove Love - Quincas Moreira.mp3" "Fun in the Sun - Chris Haugen.mp3" "Girasol - Quincas Moreira.mp3"
```
Rồi nối `/tmp/kl_6_10_result.json` vào `ky-luc-doi-that_result.json`. Sau khi tạo, liếc `subtitle.srt` xem có câu dài mà < 0,5s không (quy tắc 5).
Trước khi chạy: `ls resource/songs/*.mp3` để xác nhận pool vẫn 8 file (quy tắc 3).

**B2 — Dựng từng video** theo `agent_brief.md` (mỗi video 1 agent, **chạy tuần tự**, không song song → tránh lỗi 429). Tham số mỗi video ở mục 3 bên dưới. CAND_DIR gợi ý `/tmp/kl_NN_cand`. Bảng cảnh dưới đây là kế hoạch: mốc thời gian thật lấy từ `subtitle.srt`; mỗi cảnh 1,5–2,5s, câu dài thì tách 2 cảnh.
- Cảnh 0–2s phải động, chủ thể rõ (quy tắc 7, 11). Nếu chủ thể chỉ có ảnh tĩnh (#4, #5, #7, #10): mở bằng clip động 0–1,2s rồi cắt vào ảnh; có thể dùng `build_storyboard.py --ramp` + `finalize_with_title.py --bassdrop --hook-fx x,y` (quy tắc 8).
- Cột **Chữ** là gợi ý chữ trên màn hình (3–5 từ). `finalize_with_title.py` hiện tự làm: tiêu đề 2 dòng, phụ đề pop, tô vàng số + cụm `--highlight`, SFX. Chữ riêng từng cảnh chỉ làm nếu công cụ hỗ trợ; không có thì bỏ qua cột này.
- **Tuyệt đối không** dùng khung hình phim/hoạt hình (Kỷ Băng Hà, Vua Sư Tử, Madagascar, Đi tìm Dory, Titanic), ảnh Schmidt Ocean/BBC/NatGeo, ảnh có logo/watermark.
- Có ảnh/cảnh minh hoạ → thêm vào `--source`, vd `· Ảnh: Wikimedia Commons, Pexels (minh hoạ)`; ghi tác giả + giấy phép ảnh Commons để đưa vào mô tả.

**B3 — Kiểm tra sau render:** contact sheet `check.jpg` (brief bước 6); xác nhận BGM đúng file trong pool (quy tắc 3); copy ra `~/Downloads/video-fb/ky-luc-doi-that/NN-<slug>.mp4` (quy tắc 2b).

**B4 — Thumbnail (quy tắc 12):** `storage/thumbs/ky-luc-doi-that/cfg.json` + ảnh thật (Commons/Pexels qua `image_search_sheets.py`), chạy `.venv/bin/python -I scripts/make_shorts_thumb.py storage/thumbs/ky-luc-doi-that/cfg.json`; hộp đỏ = dòng T2 của video. Xuất `NN-<slug>.thumb.jpg`, rồi ghép thumbnail vào 0,1s đầu video bằng lệnh ffmpeg trong quy tắc 12 (bản gốc cất vào `_goc/`). Xem contact sheet 10 thumbnail trước khi giao.

**B5 — Sau cả batch:** `rm -rf storage/cache_videos/*`; tạo `ky-luc-doi-that-tieu-de.md` (quy tắc 2, mẫu `hien-tuong-ky-la-p2-tieu-de.md`) có dòng `Ảnh thumbnail: …` sau dòng `Nguồn:`; cập nhật `chu-de-da-lam.md` (đổi trạng thái "chờ duyệt" → "đã render"). Đăng bằng skill `dang-youtube` khi hàng chờ hiện tại đã đăng xong (sau 05/12, quy tắc 13).

---

## 3. Kịch bản chi tiết từng video

### 1. SÓNG CAO 26 MÉT? → VÌ SAO NÓ TO ĐẾN THẾ?

- **Slug / file:** `01-song-nazare-26-met.mp4` · **Nhãn tập:** `KỶ LỤC & ĐỜI THẬT · #1`
- **T1:** `SÓNG CAO 26 MÉT?` · **T2:** `VÌ SAO NÓ TO ĐẾN THẾ?`
- **--highlight:** `Nazaré|hẻm núi khổng lồ|cao gấp đôi`
- **--source:** `Nguồn: Guinness World Records (2022) · Instituto Hidrográfico (Bồ Đào Nha)`
- **hook_type:** con-so-soc · **nhom:** ky-luc · **Giọng:** gemini:Puck-Bac · **BGM:** "Fun in the Sun - Chris Haugen.mp3"
- **task_id:** `92c3c705-6947-4473-8f22-d7b1d7a72ec0`
- **Cảnh mở 0–2s:** con sóng khổng lồ đổ ập, người lướt ván nhỏ xíu trên mặt sóng (big wave surfing)
- **Độ khó cảnh quay:** Dễ: Pexels có nhiều clip sóng lớn. Đã tìm thử 5 sheet trong `/tmp/kl_01_cand/` (Nazare, big_wave_surfing, giant_wave_surfer, jet_ski_surfing, lighthouse_cliff_waves) — có thể dùng lại.
- **Kiểm chứng:** Không dùng con sóng 28,57 m (2024) vì chưa được công nhận. "Cao gấp đôi" theo mô hình sóng Nazaré (Nazaré Qualifica).

**Kịch bản (đọc TTS nguyên văn):**

> Con sóng cao 26,21 mét, ngang một tòa nhà 8 tầng, đã bị một người lướt ván chinh phục. Nhiều người nghĩ những con sóng lớn nhất thế giới chỉ có ở giữa đại dương. Thật ra, nó đổ vào một bãi biển gần thị trấn Nazaré, Bồ Đào Nha. Ngày 29 tháng 10 năm 2020, vận động viên người Đức Sebastian Steudtner được kéo vào con sóng ấy bằng mô tô nước, rồi lướt xuống chân sóng. Các nhà khoa học đo con sóng bằng cách lấy chính cẳng chân của anh làm thước. Năm 2022, Guinness công nhận đây là con sóng lớn nhất từng được lướt, vượt kỷ lục 24,38 mét trước đó. Và đây là điều bất ngờ... bí mật nằm dưới đáy biển: một hẻm núi khổng lồ sâu tới 5.000 mét, dài hơn 200 km, chạy tới gần sát bờ! Sóng đi qua mép hẻm núi bị bẻ hướng, gặp nhau rồi chồng lên nhau, có lúc cao gấp đôi. Bạn chọn lướt con sóng này hay đứng trên bờ xem, 1 hay 2? Theo dõi để mỗi ngày thêm 1 kỷ lục có thật!

| # | Lời đọc | Hình ảnh | Chữ |
|---|---|---|---|
| 1 | Con sóng cao 26,21 mét, ngang một tòa nhà 8 tầng, đã bị một người lướt ván chinh phục. | 0–1,2s [C] "big wave surfing" / "giant wave surfer": sóng khổng lồ đổ ập, người lướt nhỏ xíu → 1,2s [C] toà nhà 8 tầng nhìn từ dưới lên ("apartment building low angle") | 26,21 MÉT |
| 2 | Nhiều người nghĩ những con sóng lớn nhất thế giới chỉ có ở giữa đại dương. | [C] biển khơi mênh mông, sóng giữa đại dương ("open ocean waves aerial") | — |
| 3 | Thật ra, nó đổ vào một bãi biển gần thị trấn Nazaré, Bồ Đào Nha. | [C] "Nazare" (có clip thật mũi đá + hải đăng Nazaré, xem sheet `Nazare.jpg` trong /tmp/kl_01_cand) / "lighthouse cliff waves" | NAZARÉ, BỒ ĐÀO NHA |
| 4 | Ngày 29 tháng 10 năm 2020, vận động viên người Đức Sebastian Steudtner được kéo vào con sóng ấy bằng mô tô nước, rồi lướt xuống chân sóng. | 2 cảnh: [C] "jet ski surfing tow" (mô tô nước kéo người lướt) → [C] người lướt trượt xuống chân sóng | 29/10/2020 |
| 5 | Các nhà khoa học đo con sóng bằng cách lấy chính cẳng chân của anh làm thước. | [C] cận cảnh chân người lướt ván trên ván ("surfer legs board close up") | ĐO BẰNG CẲNG CHÂN |
| 6 | Năm 2022, Guinness công nhận đây là con sóng lớn nhất từng được lướt, vượt kỷ lục 24,38 mét trước đó. | [C] sóng lớn có người lướt khác ("big wave surf"), chèn 24,38 → 26,21 | 24,38 → 26,21 M |
| 7 | Và đây là điều bất ngờ... | [C] máy quay chìm xuống dưới mặt biển ("underwater descending dark") | — |
| 8 | bí mật nằm dưới đáy biển: một hẻm núi khổng lồ sâu tới 5.000 mét, dài hơn 200 km, chạy tới gần sát bờ! | [C] đáy biển sâu tối / vực dưới nước ("deep sea canyon", "underwater cliff") — có thể [MH] | SÂU 5.000 M |
| 9 | Sóng đi qua mép hẻm núi bị bẻ hướng, gặp nhau rồi chồng lên nhau, có lúc cao gấp đôi. | [C] 2 con sóng gặp nhau, sóng chồng ("waves colliding", "crossing waves") | CAO GẤP ĐÔI |
| 10 | Bạn chọn lướt con sóng này hay đứng trên bờ xem, 1 hay 2? | 2 cảnh: [C] người lướt trên sóng lớn → [C] đám đông đứng trên vách nhìn sóng | 1 LƯỚT · 2 ĐỨNG XEM |
| 11 | Theo dõi để mỗi ngày thêm 1 kỷ lục có thật! | [C] lặp lại cảnh sóng đẹp nhất (khác đoạn cắt) | — |

---

### 2. CÂY CAO 116 MÉT? → VÌ SAO KHÔNG AI ĐƯỢC ĐẾN?

- **Slug / file:** `02-cay-hyperion-116-met.mp4` · **Nhãn tập:** `KỶ LỤC & ĐỜI THẬT · #2`
- **T1:** `CÂY CAO 116 MÉT?` · **T2:** `VÌ SAO KHÔNG AI ĐƯỢC ĐẾN?`
- **--highlight:** `Hyperion|giữ bí mật|5.000 đô la`
- **--source:** `Nguồn: Guinness World Records · National Park Service (2022)`
- **hook_type:** loi-hua-canh · **nhom:** ky-luc · **Giọng:** gemini:Charon-Nam · **BGM:** "Girasol - Quincas Moreira.mp3"
- **task_id:** `594814eb-4b01-4975-94d7-3ce896a9569a`
- **Cảnh mở 0–2s:** drone bay dọc thân cây gỗ đỏ khổng lồ vút lên tán rừng (redwood forest drone)
- **Độ khó cảnh quay:** Trung bình: không có ảnh tự do của chính cây Hyperion → mọi cảnh cây là rừng gỗ đỏ minh hoạ (ghi "Ảnh minh hoạ" vào --source).
- **Kiểm chứng:** 116,07 m là số đo 2019 (Guinness). Phạt tối đa 5.000 USD + 6 tháng tù (NPS 2022). Tượng Nữ thần Tự do tính cả bệ ~93 m.

**Kịch bản (đọc TTS nguyên văn):**

> Cái cây cao nhất thế giới cao hơn 116 mét, nhưng vị trí của nó được giữ bí mật. Nhiều người nghĩ cây cao nhất thế giới phải là một điểm du lịch nổi tiếng. Cây có tên Hyperion, là một cây gỗ đỏ ở California, Mỹ. Năm 2006, 2 nhà thám hiểm Chris Atkins và Michael Taylor tình cờ tìm thấy nó giữa rừng. Lần đo năm 2019 cho thấy cây cao 116,07 mét, cao hơn cả tượng Nữ thần Tự do tính cả bệ. Cây ước tính đã 600 đến 800 tuổi. Dù vị trí không được công bố, tọa độ vẫn bị lan truyền trên mạng. Người tìm đến giẫm nát lớp đất quanh gốc, làm mất thảm dương xỉ và để lại cả rác thải. Và đây là điều bất ngờ... năm 2022, vườn quốc gia đóng cửa cả khu vực, ai cố tình vào có thể bị phạt tới 5.000 đô la và 6 tháng tù! Cái cây cao nhất thế giới chỉ được bảo vệ khi không ai nhìn thấy nó. Nên công bố vị trí cây này hay giữ bí mật? Theo dõi để mỗi ngày thêm 1 kỷ lục có thật!

| # | Lời đọc | Hình ảnh | Chữ |
|---|---|---|---|
| 1 | Cái cây cao nhất thế giới cao hơn 116 mét, nhưng vị trí của nó được giữ bí mật. | 0–1,5s [C] "redwood forest drone" / "tall trees looking up": drone vút dọc thân gỗ đỏ lên tán → [C] sương mù rừng gỗ đỏ | 116 MÉT |
| 2 | Nhiều người nghĩ cây cao nhất thế giới phải là một điểm du lịch nổi tiếng. | [C] đám đông du khách chụp ảnh ở điểm du lịch (không logo, không biển chữ) | — |
| 3 | Cây có tên Hyperion, là một cây gỗ đỏ ở California, Mỹ. | [C] rừng gỗ đỏ California, thân cây khổng lồ cận gốc ("giant sequoia redwood trunk" — chú ý gỗ đỏ ven biển, không phải sequoia núi nếu tránh được) | HYPERION |
| 4 | Năm 2006, 2 nhà thám hiểm Chris Atkins và Michael Taylor tình cờ tìm thấy nó giữa rừng. | [C] 2 người đi bộ đường dài trong rừng rậm ("hikers dense forest") — người không nhận diện, ghi minh hoạ | 2006 |
| 5 | Lần đo năm 2019 cho thấy cây cao 116,07 mét, cao hơn cả tượng Nữ thần Tự do tính cả bệ. | 2 cảnh: [C] nhìn thẳng lên ngọn cây cao → [C] tượng Nữ thần Tự do (drone, không chữ) | CAO HƠN TƯỢNG NỮ THẦN |
| 6 | Cây ước tính đã 600 đến 800 tuổi. | [C] vòng gỗ cận cảnh ("tree rings close up") | 600–800 TUỔI |
| 7 | Dù vị trí không được công bố, tọa độ vẫn bị lan truyền trên mạng. | [C] tay cầm điện thoại xem bản đồ GPS trong rừng — chỉ ở giữa video, KHÔNG ở cảnh mở | — |
| 8 | Người tìm đến giẫm nát lớp đất quanh gốc, làm mất thảm dương xỉ và để lại cả rác thải. | 2 cảnh: [C] dương xỉ thảm rừng ("forest ferns") → [C] giày giẫm lên đất/rác trong rừng ("litter in forest") | — |
| 9 | Và đây là điều bất ngờ... | [C] ánh nắng xuyên tán rừng (cảnh đẹp, chậm) | — |
| 10 | năm 2022, vườn quốc gia đóng cửa cả khu vực, ai cố tình vào có thể bị phạt tới 5.000 đô la và 6 tháng tù! | [C] lối mòn rừng bị chắn dây/hàng rào (tránh biển có chữ đọc được), [C] búa thẩm phán "gavel" | PHẠT 5.000 USD |
| 11 | Cái cây cao nhất thế giới chỉ được bảo vệ khi không ai nhìn thấy nó. | [C] drone lùi ra xa khỏi tán rừng gỗ đỏ bao la | — |
| 12 | Nên công bố vị trí cây này hay giữ bí mật? | [C] cảnh mở lặp lại (khác đoạn) | 1 CÔNG BỐ · 2 BÍ MẬT |
| 13 | Theo dõi để mỗi ngày thêm 1 kỷ lục có thật! | [C] tán rừng gỗ đỏ từ trên cao | — |

---

### 3. SÂU HƠN CẢ EVEREST? → DƯỚI ĐÁY CÓ THỨ GÌ?

- **Slug / file:** `03-rai-mariana-sau-hon-everest.mp4` · **Nhãn tập:** `KỶ LỤC & ĐỜI THẬT · #3`
- **T1:** `SÂU HƠN CẢ EVEREST?` · **T2:** `DƯỚI ĐÁY CÓ THỨ GÌ?`
- **--highlight:** `Challenger Deep|1.000 lần|túi nilon`
- **--source:** `Nguồn: Greenaway et al. (2021) · Chiba et al., Marine Policy (2018) · JAMSTEC`
- **hook_type:** con-so-soc · **nhom:** ky-luc · **Giọng:** gemini:Charon-Bac · **BGM:** "Little Samba - Quincas Moreira.mp3"
- **task_id:** `3e72b477-7ab9-4e76-9f9d-fe4dc7759b98`
- **Cảnh mở 0–2s:** đỉnh núi tuyết Everest rồi máy quay chìm dần vào biển sâu xanh thẫm
- **Độ khó cảnh quay:** Trung bình: không có ảnh túi nilon thật của Kaikō → minh hoạ. Trieste có ảnh US Navy trên Commons.
- **Kiểm chứng:** Túi nilon 10.898 m do robot Kaikō (JAMSTEC) quay năm 1998; KHÔNG nói Vescovo 2019 tìm thấy túi nilon. "Hơn 1 con voi trên con tem" quy đổi từ ~8 tấn/inch².

**Kịch bản (đọc TTS nguyên văn):**

> Nếu đặt đỉnh Everest xuống đáy rãnh Mariana, đỉnh núi vẫn chìm sâu khoảng 2 km dưới nước. Nhiều người nghĩ nơi sâu nhất Trái Đất là chốn chưa ai chạm tới. Điểm sâu nhất có tên Challenger Deep, sâu khoảng 10.935 mét, gần 11 km. Ở đó, áp suất mạnh hơn trên mặt đất hơn 1.000 lần, như có hơn 1 con voi đứng trên một con tem. Năm 1960, 2 nhà thám hiểm Jacques Piccard và Don Walsh lần đầu lặn xuống đáy. Năm 2012, đạo diễn phim Titanic, James Cameron, một mình lái tàu lặn xuống tới nơi. Và đây là điều bất ngờ... năm 1998, một robot lặn của Nhật Bản đã quay được một chiếc túi nilon ở độ sâu 10.898 mét! Hình ảnh ấy được lưu trong kho dữ liệu rác biển sâu của Nhật. Theo một nghiên cứu năm 2018, 89% mảnh nhựa lớn tìm thấy trong kho dữ liệu là đồ dùng một lần. Con người mới đến đây vài lần, nhưng rác của chúng ta đã đến trước. Bạn chọn lặn xuống Challenger Deep hay leo Everest, 1 hay 2? Theo dõi để mỗi ngày thêm 1 kỷ lục có thật!

| # | Lời đọc | Hình ảnh | Chữ |
|---|---|---|---|
| 1 | Nếu đặt đỉnh Everest xuống đáy rãnh Mariana, đỉnh núi vẫn chìm sâu khoảng 2 km dưới nước. | 0–1,2s [C] "mount everest aerial" đỉnh tuyết → 1,2s [C] "underwater descending dark ocean" máy quay chìm dần vào biển xanh thẫm | CHÌM SÂU 2 KM |
| 2 | Nhiều người nghĩ nơi sâu nhất Trái Đất là chốn chưa ai chạm tới. | [C] mặt biển tối/không đáy từ trên xuống | — |
| 3 | Điểm sâu nhất có tên Challenger Deep, sâu khoảng 10.935 mét, gần 11 km. | [C] biển sâu tối, hạt trôi lơ lửng ("deep sea particles") | 10.935 MÉT |
| 4 | Ở đó, áp suất mạnh hơn trên mặt đất hơn 1.000 lần, như có hơn 1 con voi đứng trên một con tem. | 2 cảnh: [C] áp suất/ vỏ bị ép ("crushing can") → [C] con voi + [P] con tem (vật so sánh) | ×1.000 ÁP SUẤT |
| 5 | Năm 1960, 2 nhà thám hiểm Jacques Piccard và Don Walsh lần đầu lặn xuống đáy. | [W] "Bathyscaphe Trieste" (ảnh US Navy, thường PD — xác nhận giấy phép trên trang file) | 1960 |
| 6 | Năm 2012, đạo diễn phim Titanic, James Cameron, một mình lái tàu lặn xuống tới nơi. | [C] tàu lặn nhỏ dưới biển sâu ("submarine underwater") — KHÔNG ảnh James Cameron, KHÔNG khung hình phim Titanic | 2012 |
| 7 | Và đây là điều bất ngờ... | [C] robot lặn/ROV ("underwater robot ROV") | — |
| 8 | năm 1998, một robot lặn của Nhật Bản đã quay được một chiếc túi nilon ở độ sâu 10.898 mét! | [C][MH] "plastic bag underwater" (túi nilon trôi dưới nước) — ghi minh hoạ | 10.898 MÉT |
| 9 | Hình ảnh ấy được lưu trong kho dữ liệu rác biển sâu của Nhật. | [C] màn hình máy tính lưu trữ dữ liệu/kho tư liệu (không logo) | — |
| 10 | Theo một nghiên cứu năm 2018, 89% mảnh nhựa lớn tìm thấy trong kho dữ liệu là đồ dùng một lần. | [C] rác nhựa dùng một lần (chai, cốc, túi) dưới nước/bãi biển | 89% LÀ ĐỒ DÙNG 1 LẦN |
| 11 | Con người mới đến đây vài lần, nhưng rác của chúng ta đã đến trước. | [C] rác nhựa trôi giữa biển xanh, ánh sáng mờ | — |
| 12 | Bạn chọn lặn xuống Challenger Deep hay leo Everest, 1 hay 2? | 2 cảnh: [C] biển sâu → [C] đỉnh Everest | 1 LẶN · 2 LEO |
| 13 | Theo dõi để mỗi ngày thêm 1 kỷ lục có thật! | [C] biển sâu tối lặp lại | — |

---

### 4. MẮT TO BẰNG QUẢ BÓNG? → AI ĐÃ NHÌN THẤY NÓ?

- **Slug / file:** `04-muc-khong-lo-mat-27-cm.mp4` · **Nhãn tập:** `KỶ LỤC & ĐỜI THẬT · #4`
- **T1:** `MẮT TO BẰNG QUẢ BÓNG?` · **T2:** `AI ĐÃ NHÌN THẤY NÓ?`
- **--highlight:** `27 cm|495 kg|móc xoay|100 năm`
- **--source:** `Nguồn: Bảo tàng Te Papa (New Zealand) · Schmidt Ocean Institute (2025)`
- **hook_type:** con-so-soc · **nhom:** dong-vat · **Giọng:** gemini:Puck-Nam · **BGM:** "Old MacDonald - The Green Orbs.mp3"
- **task_id:** `d75aee76-cf92-4325-9cb0-463c9a730cd9`
- **Cảnh mở 0–2s:** mực bơi trong nước tối, cận cảnh con mắt lớn (squid deep sea / Te Papa)
- **Độ khó cảnh quay:** KHÓ: không có clip mực khổng lồ còn sống tự do (clip 2025 thuộc Schmidt Ocean — không dùng). Cảnh mở dùng mực thường [MH]; cảnh chủ thể dùng ảnh tiêu bản Te Papa (Commons).
- **Kiểm chứng:** Móc xoay nằm trên 2 xúc tu dài (không phải 8 tay). Clip đầu tiên: 9/3/2025, ROV SuBastian, 600 m, con non ~30 cm.

**Kịch bản (đọc TTS nguyên văn):**

> Con mực này có con mắt rộng tới 27 cm, to cỡ quả bóng đá. Nhiều người nghĩ con vật có mắt to nhất phải là cá voi. Thật ra, đó là mực khổng lồ ở vùng biển quanh Nam Cực, loài có đôi mắt lớn nhất từng được biết đến. Năm 2007, ngư dân bắt được một con nặng 495 kg, hiện được lưu giữ ở bảo tàng Te Papa, New Zealand. Các nhà khoa học ước tính loài này có thể dài tới khoảng 7 mét. Trên 2 xúc tu dài của nó có hơn 20 chiếc móc xoay, quay được tới 360 độ để giữ chặt con mồi. Và đây là điều bất ngờ... gần 100 năm sau khi loài này được đặt tên, chưa ai từng quay được một con còn sống ngoài tự nhiên! Mãi đến tháng 3 năm 2025, một robot lặn mới ghi hình được một con non dài chỉ khoảng 30 cm, trong suốt như thủy tinh, ở độ sâu 600 mét. Bạn muốn gặp con mực này ngoài biển sâu hay trong bảo tàng, 1 hay 2? Theo dõi để mỗi ngày thêm 1 kỷ lục có thật!

| # | Lời đọc | Hình ảnh | Chữ |
|---|---|---|---|
| 1 | Con mực này có con mắt rộng tới 27 cm, to cỡ quả bóng đá. | 0–1,2s [C] "squid underwater" / "squid deep sea": mực bơi trong nước tối, cận mắt → 1,2s [C] quả bóng đá lăn (vật so sánh) | MẮT 27 CM |
| 2 | Nhiều người nghĩ con vật có mắt to nhất phải là cá voi. | [C] cá voi bơi ("whale underwater") | — |
| 3 | Thật ra, đó là mực khổng lồ ở vùng biển quanh Nam Cực, loài có đôi mắt lớn nhất từng được biết đến. | [C] biển băng Nam Cực ("antarctic ocean ice") | NAM CỰC |
| 4 | Năm 2007, ngư dân bắt được một con nặng 495 kg, hiện được lưu giữ ở bảo tàng Te Papa, New Zealand. | 2 cảnh: [W] `Colossal squid in Te Papa.jpg` (3024x4032, CC BY-SA 4.0) toàn thân → [W] `NZ070415 Colossal Squid 01.jpg` (CC BY-SA 3.0) cận | 495 KG |
| 5 | Các nhà khoa học ước tính loài này có thể dài tới khoảng 7 mét. | [C] biển sâu tối ("deep ocean dark") + thước/xe hơi để so sánh 7 m (tuỳ) | DÀI ~7 MÉT |
| 6 | Trên 2 xúc tu dài của nó có hơn 20 chiếc móc xoay, quay được tới 360 độ để giữ chặt con mồi. | [W] cắt cận xúc tu từ ảnh tiêu bản; không có thì [C][MH] "squid tentacles" | MÓC XOAY 360° |
| 7 | Và đây là điều bất ngờ... | [C] đáy biển tối, đèn rọi | — |
| 8 | gần 100 năm sau khi loài này được đặt tên, chưa ai từng quay được một con còn sống ngoài tự nhiên! | [C] camera dưới nước / thợ lặn soi đèn trong bóng tối ("underwater camera diver dark") | ~100 NĂM |
| 9 | Mãi đến tháng 3 năm 2025, một robot lặn mới ghi hình được một con non dài chỉ khoảng 30 cm, trong suốt như thủy tinh, ở độ sâu 600 mét. | [C][MH] mực con trong suốt ("transparent squid", "glass squid") — KHÔNG dùng clip Schmidt Ocean | 30 CM · 600 M |
| 10 | Bạn muốn gặp con mực này ngoài biển sâu hay trong bảo tàng, 1 hay 2? | 2 cảnh: [C] biển sâu → [W] ảnh bảo tàng Te Papa (khác vùng cắt) | 1 BIỂN SÂU · 2 BẢO TÀNG |
| 11 | Theo dõi để mỗi ngày thêm 1 kỷ lục có thật! | [C] mực bơi (cảnh mở, khác đoạn) | — |

---

### 5. BÔNG HOA NẶNG 11 KG? → NÓ MỌC RA TỪ ĐÂU?

- **Slug / file:** `05-hoa-rafflesia-nang-11-kg.mp4` · **Nhãn tập:** `KỶ LỤC & ĐỜI THẬT · #5`
- **T1:** `BÔNG HOA NẶNG 11 KG?` · **T2:** `NÓ MỌC RA TỪ ĐÂU?`
- **--highlight:** `Rafflesia|không có lá|1 tuần`
- **--source:** `Nguồn: Britannica · Scientific Reports (2021)`
- **hook_type:** con-so-soc · **nhom:** thien-nhien · **Giọng:** gemini:Puck-Bac · **BGM:** "Sad Eyed Waltz - Telecasted.mp3"
- **task_id:** `b4d6e39d-8dc4-4ea8-b4f9-69efdfeb2103`
- **Cảnh mở 0–2s:** bông hoa Rafflesia đỏ khổng lồ lấm tấm trắng giữa rừng mưa (ảnh thật Commons/Pexels)
- **Độ khó cảnh quay:** Trung bình: kiểm tra Pexels "rafflesia" trước; thiếu thì Commons `Rafflesia arnoldii` (ghi tác giả + giấy phép).
- **Kiểm chứng:** Không nhầm với hoa titan arum. Mô tả mùi trung tính ("thịt để lâu ngày").

**Kịch bản (đọc TTS nguyên văn):**

> Bông hoa lớn nhất thế giới rộng gần 1 mét, và nặng tới 11 kg. Nhiều người nghĩ một bông hoa to như vậy phải mọc trên một cái cây khổng lồ. Thật ra, hoa Rafflesia ở rừng mưa Indonesia không có lá, không có thân, cũng không có rễ. Nó sống như những sợi tơ nhỏ, ẩn bên trong thân một loài dây leo họ nho, và hút chất dinh dưỡng từ cây chủ. Chỉ khi ra hoa, nó mới lộ diện, trồi lên thành một nụ tròn giống bắp cải. Hoa có 5 cánh dày màu đỏ nâu, lấm tấm đốm trắng. Nó tỏa mùi như thịt để lâu ngày, để thu hút ruồi đến thụ phấn. Năm 2020, ở Tây Sumatra, người ta đo được một bông rộng tới 111 cm. Và đây là điều bất ngờ... nụ hoa cần nhiều tháng, có khi hơn 1 năm để lớn, nhưng chỉ nở khoảng 1 tuần rồi tàn! Vì vậy, gặp được một bông Rafflesia đang nở là điều cực kỳ may mắn. Bạn dám ngửi bông hoa này hay xin kiếu, 1 hay 2? Theo dõi để mỗi ngày thêm 1 kỷ lục có thật!

| # | Lời đọc | Hình ảnh | Chữ |
|---|---|---|---|
| 1 | Bông hoa lớn nhất thế giới rộng gần 1 mét, và nặng tới 11 kg. | 0–1,2s [C]/[P] "Rafflesia" hoa đỏ khổng lồ giữa rừng (thử Pexels video → Pexels ảnh → Commons `Rafflesia arnoldii`); 0–1,2s có thể mở bằng [C] drone rừng mưa rồi cắt vào ảnh hoa + Ken Burns 15% (`--ramp`) | RỘNG ~1 MÉT · 11 KG |
| 2 | Nhiều người nghĩ một bông hoa to như vậy phải mọc trên một cái cây khổng lồ. | [C] cây cổ thụ khổng lồ trong rừng | — |
| 3 | Thật ra, hoa Rafflesia ở rừng mưa Indonesia không có lá, không có thân, cũng không có rễ. | [C] drone rừng mưa nhiệt đới Indonesia/Sumatra ("rainforest aerial") | KHÔNG LÁ · KHÔNG RỄ |
| 4 | Nó sống như những sợi tơ nhỏ, ẩn bên trong thân một loài dây leo họ nho, và hút chất dinh dưỡng từ cây chủ. | [C] dây leo quấn thân cây trong rừng ("jungle vine liana") | SỐNG KÝ SINH |
| 5 | Chỉ khi ra hoa, nó mới lộ diện, trồi lên thành một nụ tròn giống bắp cải. | [W]/[P] nụ Rafflesia tròn; nếu không có thì [C] bắp cải (vật so sánh) | — |
| 6 | Hoa có 5 cánh dày màu đỏ nâu, lấm tấm đốm trắng. | [W]/[P] cận cánh hoa đỏ nâu đốm trắng (ảnh khác ảnh mở) | 5 CÁNH |
| 7 | Nó tỏa mùi như thịt để lâu ngày, để thu hút ruồi đến thụ phấn. | [C] ruồi đậu trên hoa/lá ("fly on flower macro") | — |
| 8 | Năm 2020, ở Tây Sumatra, người ta đo được một bông rộng tới 111 cm. | [W]/[P] bông Rafflesia thứ 3, có người/vật làm thước (nếu có) | 111 CM |
| 9 | Và đây là điều bất ngờ... | [C] timelapse hoa nở ("flower blooming timelapse") | — |
| 10 | nụ hoa cần nhiều tháng, có khi hơn 1 năm để lớn, nhưng chỉ nở khoảng 1 tuần rồi tàn! | [C] timelapse hoa tàn/héo ("flower wilting timelapse") | NỞ CHỈ ~1 TUẦN |
| 11 | Vì vậy, gặp được một bông Rafflesia đang nở là điều cực kỳ may mắn. | [C] người đi trong rừng mưa, ánh nắng xuyên tán | — |
| 12 | Bạn dám ngửi bông hoa này hay xin kiếu, 1 hay 2? | [W]/[P] ảnh Rafflesia đẹp nhất (khác cảnh liền trước) | 1 DÁM · 2 XIN KIẾU |
| 13 | Theo dõi để mỗi ngày thêm 1 kỷ lục có thật! | [C] drone rừng mưa | — |

---

### 6. CÁ DORY NGOÀI ĐỜI THẬT? → NÓ GIẤU THỨ GÌ Ở ĐUÔI?

- **Slug / file:** `06-ca-dory-ngoai-doi-that.mp4` · **Nhãn tập:** `KỶ LỤC & ĐỜI THẬT · #6`
- **T1:** `CÁ DORY NGOÀI ĐỜI THẬT?` · **T2:** `NÓ GIẤU THỨ GÌ Ở ĐUÔI?`
- **--highlight:** `bắt từ rạn san hô|6 năm|dao mổ`
- **--source:** `Nguồn: Đại học Florida (2016) · Veríssimo et al., Ambio (2019)`
- **hook_type:** con-so-soc · **nhom:** dong-vat · **Giọng:** gemini:Charon-Nam · **BGM:** "Snack Time - The Green Orbs.mp3"
- **task_id:** chưa có (tạo ở B1)
- **Cảnh mở 0–2s:** đàn cá đuôi gai xanh (blue tang) bơi lượn giữa rạn san hô rực rỡ
- **Độ khó cảnh quay:** Dễ: nhiều clip cá đuôi gai xanh. Tuyệt đối không dùng hình phim Đi tìm Nemo/Dory.
- **Kiểm chứng:** Không nói phim làm tăng nhu cầu (Ambio 2019 bác bỏ). Không khẳng định gai đuôi có độc.

**Kịch bản (đọc TTS nguyên văn):**

> Phải mất 6 năm, các nhà khoa học mới nuôi sinh sản được những chú cá Dory đầu tiên. Nhiều người nghĩ cá Dory trong bể kính cũng được nuôi từ trứng như cá vàng. Ngoài đời, Dory là cá đuôi gai xanh, sống ở các rạn san hô Thái Bình Dương và Ấn Độ Dương. Trước năm 2016, mọi con cá trong bể cảnh đều bị bắt từ rạn san hô ngoài tự nhiên. Riêng nước Mỹ mỗi năm nhập khoảng 100.000 đến 150.000 con. Tháng 7 năm 2016, phòng thí nghiệm của Đại học Florida công bố đã nuôi được 27 chú cá con từ trứng. Và đây là điều bất ngờ... ở 2 bên gốc đuôi, Dory giấu một chiếc gai sắc như dao mổ, có thể gập vào khe như con dao gấp! Vì vậy họ cá này còn được gọi là cá bác sĩ phẫu thuật. Còn nỗi lo phim Đi tìm Dory khiến cá bị bắt nhiều hơn, một nghiên cứu năm 2019 không thấy lượng nhập khẩu tăng. Bạn thích Nemo hay Dory hơn, 1 hay 2? Theo dõi để mỗi ngày thêm 1 kỷ lục có thật!

| # | Lời đọc | Hình ảnh | Chữ |
|---|---|---|---|
| 1 | Phải mất 6 năm, các nhà khoa học mới nuôi sinh sản được những chú cá Dory đầu tiên. | 0–1,5s [C] "blue tang fish coral reef": đàn cá đuôi gai xanh bơi lượn giữa san hô rực rỡ | 6 NĂM |
| 2 | Nhiều người nghĩ cá Dory trong bể kính cũng được nuôi từ trứng như cá vàng. | [C] bể cá cảnh trong nhà có cá vàng ("aquarium goldfish") | — |
| 3 | Ngoài đời, Dory là cá đuôi gai xanh, sống ở các rạn san hô Thái Bình Dương và Ấn Độ Dương. | [C] cá đuôi gai xanh cận cảnh + rạn san hô Thái Bình Dương | CÁ ĐUÔI GAI XANH |
| 4 | Trước năm 2016, mọi con cá trong bể cảnh đều bị bắt từ rạn san hô ngoài tự nhiên. | [C] thợ lặn trên rạn san hô / lưới (tránh cảnh bắt cá thô bạo) | BẮT TỪ RẠN SAN HÔ |
| 5 | Riêng nước Mỹ mỗi năm nhập khoảng 100.000 đến 150.000 con. | [C] nhiều bể cá cảnh xếp hàng ở cửa hàng (không logo) | 100.000–150.000 CON/NĂM |
| 6 | Tháng 7 năm 2016, phòng thí nghiệm của Đại học Florida công bố đã nuôi được 27 chú cá con từ trứng. | [C] phòng thí nghiệm, kính hiển vi, ống nghiệm ("marine lab", "fish larvae microscope") | 27 CÁ CON |
| 7 | Và đây là điều bất ngờ... | [C] cá đuôi gai xanh bơi ngang, thấy rõ gốc đuôi | — |
| 8 | ở 2 bên gốc đuôi, Dory giấu một chiếc gai sắc như dao mổ, có thể gập vào khe như con dao gấp! | [C] cận gốc đuôi cá ("surgeonfish tail close up") + [C][MH] dao mổ y tế "scalpel" | GAI NHƯ DAO MỔ |
| 9 | Vì vậy họ cá này còn được gọi là cá bác sĩ phẫu thuật. | [C] cá đuôi gai/cá bác sĩ loài khác ("surgeonfish") | CÁ BÁC SĨ PHẪU THUẬT |
| 10 | Còn nỗi lo phim Đi tìm Dory khiến cá bị bắt nhiều hơn, một nghiên cứu năm 2019 không thấy lượng nhập khẩu tăng. | [C] rạn san hô khoẻ, đàn cá tự nhiên — KHÔNG khung hình phim | KHÔNG TĂNG |
| 11 | Bạn thích Nemo hay Dory hơn, 1 hay 2? | 2 cảnh: [C] cá hề trong hải quỳ ("clownfish anemone") → [C] cá đuôi gai xanh | 1 NEMO · 2 DORY |
| 12 | Theo dõi để mỗi ngày thêm 1 kỷ lục có thật! | [C] đàn cá đuôi gai xanh (cảnh mở, khác đoạn) | — |

---

### 7. SÓC RĂNG KIẾM CÓ THẬT? → NHƯNG NÓ CÓ PHẢI LÀ SÓC?

- **Slug / file:** `07-soc-rang-kiem-scrat-co-that.mp4` · **Nhãn tập:** `KỶ LỤC & ĐỜI THẬT · #7`
- **T1:** `SÓC RĂNG KIẾM CÓ THẬT?` · **T2:** `NHƯNG NÓ CÓ PHẢI LÀ SÓC?`
- **--highlight:** `Cronopio|răng nanh|không phải sóc`
- **--source:** `Nguồn: Rougier et al., Nature (2011) · National Geographic`
- **hook_type:** pha-vo-truc-giac · **nhom:** dong-vat · **Giọng:** gemini:Charon-Bac · **BGM:** "Brain Trust - Wayne Jones.mp3"
- **task_id:** chưa có (tạo ở B1)
- **Cảnh mở 0–2s:** sóc ôm hạt dẻ cận cảnh, gặm liên tục (squirrel nut close-up)
- **Độ khó cảnh quay:** KHÓ: không dùng hình Scrat. Cronopio chỉ có ảnh mô hình phục dựng trên Commons (xem trước). Sóc thật cho các câu nói về Scrat.
- **Kiểm chứng:** 94 triệu năm theo công bố gốc 2011 (nghiên cứu 2026 đề xuất ~111 triệu năm). Không nói "đặt tên theo Scrat" hay "Blue Sky phản hồi".

**Kịch bản (đọc TTS nguyên văn):**

> Chú sóc răng kiếm trong Kỷ Băng Hà có một bản sao ngoài đời, sống khoảng 94 triệu năm trước. Nhiều người nghĩ Scrat chỉ là nhân vật hoạt hình được vẽ cho vui. Năm 2002, Scrat xuất hiện lần đầu, ôm khư khư hạt dẻ với đôi răng nanh dài ngoằng. Năm 2011, các nhà khoa học ở Argentina công bố trên tạp chí Nature hóa thạch của một sinh vật tên Cronopio. Nó nhỏ cỡ con chuột, mõm dài, và có đôi răng nanh rất dài so với cái đầu bé xíu. Nó sống cùng thời với khủng long và ăn côn trùng. Nhà cổ sinh vật học dẫn đầu nhóm nghiên cứu kể: khi xem phim, chúng tôi thấy con sóc thật vô lý, rồi chúng tôi lại tìm thấy một sinh vật giống hệt nó. Và đây là điều bất ngờ... Cronopio hoàn toàn không phải sóc! Nó thuộc một nhóm thú cổ đã tuyệt chủng, chẳng có họ hàng gần với loài gặm nhấm nào. Phim hoạt hình đi trước khoa học tận 9 năm. Scrat đã từng giữ được hạt dẻ hay chưa? Theo dõi để mỗi ngày thêm 1 kỷ lục có thật!

| # | Lời đọc | Hình ảnh | Chữ |
|---|---|---|---|
| 1 | Chú sóc răng kiếm trong Kỷ Băng Hà có một bản sao ngoài đời, sống khoảng 94 triệu năm trước. | 0–1,2s [C] "squirrel acorn close up" sóc thật ôm hạt dẻ gặm lia lịa (TUYỆT ĐỐI không dùng hình Scrat) → [W] `CRONOPIO ENSAMBLE.jpg` (6048x4024, CC BY-SA 4.0 — xem trước) + Ken Burns | 94 TRIỆU NĂM |
| 2 | Nhiều người nghĩ Scrat chỉ là nhân vật hoạt hình được vẽ cho vui. | [C] sóc nhảy trên cành / sóc ngồi gặm | — |
| 3 | Năm 2002, Scrat xuất hiện lần đầu, ôm khư khư hạt dẻ với đôi răng nanh dài ngoằng. | [C] sóc ôm hạt dẻ (khác clip) — lời nói "Scrat", hình là sóc thật | 2002 |
| 4 | Năm 2011, các nhà khoa học ở Argentina công bố trên tạp chí Nature hóa thạch của một sinh vật tên Cronopio. | 2 cảnh: [C] sa mạc Patagonia/Argentina ("patagonia desert") → [C] nhà cổ sinh vật học chải hoá thạch ("paleontologist brushing fossil") | 2011 · NATURE |
| 5 | Nó nhỏ cỡ con chuột, mõm dài, và có đôi răng nanh rất dài so với cái đầu bé xíu. | 2 cảnh: [P] "shrew close up" (nhỏ cỡ con chuột) → [W] Cronopio cắt cận đầu + răng nanh | RĂNG NANH DÀI |
| 6 | Nó sống cùng thời với khủng long và ăn côn trùng. | [C] côn trùng/ khủng long mô hình ("dinosaur model", "beetle macro") | CÙNG THỜI KHỦNG LONG |
| 7 | Nhà cổ sinh vật học dẫn đầu nhóm nghiên cứu kể: khi xem phim, chúng tôi thấy con sóc thật vô lý, rồi chúng tôi lại tìm thấy một sinh vật giống hệt nó. | [C] hộp sọ hoá thạch trên bàn, tay cầm hoá thạch ("fossil skull") | — |
| 8 | Và đây là điều bất ngờ... | [C] sóc ngừng gặm, quay đầu nhìn (khoảnh khắc ngạc nhiên) | — |
| 9 | Cronopio hoàn toàn không phải sóc! | [W] Cronopio toàn thân (vùng cắt khác cảnh trước, không đặt liền nhau) | KHÔNG PHẢI SÓC! |
| 10 | Nó thuộc một nhóm thú cổ đã tuyệt chủng, chẳng có họ hàng gần với loài gặm nhấm nào. | [C] bảo tàng hoá thạch / bộ xương động vật cổ | THÚ CỔ ĐÃ TUYỆT CHỦNG |
| 11 | Phim hoạt hình đi trước khoa học tận 9 năm. | [C] lịch lật nhanh / đồng hồ quay (thời gian trôi) | ĐI TRƯỚC 9 NĂM |
| 12 | Scrat đã từng giữ được hạt dẻ hay chưa? | [C] sóc mất hạt dẻ/ hạt dẻ rơi ("squirrel dropping nut" — có thì dùng) | CÓ · CHƯA |
| 13 | Theo dõi để mỗi ngày thêm 1 kỷ lục có thật! | [C] sóc ôm hạt dẻ (cảnh mở, khác đoạn) | — |

---

### 8. PUMBAA NGOÀI ĐỜI THẬT? → AI MỚI LÀ TIMON THẬT?

- **Slug / file:** `08-pumbaa-lon-buou-ngoai-doi.mp4` · **Nhãn tập:** `KỶ LỤC & ĐỜI THẬT · #8`
- **T1:** `PUMBAA NGOÀI ĐỜI THẬT?` · **T2:** `AI MỚI LÀ TIMON THẬT?`
- **--highlight:** `48 km/giờ|quỳ gối|cầy mangut vằn`
- **--source:** `Nguồn: WCS (2016) · IUCN Suiform Soundings`
- **hook_type:** loi-hua-canh · **nhom:** dong-vat · **Giọng:** gemini:Puck-Nam · **BGM:** "Dove Love - Quincas Moreira.mp3"
- **task_id:** chưa có (tạo ở B1)
- **Cảnh mở 0–2s:** lợn bướu chạy nhanh trên đồng cỏ châu Phi, đuôi dựng thẳng (warthog running)
- **Độ khó cảnh quay:** Dễ: nhiều clip lợn bướu, meerkat, mangut. Không dùng hình Vua Sư Tử.
- **Kiểm chứng:** 48 km/giờ là lợn bướu thường (55 km/giờ là lợn bướu sa mạc). Usain Bolt đỉnh ~44,7 km/giờ.

**Kịch bản (đọc TTS nguyên văn):**

> Lợn bướu ngoài đời thật chạy được tới 48 km/giờ, nhanh hơn cả Usain Bolt. Nhiều người nghĩ Pumbaa trong Vua Sư Tử chỉ là chú lợn chậm chạp, lười biếng. Thật ra, khi bỏ chạy, lợn bướu dựng thẳng đuôi lên trời như một cây ăng-ten. Để gặm những ngọn cỏ ngắn trên đồng cỏ châu Phi, nó quỳ gối xuống, trên cổ tay có lớp chai dày như miếng đệm. Khi chui vào hang, nó đi lùi vào trong, để cặp nanh luôn hướng ra ngoài. Ngày nắng nóng, nó lăn trong bùn để làm mát và tránh côn trùng. Và đây là điều bất ngờ... bộ đôi Timon và Pumbaa ngoài đời có thật! Ở vườn quốc gia Queen Elizabeth, Uganda, những chú cầy mangut vằn trèo lên người lợn bướu để bắt ve. Lợn bướu còn nằm xuống và nhấc chân lên cho chúng làm việc. Chỉ khác là Timon ngoài đời không phải chồn đất meerkat, mà là cầy mangut vằn. Hakuna Matata, không lo âu, là có thật. Bạn thích Timon hay Pumbaa hơn, 1 hay 2? Theo dõi để mỗi ngày thêm 1 kỷ lục có thật!

| # | Lời đọc | Hình ảnh | Chữ |
|---|---|---|---|
| 1 | Lợn bướu ngoài đời thật chạy được tới 48 km/giờ, nhanh hơn cả Usain Bolt. | 0–1,2s [C] "warthog running" lợn bướu chạy trên đồng cỏ, đuôi dựng → 1,2s [C] người chạy nước rút trên đường đua (KHÔNG ảnh Usain Bolt) | 48 KM/GIỜ |
| 2 | Nhiều người nghĩ Pumbaa trong Vua Sư Tử chỉ là chú lợn chậm chạp, lười biếng. | [C] lợn bướu nằm/ đứng ì (đối lập) | — |
| 3 | Thật ra, khi bỏ chạy, lợn bướu dựng thẳng đuôi lên trời như một cây ăng-ten. | [C] lợn bướu chạy, thấy rõ đuôi dựng thẳng | ĐUÔI NHƯ ĂNG-TEN |
| 4 | Để gặm những ngọn cỏ ngắn trên đồng cỏ châu Phi, nó quỳ gối xuống, trên cổ tay có lớp chai dày như miếng đệm. | [C] "warthog kneeling grazing" lợn bướu quỳ gối gặm cỏ | QUỲ GỐI ĂN CỎ |
| 5 | Khi chui vào hang, nó đi lùi vào trong, để cặp nanh luôn hướng ra ngoài. | [C] lợn bướu ở miệng hang / hang đất ("warthog burrow"); không có thì cận nanh | ĐI LÙI VÀO HANG |
| 6 | Ngày nắng nóng, nó lăn trong bùn để làm mát và tránh côn trùng. | [C] lợn bướu lăn bùn ("warthog mud") | — |
| 7 | Và đây là điều bất ngờ... | [C] đồng cỏ châu Phi lúc hoàng hôn ("african savanna sunset") | — |
| 8 | bộ đôi Timon và Pumbaa ngoài đời có thật! | [C] cầy mangut vằn ("banded mongoose") — KHÔNG hình hoạt hình | CÓ THẬT! |
| 9 | Ở vườn quốc gia Queen Elizabeth, Uganda, những chú cầy mangut vằn trèo lên người lợn bướu để bắt ve. | [C] drone vườn quốc gia Uganda / xavan; nếu có [C][P] mangut trên lưng lợn bướu thì dùng | QUEEN ELIZABETH, UGANDA |
| 10 | Lợn bướu còn nằm xuống và nhấc chân lên cho chúng làm việc. | [C] lợn bướu nằm nghiêng nghỉ ("warthog lying") | — |
| 11 | Chỉ khác là Timon ngoài đời không phải chồn đất meerkat, mà là cầy mangut vằn. | 2 cảnh: [C] chồn đất meerkat đứng canh → [C] cầy mangut vằn | MEERKAT ✗ · MANGUT ✓ |
| 12 | Hakuna Matata, không lo âu, là có thật. | [C] lợn bướu thong thả gặm cỏ | HAKUNA MATATA |
| 13 | Bạn thích Timon hay Pumbaa hơn, 1 hay 2? | 2 cảnh: [C] mangut → [C] lợn bướu | 1 TIMON · 2 PUMBAA |
| 14 | Theo dõi để mỗi ngày thêm 1 kỷ lục có thật! | [C] lợn bướu chạy (cảnh mở, khác đoạn) | — |

---

### 9. VUA JULIEN NGOÀI ĐỜI? → CON ĐỰC ĐẤU NHAU BẰNG GÌ?

- **Slug / file:** `09-vua-julien-ngoai-doi-la-nu-hoang.mp4` · **Nhãn tập:** `KỶ LỤC & ĐỜI THẬT · #9`
- **T1:** `VUA JULIEN NGOÀI ĐỜI?` · **T2:** `CON ĐỰC ĐẤU NHAU BẰNG GÌ?`
- **--highlight:** `con cái|đấu mùi|nguy cấp`
- **--source:** `Nguồn: Duke Lemur Center · LaFleur et al. (2017) · IUCN`
- **hook_type:** pha-vo-truc-giac · **nhom:** dong-vat · **Giọng:** gemini:Puck-Bac · **BGM:** "Fun in the Sun - Chris Haugen.mp3"
- **task_id:** chưa có (tạo ở B1)
- **Cảnh mở 0–2s:** vượn cáo đuôi vòng nhảy/ ngồi dang tay phơi nắng (ring-tailed lemur)
- **Độ khó cảnh quay:** Dễ: nhiều clip vượn cáo đuôi vòng. Không dùng hình Madagascar (phim).
- **Kiểm chứng:** Ước tính ~2.000-2.400 con (2016-2017) bị chỉ trích về phương pháp → kịch bản ghi "còn tranh cãi".

**Kịch bản (đọc TTS nguyên văn):**

> Vua Julien trong phim Madagascar, ngoài đời thật không bao giờ được làm vua. Nhiều người nghĩ đàn vượn cáo do con đực to khỏe nhất cầm đầu. Thật ra, ở loài vượn cáo đuôi vòng, mọi con cái trưởng thành đều đứng trên mọi con đực. Con cái đầu đàn dẫn cả nhóm đi kiếm ăn, và sẵn sàng đẩy con đực ra để giành phần ngon nhất. Mỗi đàn có từ 6 đến 30 con, trung bình khoảng 17 con, đông nhất trong các loài vượn cáo. Mỗi sáng, chúng ngồi thẳng lưng, dang tay phơi bụng ra nắng như đang tập yoga. Và đây là điều bất ngờ... khi tranh giành, con đực không đánh nhau, mà đấu mùi! Chúng quệt mùi từ tuyến ở cổ tay lên chiếc đuôi, rồi vẫy về phía đối thủ. Một nghiên cứu năm 2017 ước tính ngoài tự nhiên chỉ còn khoảng 2.000 con, dù con số này còn tranh cãi. Loài này hiện đang nguy cấp. Bạn thích vua Julien trong phim hay nữ hoàng ngoài đời hơn, 1 hay 2? Theo dõi để mỗi ngày thêm 1 kỷ lục có thật!

| # | Lời đọc | Hình ảnh | Chữ |
|---|---|---|---|
| 1 | Vua Julien trong phim Madagascar, ngoài đời thật không bao giờ được làm vua. | 0–1,5s [C] "ring tailed lemur" vượn cáo đuôi vòng nhảy/ đứng dang tay, đuôi sọc rõ | KHÔNG BAO GIỜ LÀM VUA |
| 2 | Nhiều người nghĩ đàn vượn cáo do con đực to khỏe nhất cầm đầu. | [C] con đực to/ đàn khỉ (vượn cáo đực ngồi cao) | — |
| 3 | Thật ra, ở loài vượn cáo đuôi vòng, mọi con cái trưởng thành đều đứng trên mọi con đực. | [C] đàn vượn cáo đuôi vòng ngồi cùng nhau | CON CÁI ĐỨNG ĐẦU |
| 4 | Con cái đầu đàn dẫn cả nhóm đi kiếm ăn, và sẵn sàng đẩy con đực ra để giành phần ngon nhất. | [C] vượn cáo ăn trái cây, giành đồ ăn ("lemur eating fruit") | — |
| 5 | Mỗi đàn có từ 6 đến 30 con, trung bình khoảng 17 con, đông nhất trong các loài vượn cáo. | [C] đàn vượn cáo đông đúc đi trên mặt đất, đuôi dựng | 6–30 CON |
| 6 | Mỗi sáng, chúng ngồi thẳng lưng, dang tay phơi bụng ra nắng như đang tập yoga. | [C] "lemur sunbathing" ngồi thẳng lưng dang tay phơi nắng | TẬP YOGA? |
| 7 | Và đây là điều bất ngờ... | [C] vượn cáo nhìn thẳng ống kính | — |
| 8 | khi tranh giành, con đực không đánh nhau, mà đấu mùi! | [C] 2 con đối mặt nhau (căng thẳng, không cảnh tấn công) | ĐẤU MÙI! |
| 9 | Chúng quệt mùi từ tuyến ở cổ tay lên chiếc đuôi, rồi vẫy về phía đối thủ. | [C] cận cổ tay/ đuôi vượn cáo, đuôi vẫy ("lemur tail") | — |
| 10 | Một nghiên cứu năm 2017 ước tính ngoài tự nhiên chỉ còn khoảng 2.000 con, dù con số này còn tranh cãi. | [C] drone rừng Madagascar / rừng khô có cây bao báp ("baobab madagascar") | ~2.000 CON |
| 11 | Loài này hiện đang nguy cấp. | [C] vượn cáo mẹ ôm con | NGUY CẤP |
| 12 | Bạn thích vua Julien trong phim hay nữ hoàng ngoài đời hơn, 1 hay 2? | 2 cảnh: [C] vượn cáo đực → [C] vượn cáo cái dẫn đàn | 1 VUA · 2 NỮ HOÀNG |
| 13 | Theo dõi để mỗi ngày thêm 1 kỷ lục có thật! | [C] vượn cáo đuôi vòng (cảnh mở, khác đoạn) | — |

---

### 10. MA MÚT SỐNG SAU KIM TỰ THÁP? → CHÚNG BIẾN MẤT VÌ ĐÂU?

- **Slug / file:** `10-voi-ma-mut-song-sau-kim-tu-thap.mp4` · **Nhãn tập:** `KỶ LỤC & ĐỜI THẬT · #10`
- **T1:** `MA MÚT SỐNG SAU KIM TỰ THÁP?` · **T2:** `CHÚNG BIẾN MẤT VÌ ĐÂU?`
- **--highlight:** `đảo Wrangel|8 con|bí ẩn`
- **--source:** `Nguồn: Dehasque et al., Cell (2024)`
- **hook_type:** con-so-soc · **nhom:** dong-vat · **Giọng:** gemini:Charon-Nam · **BGM:** "Girasol - Quincas Moreira.mp3"
- **task_id:** chưa có (tạo ở B1)
- **Cảnh mở 0–2s:** drone bay quanh kim tự tháp Giza, chuyển sang băng tuyết vùng cực
- **Độ khó cảnh quay:** KHÓ: ma mút chỉ có ảnh mô hình (Commons, Nationalmuseum 12000x9000, cắt 5-6 cảnh). Kim tự tháp Giza có nhiều clip.
- **Kiểm chứng:** Kim tự tháp Giza xong ~2560 TCN; ma mút Wrangel còn đến ~2000 TCN → "khoảng 500 năm". Nguyên nhân biến mất chưa rõ (Cell 2024).

**Kịch bản (đọc TTS nguyên văn):**

> Voi ma mút vẫn còn sống khoảng 500 năm sau khi Kim tự tháp Giza được xây xong. Nhiều người nghĩ voi ma mút như Manny trong Kỷ Băng Hà đã biến mất cùng thời băng giá. Thật ra, khoảng 10.000 năm trước, nước biển dâng lên cô lập đảo Wrangel ở Bắc Băng Dương. Một nhóm ma mút nhỏ, không quá 8 con, bị mắc kẹt ở đó. Chỉ sau khoảng 20 thế hệ, đàn đã tăng lên 200 đến 300 con, và sống yên ổn suốt khoảng 6.000 năm. Năm 2024, các nhà khoa học giải mã bộ gen của 21 con ma mút. Đàn trên đảo bị cận huyết, mang nhiều gen có hại, nhưng đó không phải lý do khiến chúng biến mất. Và đây là điều bất ngờ... khoảng 4.000 năm trước, cả đàn đột ngột biến mất, và đến nay vẫn là một bí ẩn! Khi loài người đã xây kim tự tháp, ma mút vẫn còn đi lại trên băng tuyết. Bạn đoán ma mút biến mất vì dịch bệnh hay vì thời tiết, 1 hay 2? Theo dõi để mỗi ngày thêm 1 kỷ lục có thật!

| # | Lời đọc | Hình ảnh | Chữ |
|---|---|---|---|
| 1 | Voi ma mút vẫn còn sống khoảng 500 năm sau khi Kim tự tháp Giza được xây xong. | 0–1,2s [C] "giza pyramids drone" bay quanh kim tự tháp → 1,2s [W] mô hình ma mút Nationalmuseum (12000x9000, CC BY 3.0) toàn thân + Ken Burns | SAU KIM TỰ THÁP 500 NĂM |
| 2 | Nhiều người nghĩ voi ma mút như Manny trong Kỷ Băng Hà đã biến mất cùng thời băng giá. | [C] băng tuyết vùng cực, bão tuyết ("ice age snow storm") — KHÔNG hình Manny/phim | — |
| 3 | Thật ra, khoảng 10.000 năm trước, nước biển dâng lên cô lập đảo Wrangel ở Bắc Băng Dương. | 2 cảnh: [C] băng trôi Bắc Cực ("arctic sea ice") → [W] `Wrangel Island 751 pan crop 15 (33073386330).jpg` (CC BY 2.0) | ĐẢO WRANGEL |
| 4 | Một nhóm ma mút nhỏ, không quá 8 con, bị mắc kẹt ở đó. | [W] ma mút cắt cận đầu + ngà (không lộ khách tham quan/biển chữ) | KHÔNG QUÁ 8 CON |
| 5 | Chỉ sau khoảng 20 thế hệ, đàn đã tăng lên 200 đến 300 con, và sống yên ổn suốt khoảng 6.000 năm. | [C][MH] đàn voi đi thành hàng ("elephant herd walking") — ghi minh hoạ | 200–300 CON |
| 6 | Năm 2024, các nhà khoa học giải mã bộ gen của 21 con ma mút. | [C] phòng thí nghiệm ADN, pipet, chuỗi ADN ("dna lab") | 21 BỘ GEN |
| 7 | Đàn trên đảo bị cận huyết, mang nhiều gen có hại, nhưng đó không phải lý do khiến chúng biến mất. | [W] ma mút cắt cận lông/chân (vùng khác) hoặc [P] "mammoth skeleton museum" | CẬN HUYẾT |
| 8 | Và đây là điều bất ngờ... | [C] gió tuyết thổi qua đồng băng trống | — |
| 9 | khoảng 4.000 năm trước, cả đàn đột ngột biến mất, và đến nay vẫn là một bí ẩn! | [W] đảo Wrangel (vùng cắt khác) / tuyết trắng trống trải | ~4.000 NĂM TRƯỚC · BÍ ẨN |
| 10 | Khi loài người đã xây kim tự tháp, ma mút vẫn còn đi lại trên băng tuyết. | 2 cảnh: [C] kim tự tháp Giza (khác clip mở) → [W] ma mút toàn thân (ảnh khác) | — |
| 11 | Bạn đoán ma mút biến mất vì dịch bệnh hay vì thời tiết, 1 hay 2? | [C] virus/ kính hiển vi (dịch bệnh) → [C] bão tuyết (thời tiết) | 1 DỊCH BỆNH · 2 THỜI TIẾT |
| 12 | Theo dõi để mỗi ngày thêm 1 kỷ lục có thật! | [C] kim tự tháp lúc hoàng hôn | — |

---

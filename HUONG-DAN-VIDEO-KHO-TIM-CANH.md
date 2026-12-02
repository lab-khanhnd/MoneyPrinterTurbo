# Hướng dẫn làm video khó tìm cảnh quay

Soạn ngày 2026-11-26 cho 3 series chờ duyệt (`viet-nam-ky-thu`, `ngo-nhan-thu-cung`, `ky-luc-doi-that`).
Bổ sung cho CLAUDE.md quy tắc 6 (chọn cảnh tay theo từng câu) và quy tắc 7 (dùng ảnh tĩnh khi không có clip).
Mọi kết luận "có / không có" bên dưới đã được thử tìm thật trên Pexels và Wikimedia Commons ngày 26/11.

---

## 1. Thứ tự ưu tiên nguồn hình cho mỗi câu thoại

| Bậc | Nguồn | Khi nào dùng | Ghi nguồn |
|---|---|---|---|
| 1 | **Clip Pexels đúng chủ thể** | Luôn thử trước | Không bắt buộc |
| 2 | **Ảnh Pexels đúng chủ thể** | Không có clip đúng | "Ảnh minh hoạ: Pexels" |
| 3 | **Ảnh Wikimedia Commons đúng chủ thể** (PD, CC0, CC BY, CC BY-SA) | Cần ảnh *thật* của đúng con vật/hiện vật | Tác giả + giấy phép, ghi trong mô tả video |
| 4 | **Clip bối cảnh** (nơi sống, hành động, vật so sánh) | Câu thoại không nhắc trực tiếp tên chủ thể | Không cần |
| 5 | **Minh hoạ gần đúng** (loài cùng họ, mô hình bảo tàng) | Bậc 1-3 đều không có | Ghi "minh hoạ" và báo người dùng |

**Không bao giờ dùng:**
- Khung hình từ phim, hoạt hình hoặc trailer (King Kong, Kỷ Băng Hà, Vua Sư Tử, Madagascar, Đi tìm Dory...). Content ID sẽ claim ngay, kể cả 1 giây.
- Ảnh trên báo hoặc trang du lịch, ảnh có watermark, ảnh không rõ giấy phép.
- Clip hoặc ảnh của Schmidt Ocean, BBC, National Geographic... trừ khi trang gốc ghi rõ giấy phép cho phép dùng lại.
- Ảnh tạo bằng AI mà để người xem hiểu là ảnh thật.
- Ảnh có người nhận diện được mà lời thoại gắn tên người khác. Ví dụ không lấy một ông cụ bất kỳ rồi để người xem hiểu đó là anh Hồ Khanh.

---

## 2. Bảy kỹ thuật lấp chỗ trống

1. **Chỉ chiếu chủ thể ở câu nhắc tên nó.** Một video 45 giây có khoảng 18-22 cảnh, nhưng thường chỉ 5-7 cảnh *bắt buộc* phải thấy đúng con vật. Các câu còn lại dùng bối cảnh: nơi sống, nhà khoa học, phòng thí nghiệm, vật so sánh (quả bóng, toà nhà), bản đồ.
2. **Một ảnh lớn cho ra 2-3 cảnh.** Ảnh rất to, ví dụ mô hình ma mút 12000x9000, có thể cắt thành toàn thân, đầu và ngà, lông.
   - Dùng lệnh `crop` (mục 3) để cắt.
   - Không đặt 2 vùng cắt của cùng một ảnh liền nhau; xen 1 cảnh khác vào giữa.
3. **Vật so sánh "nói gì thấy nấy"** (quy tắc 6). Ví dụ:
   - "To cỡ quả bóng đá" → clip quả bóng đá.
   - "Gấp rưỡi Landmark 81" → flycam Landmark 81.
   - "Nhanh hơn Usain Bolt" → clip người chạy nước rút. Không dùng ảnh Bolt.
   Những cảnh này luôn dễ tìm và làm người xem hiểu con số ngay.
4. **Cảnh 0-2 giây phải động.** Nếu chủ thể chỉ có ảnh tĩnh, có 2 cách:
   - (a) Mở bằng clip bối cảnh mạnh trong 0-1,2 giây, ví dụ flycam Sơn Trà, rồi cắt vào ảnh chủ thể kèm whoosh.
   - (b) Dựng với `build_storyboard.py --ramp` để ảnh có Ken Burns 15%, rồi dùng `finalize_with_title.py --bassdrop --hook-fx x,y`. Hiệu ứng chỉnh màu và vòng tròn đỏ ở 3 giây đầu sẽ bù cho việc ảnh đứng yên.
5. **Ảnh ngang phải đủ cao.** Khung dọc cắt một dải 9:16 từ ảnh. Ảnh muốn nét thì **cao ≥ 1920 px và rộng ≥ 1080 px**.
   - Ảnh ngang 4000x2252 chỉ cho dải dọc rộng 1267 px: vẫn dùng được.
   - Ảnh 1800x1350 thì bị mờ, không dùng.
   - Dùng `crop_x` trong storyboard để đặt chủ thể vào giữa dải.
6. **Đọc tên file và bảng ảnh trước khi chọn.** Ví dụ: ảnh số 0 khi tìm "Pygathrix nemaeus Son Tra" trên Commons thực ra là *con lai khỉ vàng × voọc*. Kết quả tìm "douc langur" trên Pexels clip lại toàn là voọc xám Ấn Độ, sai loài.
7. **Dòng nguồn trên màn hình phải trung thực.**
   - Có ảnh minh hoạ: thêm "Ảnh minh hoạ" vào `--source`, ví dụ `--source "Nguồn: Seimon et al. (2024) · Ảnh: Wikimedia Commons, Pexels (minh hoạ)"`.
   - Ghi tên đầy đủ tác giả và giấy phép từng ảnh Commons vào phần mô tả trong `<series>-tieu-de.md`.

---

## 3. Công cụ tìm ảnh tĩnh (mới, 26/11)

`.claude/skills/tao-series-dong-vat/scripts/image_search_sheets.py`. Chạy từ thư mục gốc dự án bằng `.venv/bin/python -I`.

```bash
S=.claude/skills/tao-series-dong-vat/scripts/image_search_sheets.py
C=storage/tasks/<task_id>/cand          # thư mục ứng viên của video

# 1) Tìm: tạo contact sheet 12 ảnh có đánh số, nhãn "số  WxH  giấy phép", thanh ĐỎ = ảnh quá nhỏ cho khung dọc
.venv/bin/python -I $S search $C commons "Pygathrix nemaeus Son Tra" "Mammuthus primigenius reconstruction"
.venv/bin/python -I $S search $C pexels "red shanked douc" "softshell turtle"

# 2) Xem $C/img_<nguồn>_<query>.jpg, chọn số, tải bản lớn (~2600 px) — script in luôn dòng GHI NGUỒN
.venv/bin/python -I $S get $C commons "Pygathrix nemaeus Son Tra" 10 $C/douc_mat.jpg

# 3) Cắt thêm cảnh từ ảnh lớn (tỉ lệ 0-1: x0 y0 x1 y1) — cảnh báo nếu vùng cắt sẽ bị mờ
.venv/bin/python -I $S crop $C/mammoth.jpg $C/mammoth_dau.jpg 0.35 0.05 0.75 0.75
```

Ghi chú:
- Pexels giới hạn khoảng 200 lượt gọi mỗi giờ cho mỗi khoá. Mỗi video chỉ nên tìm 10-15 query.
- Commons không cần khoá.

Đưa ảnh vào `storyboard.json` (đã hỗ trợ sẵn từ 06/11):

```json
[
  [0.0, 1.2, "aerial_rocky_coastline", 3, 2.0],
  [1.2, 3.4, "image", "storage/tasks/<id>/cand/douc_mat.jpg", 0, 0.5, 0.35],
  [3.4, 5.6, "city_da_nang", 1, 0.0]
]
```

- Mỗi ảnh hiện tối đa 2,5 giây.
- 2 phần tử cuối của cảnh ảnh là `crop_x` và `crop_y`, đều trong khoảng 0-1, dùng để đặt chủ thể vào giữa khung.

---

## 4. Kế hoạch cảnh cho từng video khó

Ký hiệu nguồn:
- **[C]**: clip Pexels (query gợi ý)
- **[P]**: ảnh Pexels
- **[W]**: ảnh Wikimedia Commons (tên file, giấy phép)
- **[MH]**: minh hoạ gần đúng

Mốc thời gian thật lấy từ `subtitle.srt`. Bảng dưới chia theo câu thoại.

### V3 — Rùa Hoàn Kiếm (series Việt Nam kỳ thú)
Cảnh cốt lõi (ảnh thật cụ Rùa) có trên Commons. Rùa còn sống thì không có ảnh tự do → dùng rùa mai mềm cùng họ, ghi minh hoạ.

| Câu thoại | Cảnh |
|---|---|
| Hook: "Cả Trái Đất chỉ còn 2 con..." | [C] "turtle tower hoan kiem lake" (flycam, có clip thật) |
| "Nhiều người nghĩ... cụ Rùa mất năm 2016" | [W] `Hoan Kiem turtle, Hanoi - Sep 5, 2023 (1).jpg` (5184x3888, CC BY-SA 2.0). Xem ảnh trước để biết đúng là cụ Rùa/tiêu bản |
| "Cụ Rùa là rùa cái, 169 kg, dài 1,85 mét" | [W] cùng bộ ảnh (2)/(3), cắt cận mai/đầu |
| "Không ai biết chính xác bao nhiêu tuổi" | [C] mặt hồ Gươm sáng sớm / sương |
| "Năm 2019... Trung Quốc qua đời" | [P][MH] "softshell turtle" (có ảnh Florida/African softshell, Indian flapshell) |
| "Năm 2023... Đồng Mô không qua khỏi" | [C] hồ lớn nhìn từ trên cao ("Vietnam lake aerial") |
| "1 con đực ở Tô Châu, 1 con ở Xuân Khanh" | 2 cảnh: [P][MH] rùa mai mềm khác + [C] mặt hồ |
| Cú chốt "lấy mẫu nước... dấu vết ADN" | [C] "scientist water sample", "test tube pipette" (+ beep) |
| "Nếu đó là một con cái... tia hy vọng" | [C] Tháp Rùa lúc hoàng hôn / ban đêm |

Dòng nguồn: `Nguồn: Seimon et al. (2024) · Ảnh: Wikimedia Commons, Pexels (minh hoạ)`.

### V8 — Voọc chà vá chân nâu Sơn Trà
Clip: **không có** (Pexels trả về voọc xám, sai loài). Ảnh thì **rất tốt**:
- Commons có 10 ảnh thật chụp ở Sơn Trà, CC BY-SA 4.0, tác giả Charles J. Sharp, cỡ 2172-6000 px. Bỏ ảnh số 0 vì là con lai.
- Pexels có khoảng 10 ảnh "red-shanked douc langur", có ảnh chụp ở Đà Nẵng.

| Câu thoại | Cảnh |
|---|---|
| Hook "Hơn 1.300 con voọc... sát Đà Nẵng" | 0-1,2s [C] flycam bờ đá Sơn Trà ("Son Tra" → "aerial view of rocky coastline") → [W] ảnh voọc nhìn thẳng (số 10, mặt cam rõ) + whoosh |
| "Nhiều người nghĩ... rừng sâu hẻo lánh" | [C] flycam thành phố Đà Nẵng (đối lập: thành phố ngay cạnh) |
| "Nữ hoàng... mặt vàng cam, tay trắng, chân nâu đỏ" | 3 cảnh ảnh khác nhau: [W] số 2 (toàn thân), [P] cận mặt, [W] số 3 (thấy chân nâu đỏ + đuôi trắng) |
| "Cực kỳ nguy cấp" | [W] số 4 hoặc 8 (mẹ + con) |
| "2010 chừng 200 con... 2017 hơn 1.300" | [C] rừng Sơn Trà từ trên cao + [P] ảnh voọc khác |
| "Hơn 87% khẩu phần là lá non" | [C] "young green leaves" cận cảnh + [W] số 6 (đang ngồi giữa lá) |
| Cú chốt "dạ dày nhiều ngăn... lên men" | [W] ảnh thấy rõ bụng tròn (số 2 hoặc 7), cắt cận bụng |

### P3 — Mèo ghét nước (mèo cá)
Clip mèo cá: **không có**. Pexels trả về mèo nhà ăn cá. Ảnh mèo cá thì có:
- [P] "wild fishing cat walking on a sandy path", "fishing cat in zoo"
- [W] `Fishing Cat (120780371).jpeg` (2048x1365, CC BY 3.0)

Hook: 0-1,2s [C] mặt nước đầm lầy có cá quẫy → ảnh mèo cá. Turkish Van: thử [C] "cat swimming", nếu không có thì [P]. Phần "tổ tiên vùng khô hạn" dùng [C] sa mạc. Phần "mèo sợ tắm" và "bị xịt nước" dùng clip mèo nhà, có rất nhiều.

### P8 — Vẹt Alex
Không có ảnh tự do của chính Alex. Dùng vẹt xám châu Phi để minh hoạ (Pexels có rất nhiều clip) và **ghi rõ "minh hoạ"**.
- Câu nhắc "nhà khoa học Irene Pepperberg": dùng [W] `Dr. Irene Pepperberg on the potential of Bird Brains.jpg` (5283x3946, CC BY 4.0). Đây là ảnh thật, đúng người.
- "7 màu, 5 hình": [C] khối gỗ nhiều màu, hình học.
- "Đếm đến 6": [C] tay xếp 6 viên.
- Đoạn kết cảm động: [C] vẹt trong lồng lúc tối, đèn tắt.

### K4 — Mực khổng lồ
Clip mực khổng lồ còn sống: **không có**. Clip năm 2025 thuộc Schmidt Ocean, không dùng. Ảnh tiêu bản thật thì có trên Commons:
- `Colossal squid in Te Papa.jpg` (3024x4032, CC BY-SA 4.0)
- `NZ070415 Colossal Squid 01.jpg` (1600x2400, CC BY-SA 3.0)
- `Calmarcolossal.jpg` (3500x5008, CC BY 3.0; xem trước, có thể là tranh vẽ)

| Câu thoại | Cảnh |
|---|---|
| Hook "mắt rộng 27 cm, cỡ quả bóng đá" | [C][MH] cận mắt mực ống ở rạn san hô ("squid close up") 0-1s → [C] quả bóng đá lăn (vật so sánh) |
| "Nhiều người nghĩ... cá voi" | [C] cá voi |
| "Mực khổng lồ ở biển quanh Nam Cực" | [C] biển băng Nam Cực ("antarctic ocean") |
| "2007... 495 kg... bảo tàng Te Papa" | [W] 2 ảnh tiêu bản Te Papa (cắt toàn thân + cận) |
| "Dài tới 7 mét" | [C] biển sâu tối |
| "Móc xoay 360 độ" | [W] cắt cận xúc tu từ ảnh tiêu bản; không có thì [C][MH] xúc tu mực |
| Cú chốt "100 năm... robot lặn 2025... con non 30 cm trong suốt" | [C] "underwater ROV" / "remotely operated vehicle" + [C][MH] "glass squid / transparent squid" / "deep sea creature" (Pexels có clip sinh vật biển sâu) |

### K7 — Sóc răng kiếm Scrat / Cronopio
**Tuyệt đối không dùng hình Scrat.** Thay bằng:
- [C] sóc thật ôm hạt dẻ ("squirrel acorn", rất nhiều). Lời thoại nói "chú sóc trong phim", hình là sóc thật.
- [W] `CRONOPIO ENSAMBLE.jpg` (6048x4024, CC BY-SA 4.0; xem trước, có thể là mô hình phục dựng). Cắt được 2-3 cảnh: toàn thân, đầu và răng nanh.
- [P] "close up of a shrew" cho câu "nhỏ cỡ con chuột".
- [P]/[C] "fossil skull", "person holding a fossil", "paleontologist brushing fossil".
- [C] sa mạc Patagonia/Argentina cho câu "các nhà khoa học ở Argentina".
- [P] tượng hoặc bộ xương khủng long trong bảo tàng cho câu "sống cùng thời khủng long".
- Câu "phim đi trước khoa học 9 năm": [C] sóc lần nữa nhưng góc khác.

### K10 — Voi ma mút sống sau Kim tự tháp
- Hook 0-2s: [C] flycam Kim tự tháp Giza (rất nhiều clip). Lời thoại nhắc Kim tự tháp trước nên mở bằng clip động là hợp.
- Ma mút: [W] 3 ảnh mô hình phục dựng ở Nationalmuseum, 12000x9000, CC BY 3.0. Cắt được 5-6 cảnh: toàn thân, đầu, ngà, lông, chân. Cắt sao cho không lộ khách tham quan và biển chữ.
- [P] "mammoth skeleton museum" (có vài ảnh).
- Đảo Wrangel: [W] `Wrangel Island 751 pan crop 15 (33073386330).jpg` (9682x12220, CC BY 2.0), ảnh thật đúng nơi.
- "Nước biển dâng cô lập đảo": [C] băng trôi Bắc Cực.
- "Không quá 8 con... tăng lên 200-300": [C][MH] đàn voi đi thành hàng ("elephant herd walking"), ghi minh hoạ.
- "Giải mã bộ gen của 21 con": [C] phòng thí nghiệm ADN.
- Cú chốt "đột ngột biến mất": [C] flycam lãnh nguyên trong sương ("tundra", "arctic landscape").
- Câu kết: [C] Kim tự tháp lần nữa, góc khác.

### Video "khó vừa": chỉ cần lưu ý 1-2 cảnh
- **V2 Hồ Khanh / hang Én:** không có ảnh tự do của anh Hồ Khanh, nên **không** dùng người lạ thay. Dùng [C] góc nhìn người đi rừng (bàn chân, tay vạch lá), [C] "Phong Nha cave" (có clip thật: thuyền vào hang, cửa hang), [C] chim yến bay. Không dùng clip Sơn Đoòng có logo hãng tour.
- **V1 Tràng An / Kong:** chỉ dùng [C] Tràng An, Tam Cốc, Ninh Bình, đều có clip thật. **Không** dùng poster hay cảnh phim Kong. "40 túp lều cỏ" dùng [C] làng chài / mái lá.
- **K3 Mariana:** không có ảnh túi nilon thật của Kaikō → [C][MH] "plastic bag underwater". Năm 1960 có thể tìm [W] "Bathyscaphe Trieste" (ảnh US Navy, thường là public domain; xem giấy phép trên trang file).
- **K8 Pumbaa, K9 Vua Julien, K6 Dory:** có nhiều clip lợn bướu, vượn cáo đuôi vòng, cá đuôi gai xanh trên Pexels. Chỉ cần nhớ **không dùng hình nhân vật hoạt hình**.

---

## 5. Danh sách kiểm tra trước khi render 1 video có ảnh tĩnh

- [ ] Cảnh 0-2 giây là clip động, hoặc ảnh có `--ramp` + `--hook-fx`.
- [ ] Không ảnh nào hiện quá 2,5 giây; không 2 cảnh liền nhau dùng cùng một ảnh.
- [ ] `build_storyboard.py` không in `CẢNH BÁO ảnh thấp`.
- [ ] Không có logo, watermark, biển chữ, khách tham quan rõ mặt trong vùng cắt.
- [ ] Không có khung hình phim hoặc hoạt hình.
- [ ] `--source` có "Ảnh: ... (minh hoạ)" nếu có cảnh minh hoạ gần đúng.
- [ ] Ghi tác giả và giấy phép từng ảnh Commons vào phần mô tả trong `<series>-tieu-de.md`, rồi báo người dùng những cảnh nào chỉ là minh hoạ.
- [ ] Giấy phép CC BY-SA: ghi đủ tác giả, giấy phép và link. Nếu có lựa chọn tương đương, ưu tiên PD, CC0, CC BY hoặc Pexels.

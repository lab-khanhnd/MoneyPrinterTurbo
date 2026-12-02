# Quy tắc làm video cho kênh (MoneyPrinterTurbo)

Các quy tắc dưới đây áp dụng cho **mọi lần viết kịch bản và tạo video mới** trong dự án này, không cần người dùng nhắc lại mỗi lần.

## 1. Luôn có lời kêu gọi like & subscribe trong kịch bản

Mỗi kịch bản video (`video_script`) phải kết thúc bằng một câu thoại kêu gọi like/subscribe, đọc bằng TTS cùng giọng với phần còn lại — không phải chỉ ghi trong mô tả video.

Đặt câu này ở cuối kịch bản, ngay sau câu hỏi tương tác (CTA hỏi khán giả). Ví dụ mẫu (có thể biến tấu câu chữ mỗi video để đỡ lặp lại y hệt):

> "Theo dõi kênh để xem thêm nhiều ngộ nhận thú vị!"

Từ 2026-10-19: câu này phải **ngắn (≤ 12 từ, ~1,5-2 giây)** — CTA dài ở cuối khiến người xem lướt đi trước khi
video kết thúc, làm giảm tỉ lệ xem hết.

## 2. Tự động sinh file tiêu đề + mô tả sau khi xong 1 loạt video

Ngay sau khi hoàn thành một series/batch video (không cần đợi người dùng yêu cầu), tự động tạo file `<ten-series>-tieu-de.md` trong thư mục gốc dự án, theo đúng format đã dùng cho các series trước (`dong-vat-phan-1-tieu-de.md`, `khung-long-tieu-de.md`,...):
- Bảng tiêu đề Tiếng Việt + Tiếng Anh cho từng video
- Mô tả đầy đủ (hook + tóm tắt nội dung + câu hỏi CTA + hashtag) cho từng video, lấy từ nội dung kịch bản thật

## 2b. Đánh số thứ tự ở đầu tên file video xuất ra (từ 2026-10-23)

Người dùng đăng video dần theo thứ tự, nên mọi file xuất ra `~/Downloads/video-fb/<ten-series>/` phải có số thứ tự
2 chữ số ở đầu tên: `NN-<slug>.mp4` (vd `01-moi-mat-co-mot-diem-mu.mp4`, `10-...mp4`). NN = thứ tự đăng = số tập trong
`--episode` (`<SERIES> · #N`). Cách làm gọn nhất: đặt luôn `slug` trong `<series>_topics.json` có tiền tố `NN-` để agent
storyboard copy ra đúng tên. Bảng trong `<ten-series>-tieu-de.md` dùng đúng tên file có số này.

## 3. Kiểm tra rủi ro bản quyền nhạc nền sau khi render xong

Kênh đăng video dạng Shorts trên YouTube nên cần tránh bị đánh bản quyền âm thanh:
- **Pool nhạc hiện tại (từ 2026-10-19): chỉ các file `.mp3` do người dùng tự chọn và copy vào `resource/songs/`** (8 file: Brain Trust - Wayne Jones, Dove Love / Girasol / Little Samba - Quincas Moreira, Fun in the Sun - Chris Haugen, Old MacDonald / Snack Time - The Green Orbs, Sad Eyed Waltz - Telecasted). Toàn bộ nhạc cũ (`free-soundhelix-*`, `output0XX`, `piano-kevin-*` và các thư mục `backup_old/`, `confirmed_claimed/`, `quarantine_*/`) đã bị xoá khỏi dự án theo yêu cầu người dùng (chuyển vào `~/.Trash/old-songs-2026-10-19/`). **Không** tự lấy lại/tải thêm nhạc khác ngoài các file người dùng đưa vào.
- Tên file có dấu cách — khi truyền vào `generate_audio_batch.py`/`finalize_with_title.py` phải đặt trong ngoặc kép. `video.get_bgm_file("custom", "<tên file>.mp3")` đã xác nhận resolve đúng.
- Sau khi render xong mỗi video, xác nhận lại `bgm_file`/`bgm_type` thực tế đã dùng nằm trong pool hiện tại trước khi báo hoàn thành cho người dùng.
- Nếu người dùng báo một video cụ thể bị dính bản quyền nhạc, xử lý bằng cách render lại **chỉ bước ghép cuối** (dùng `combined-1.mp4` + `audio.mp3` đã có sẵn trong `storage/tasks/<task_id>/`, đổi `params.bgm_type="custom"` + `params.bgm_file="<tên file an toàn>.mp3"`, gọi `video_service.generate_video(...)` không cần `bgm_file_override`) — không cần chạy lại LLM/TTS/tải material. Track bị claim thì chuyển ra khỏi `resource/songs/` (vd vào `resource/songs/confirmed_claimed/`) để không xoay vòng trúng nữa.
- Bài học cũ: ngay cả nhạc royalty-free thật (SoundHelix) cũng từng bị Content ID claim oan (AdRev, 2026-09-28/30) — vì vậy luôn xoay vòng track, và **luôn `ls resource/songs/*.mp3` trước khi bắt đầu batch mới** để lấy đúng danh sách pool hiện tại. Sau mọi thao tác git ("Discard changes") ảnh hưởng thư mục này, kiểm tra lại `ls` — git có thể khôi phục các `output0XX.mp3` cũ (vẫn tracked trong repo); nếu chúng xuất hiện lại thì xoá/chuyển đi ngay.
- **Chuẩn cấu hình nhạc nền hiện tại (áp dụng cho mọi series/batch tiếp theo, không cần hỏi lại):**
  - **Xoay vòng track theo từng video trong 1 batch**, không dùng chung 1 file cho cả loạt — gán lần lượt qua danh sách file an toàn hiện có trong `resource/songs/*.mp3` (kiểm tra bằng `ls` vì danh sách co lại dần theo thời gian do các claim), lặp vòng nếu batch nhiều hơn số file hiện có. Lý do: dùng lại đúng 1 track cho nhiều video liên tiếp làm tăng rủi ro — nếu track đó bị claim, cả loạt cùng dính (đã xảy ra với file 04 và 08). Xoay vòng giúp giới hạn thiệt hại chỉ còn 1 phần nhỏ series nếu có claim mới, dù không ảnh hưởng đáng kể tới lượt xem/viral (khán giả Shorts hầu như không để ý sự khác biệt nhạc nền).
  - **`bgm_volume = 0.2`** (cập nhật 2026-10-08 — người dùng muốn nhạc nền nghe lớn hơn một chút so với 0.1; trước đó 2026-10-05 từng quay lại 0.1). Không tự đổi sang giá trị khác trừ khi người dùng yêu cầu. Đã sửa giá trị mặc định trong `config.toml` (`[ui].bgm_volume`) và trong `scripts/finalize_with_title.py`, nên mọi lần tạo task mới đều tự lấy đúng 0.2.
  - Rủi ro claim vẫn tồn tại ở mức thấp với bất kỳ track chia sẻ công khai nào — cách giảm triệt để nhất vẫn là người dùng tự cung cấp file nhạc do chính họ sở hữu/tải từ nguồn xác thực (Pixabay Audio, YouTube Audio Library, Incompetech...).

## 4. Tránh từ ngữ nhạy cảm khi viết kịch bản

Khi viết kịch bản (dù tự viết hay qua LLM), tránh các từ ngữ bạo lực/nhạy cảm dễ khiến video bị hạn chế hiển thị hoặc gắn cờ trên YouTube Shorts, ví dụ: **giết, chém, máu, xác chết, tra tấn**, và các từ tương tự mô tả bạo lực trực diện. Thay bằng cách diễn đạt trung tính hơn khi mô tả cùng một sự kiện khoa học/tự nhiên (ví dụ: "hạ gục con mồi" thay vì "giết chết", "vết thương" thay vì "máu me", "tấn công" thay vì "chém giết").

## 5b. Vị trí phụ đề — tránh bị giao diện YouTube Shorts che mất

Người dùng phản ánh ngày 2026-10-05: phụ đề hiện ra nhưng bị các thành phần giao diện của app YouTube
(thanh tiêu đề/tên kênh, nút tương tác, progress bar) che mất khi xem Shorts. Nguyên nhân: `config.toml`
từng đặt `subtitle_position = "bottom"`, đặt phụ đề ở khoảng 95% chiều cao khung hình — đúng vùng YouTube
Shorts hay đặt lớp UI đè lên.

Đã sửa `config.toml`: `subtitle_position = "custom"` kết hợp `custom_position = 80.0` (cập nhật 2026-10-08
theo yêu cầu người dùng, trước đó là 70.0) — đặt phụ đề ở khoảng 80% chiều cao từ trên xuống, chừa khoảng 20% phía dưới trống để tránh
vùng UI của Shorts. Đây là cấu hình mặc định áp dụng cho mọi video mới tạo từ giờ, không cần truyền cờ
riêng khi gọi `cli.py` hay `VideoParams`. Nếu người dùng phản ánh vẫn bị che hoặc phụ đề bị đẩy lên quá
cao che mất nội dung video, điều chỉnh `custom_position` (0 = sát trên, 100 = sát dưới) thay vì đổi lại
`subtitle_position` về `"bottom"`.

## 5. Luôn lồng tiếng bằng giọng Nam — Gemini TTS, xoay vòng giọng Bắc / Nam

Từ 2026-10-19 người dùng chọn giọng **Gemini TTS** (nghe cuốn hơn Edge `NamMinh`) và muốn **luân phiên cả giọng
Bắc lẫn giọng Nam**. Edge chỉ có đúng 1 giọng nam tiếng Việt nên không dùng làm nguồn chính nữa.
- `generate_audio_batch.py` tự gán giọng xoay vòng theo thứ tự video:
  `gemini:Charon-Bac` → `gemini:Puck-Nam` → `gemini:Puck-Bac` → `gemini:Charon-Nam` (Charon trầm, Puck sáng; đều là
  giọng nam). Hậu tố `-Bac`/`-Nam` là chỉ dẫn vùng miền được ghép vào trước kịch bản trong `voice.py`
  (`GEMINI_ACCENT_PROMPTS`). `config.toml` mặc định `voice_name = "gemini:Charon-Bac"`.
- Không dùng giọng nữ trừ khi người dùng yêu cầu rõ cho một video cụ thể.
- Gemini không trả mốc thời gian từng từ: `voice.py` dò khoảng lặng trong audio và ghép ranh giới câu bằng quy hoạch
  động (không dùng Whisper — trên máy này Whisper mất >20 phút cho 1 phút audio). Log in
  `gemini timeline: X% sentence breaks on pauses` — nếu < 70% hoặc tốc độ < 9 ký tự/giây (thường do model đọc cả
  câu chỉ dẫn) thì tự thử lại tối đa 4 lần. Sau khi tạo, vẫn liếc qua `subtitle.srt` xem có câu dài mà thời lượng
  quá ngắn (< 0,5 giây) không.
- `voice_rate = 1.1` được áp bằng ffmpeg `atempo` (Gemini không có tham số tốc độ). Gemini tạo 1 kịch bản ~45 giây
  mất khoảng 30 giây; key nằm ở `gemini_api_key` trong `config.toml`.

## 6. Chuẩn chất lượng & độ viral cho video (áp dụng từ 2026-10-08)

Người dùng đã duyệt bản thử "Cá vàng nhớ 3 giây?" (`Downloads/video-fb/giai-ma-ngo-nhan/ca-vang-tri-nho-3-giay-la-sai-v2.mp4`)
và yêu cầu mọi video mới làm theo chuẩn này thay cho cách chạy pipeline tự động lấy cảnh quay ngẫu nhiên:

**Kịch bản** (cập nhật 2026-10-19 — bỏ câu mở "Hãy thử tưởng tượng")
- Độ dài **~170-200 từ ≈ 38-45 giây** (giọng Gemini ~14-15 ký tự/giây). Video ngắn hơn dễ được xem hết và xem lại.
- **Câu đầu tiên chính là sự thật gây sốc nhất**, nói ngay từ giây 0, không có câu dẫn (vd "Chú chó 1 tuổi nhà bạn
  đã trưởng thành như một thiếu niên 15 tuổi."). Câu thứ 2 mới nêu ngộ nhận.
- Câu ngắn, mỗi câu 1 ý. Cấu trúc: cú sốc → nêu ngộ nhận → 2-3 bằng chứng tăng dần → "Và đây là điều bất ngờ..."
  + cú chốt (con số/kỷ lục) → câu kết dễ chia sẻ → câu hỏi CTA → câu theo dõi ngắn (quy tắc 1).
- Dùng `...` trước cú chốt để giọng đọc ngừng lấy đà (vd "Và kết quả là... chó vẫn nhìn thấy màu sắc!").
- Viết số bằng chữ số (15, 24, 2020) để phụ đề tự tô vàng.
- Mọi số liệu phải kiểm chứng được; không dùng chuyện lan truyền chưa có cơ sở (vd "đại bàng tái sinh"). Ghi nguồn
  vào trường `source` của topics.json để hiện trên màn hình.
- Trước khi chọn chủ đề, `grep` `chu-de-da-lam.md` (danh sách 151 chủ đề cũ, gom lại khi dọn file ngày 2026-10-21) và các file `*-tieu-de.md` còn lại để tránh trùng chủ đề đã làm (vd chó mù màu, chó vẫy đuôi,
  chó giống chủ, Border Collie Chaser đã làm rồi).

**Cảnh quay — chọn tay theo từng câu thoại, không để pipeline tự lấy**
1. Chạy pipeline đến `stop_at="subtitle"` để có `audio.mp3` + `subtitle.srt` (mốc thời gian từng câu).
2. Lên storyboard: mỗi câu/cụm câu → 1 cảnh minh hoạ đúng nghĩa đen (nói "đồng hồ" thấy đồng hồ, nói "nhà khoa học" thấy phòng thí nghiệm). Mỗi cảnh **~1,5-2,5 giây** (cắt nhanh giữ nhịp; `build_storyboard.py` tự thêm zoom chậm 6% xen kẽ vào/ra).
3. Tìm Pexels bằng `.claude/skills/tao-series-dong-vat/scripts/pexels_search_sheets.py`, **xem contact sheet ảnh thu nhỏ** rồi chọn clip. Loại bỏ clip có logo, biển hiệu, thương hiệu, chữ quảng cáo, hoặc lạc đề.
4. Ghép bằng `build_storyboard.py` → `combined-1.mp4`, rồi `finalize_with_title.py` để chèn phụ đề + nhạc + tiêu đề:
   `finalize_with_title.py <task_dir> "<bgm>.mp3" "<DÒNG 1>" "<DÒNG 2>" --highlight "cụm 1|cụm 2" --cuts <storyboard.json> --episode "<SERIES> · #N" --source "Nguồn: ..."`

**Hình ảnh & âm thanh**
- Giọng Gemini xoay vòng Bắc/Nam (quy tắc 5), `voice_rate = 1.1`.
- Phụ đề: `subtitle_animation = "pop_spring"`, `font_size = 46`, vị trí custom 80% (quy tắc 5b). **Từ khoá tô vàng**:
  mọi từ có chữ số tự tô vàng; thêm 3-5 cụm từ khoá qua `--highlight` (chỉ chọn cụm đắt nhất, đừng tô cả câu).
- **Khung tiêu đề hook cố định phía trên** suốt video (vùng ~12-22% chiều cao): dòng 1 chữ trắng nền đen nêu câu hỏi/chủ đề (vd "CÁ VÀNG CHỈ NHỚ 3 GIÂY?"), dòng 2 chữ vàng nền đỏ là cú đấm (vd "SAI HOÀN TOÀN!"). Ngắn, viết hoa, đọc được khi tắt tiếng.
  Phía trên là nhãn series + số tập (`--episode`), phía dưới là dòng nguồn nhỏ (`--source`).
  **Cập nhật 2026-10-26 (số liệu Studio):** video mới có "Stayed to watch" chỉ ~28% (video bùng nổ đều ≥ 52%).
  - Dòng 2 **gợi tò mò, không nói trước đáp án** (vd "AI BỊA RA CON SỐ NÀY?" thay vì "SAI HOÀN TOÀN!",
    "THỬ NGAY TRONG 10 GIÂY!" thay vì "NÃO ĐANG LỪA BẠN!"). Câu thoại đầu đã nói cú sốc rồi, chữ trên màn hình
    phải mở ra câu hỏi mới hướng về cú chốt cuối.
  - Nhãn tập + dòng nguồn tự hiện từ giây 3 (`--meta-delay`), để 3 giây đầu chỉ có 2 dòng tiêu đề.
  - Cảnh đầu tiên (0-2s) phải là cảnh động, rõ chủ thể ngay — không dùng cảnh tĩnh hay cảnh "tìm con vật".
  - `final-sub.mp4` được giữ lại trong task dir: muốn đổi tiêu đề chỉ cần chạy lại với `--reuse-sub` (~1 phút).
  - Chỉ số cần theo dõi sau 24h: Studio → Content → Shorts → "Stayed to watch", mục tiêu ≥ 50%.
- **SFX** tự tổng hợp trong `resource/sfx/` (`whoosh.wav` ở điểm chuyển cảnh, cách nhau ≥ 2,5s; `ding.wav` ở câu đầu
  tiên chứa mỗi cụm `--highlight`, cách nhau ≥ 4s). Không lấy SFX từ nguồn ngoài.
- Nhạc nền: xoay vòng pool (quy tắc 3), **tự nhỏ đi khi có lời đọc và to lên ở khoảng lặng** (sidechain trong
  `finalize_with_title.py`: ~0,3 ở khoảng lặng, ~0,2 khi có giọng — đúng mức 0,2 người dùng chọn trước đây). Đây là thay đổi so với `bgm_volume = 0.2`
  cố định trước đây; nếu người dùng thấy nhạc to/nhỏ quá thì chỉnh `volume=0.3` trong script đó.

**Lưu ý vận hành**
- `edge_tts_timeout = 60` trong `config.toml` là giới hạn **tổng** thời gian stream TTS; mạng chậm sẽ fail dù dữ liệu vẫn về. Khi gặp, đặt `config.app["edge_tts_timeout"] = 240` trong script chạy thay vì retry mù.
- Phụ đề pop làm bước render cuối chậm (~10-15 phút/video 60s) — chấp nhận được.

## 7. Chọn chủ đề & viết hook để thử nghiệm (áp dụng từ 2026-11-06)

Mục tiêu: video phải giữ được người xem (Stayed to watch ≥ 40%, tín hiệu tốt ≥ 50%). Số liệu kênh cho thấy các video bùng nổ đều có cảnh quay "wow" và cú sốc có con số rõ ràng.

**Kiểm tra trùng trước khi chọn (bắt buộc):**
- `grep -i` từ khoá chính trong: `chu-de-da-lam.md`, mọi `*-tieu-de.md`, `hien-tuong-ky-la-tieu-de.md`, `su-that-ky-vi-tieu-de.md`, `dieu-gi-xay-ra-neu-*-kich-ban-duyet.md`, `chu-de-tiep-theo.md`, và trạng thái trong `y-tuong-chu-de/*.md`.
- Video đã render nhưng chưa đăng vẫn tính là "đã làm". Đổi từ ngữ không đủ để tránh trùng, phải khác góc khai thác.

**Tiêu chí chọn chủ đề (theo thứ tự ưu tiên):**
1. Tìm được cảnh quay mạnh cho 0–2 giây đầu (drone, không gian, thiên nhiên, timelapse). Không có cảnh mạnh thì không làm.
2. Có con số/mốc cụ thể, kiểm chứng được, có nguồn chính thống (NASA, NOAA, UNESCO, tạp chí khoa học đã đăng).
3. Hiểu được trong dưới 1 phút, không cần kiến thức nền.
4. Hạn chế: lời khuyên tiền bạc/sức khỏe chung chung; cơ thể/não nói suông (Stayed 10–24%); mở đầu bằng cảnh đời thường (người ngủ, tay cầm điện thoại). Chủ đề tiền bạc chỉ làm khi có con số và kết quả cụ thể (vd "50K mỗi ngày từ 20 tuổi").

**Hook:**
- Câu thoại đầu: sự thật gây sốc nhất, có con số cụ thể, không có câu dẫn, tối đa 20 từ.
- Dòng 2 trên khung tiêu đề: gợi mở, không chứa đáp án.
- Cảnh 0–2 giây: động, chủ thể rõ.
- Không dùng khuôn "Nếu ... ?" quá 2 video trong cùng một batch.
- Ghi `hook_type` vào `topics.json` (ghi chú để so sánh, vd `con-so-soc`, `tinh-huong`, `loi-hua-canh`, `tuong-tac`).

**Thử nghiệm:**
- Mỗi batch dùng ít nhất 3 `hook_type` khác nhau.
- Đo Stayed to watch sau 72 giờ, không kết luận từ một video.
- Tối đa **2 Shorts/ngày** (từ 2026-12-01, quy tắc 13; trước đó 3). Không đăng thêm khi còn video cùng chủ đề đang chờ.

**Nội dung và số liệu:**
- Ghi nguồn trong trường `source`. Không đưa số liệu chưa kiểm chứng.
- Không hứa hẹn thu nhập hay lượt xem trong nội dung video.

**Khi không có video phù hợp — dùng ảnh tĩnh (áp dụng từ 2026-11-06):**
- **Quy tắc bổ sung (người dùng duyệt 2026-11-06, sau bản thử #7 `07-to-chim-lam-tu-gai`): nếu không tìm được video liên quan đến chủ đề/câu thoại thì thay bằng ảnh tĩnh, và ảnh mặc định lấy từ Pexels API** (`https://api.pexels.com/v1/search`, `orientation=portrait`, cùng khoá `pexels_api_keys` trong `config.toml` đang dùng cho clip; không cần nguồn khác). Cách làm: tìm → xem contact sheet có đánh số → chọn → tải bản `src.original` kèm `?auto=compress&cs=tinysrgb&h=2600` (bản `large2x` chỉ cao 1300px, bị cảnh báo mờ) → đưa vào storyboard dạng cảnh `image`. Ghi "Ảnh minh hoạ: Pexels" vào `--source`. Chỉ chuyển sang Wikimedia/NASA/… khi cần đúng ảnh thật của sự vật (vd chiếc tổ cụ thể) và truy cập được; nếu mạng không tới được thì dùng Pexels. Chọn ảnh đúng loài/đồ vật nhất có thể, tránh dùng cùng 1 ảnh cho 2 cảnh liền nhau, và nói rõ với người dùng những ảnh chỉ là minh hoạ gần đúng.
- Nếu không tìm được clip đúng nghĩa cho một cảnh (đặc biệt là cảnh 0–2 giây), tìm **ảnh tĩnh** thay thế. Ưu tiên nguồn có giấy phép rõ: NASA/NOAA/USAF và các cơ quan chính phủ (public domain), Wikimedia Commons (ghi rõ CC/PD), Pixabay, Unsplash — trừ khi áp dụng quy tắc bổ sung ngay trên (Pexels).
- Ghi tên tác giả hoặc nguồn và giấy phép trong trường `source` hoặc mô tả. Không lấy ảnh từ nguồn không rõ bản quyền, không lấy ảnh có logo, watermark hay người có thể nhận dạng khi không có quyền.
- Ảnh phải đủ độ phân giải cho khung 1080×1920 (ít nhất ~1080 px chiều rộng). Ảnh nhỏ hoặc mờ thì không dùng.
- **Hiệu ứng khi đọc hook:** mỗi ảnh tĩnh có zoom chậm (Ken Burns, ~6–10%) để không bị đứng yên; chuyển sang cảnh tiếp theo bằng **cắt cảnh + whoosh.wav** (đúng quy tắc SFX hiện có), (crossfade 0,3–0,5 giây chưa được `build_storyboard.py` hỗ trợ, nên mặc định chỉ cắt + whoosh). Không dùng hiệu ứng xoay, lật, hay chuyển cảnh quá dài.
- Mỗi ảnh hiển thị tối đa khoảng 2,5 giây, như quy tắc nhịp cảnh. Nếu một câu thoại cần ảnh lâu hơn thì chia thành nhiều ảnh khác nhau.
- **Lưu ý kỹ thuật (đã hỗ trợ từ 2026-11-06):** `build_storyboard.py` nhận cảnh ảnh trong storyboard.json dạng `[start, end, "image", "<đường dẫn ảnh>", 0(, crop_x, crop_y)]`, trộn được với cảnh clip. Zoom ảnh 8% (chẵn vào, lẻ ra), ảnh có thẻ xoay EXIF vẫn đúng chiều, ảnh có vùng dọc < 1080px bị cảnh báo (phóng to sẽ mờ). `finalize_with_title.py --cuts` vẫn tự thêm whoosh theo mốc start của cảnh ảnh. Script không giới hạn thời lượng ảnh, người lập storyboard phải giữ ≤ 2,5 giây/ảnh. Crossfade chưa được hỗ trợ: mặc định dùng cắt + whoosh.

## 8. Quy tắc dựng video Khoa học & Vũ trụ (Senior Editor, áp dụng từ 2026-11-06)

Người dùng bổ sung bộ quy tắc dựng cho nội dung Khoa học & Vũ trụ, tối ưu Audience Retention (Shorts/TikTok/Reels).
Các quy tắc dưới đây **bổ sung** cho quy tắc 1-7; khi mâu thuẫn thì **giữ quy tắc 1-7** (xem mục "Xử lý mâu thuẫn").

**Quy trình:** (1) chia kịch bản thành cảnh 2-4 giây (không quá 2,5 giây không đổi góc máy/layer) → (2) làm hook 3 giây đầu →
(3) chuyển động cho footage/ảnh (zoom, pan) → (4) lớp phụ đề từng từ + SFX.

**Hook 0-3 giây** (mục tiêu scroll-stopping > 80%, không chào hỏi, vào thẳng nghịch lý khoa học). Các dạng hook:
- *Nghịch lý không gian:* vật khổng lồ cạnh vật siêu nhỏ.
- *Giả định thảm họa:* "Nếu Mặt Trời tắt ngay bây giờ, bạn có 8 phút 20 giây trước khi..." (nhớ giới hạn "Nếu...?" ≤ 2 video/batch, quy tắc 7).
- *Phá vỡ trực giác:* "Thứ bạn đang nhìn thấy không còn tồn tại trong đời thực..."
- Khung hình đầu: chủ thể "bất khả thi"/cỡ đại ở giữa khung (center / rule of thirds), tương phản cao, nét, điểm nhấn neon (xanh điện / cam lửa).
- Chữ trên khung đầu: 3-5 từ, font sans-serif đậm (Montserrat Black / Impact), vàng hoặc trắng viền đen dày; có thể thêm vòng tròn/mũi tên đỏ tinh tế, không rẻ tiền.

**Chuyển động footage:**
- Ảnh tĩnh: Ken Burns zoom-in 100%→~115% hoặc pan nhẹ trái→phải, ease-in-out. (Hiện `build_storyboard.py` zoom 8%; muốn tới 15% thì chỉnh script, không ép nếu ảnh thiếu độ phân giải.)
- Video: speed ramping — chậm 0.7x ở khoảnh khắc gây tò mò, nhanh 2x-4x ở nhịp chuyển cảnh.
- Jump cut / match cut liên tục, tối đa 2,5 giây/cảnh.

**Phụ đề:** chạy từng từ (karaoke); từ khoá quan trọng (vd *Tỷ độ C*, *Ánh sáng*, *Hố đen*) đổi **vàng rực** hoặc **đỏ neon** + rung nhẹ.
Font gợi ý: Inter Black / Be Vietnam Pro ExtraBold / Montserrat.

**Âm thanh:**
- BGM ưu tiên cảm giác Sci-Fi ambient / synthwave tối / organ kiểu Interstellar dồn dập nửa sau — **chọn trong pool hiện có** `resource/songs/*.mp3`.
- SFX: 0:00-0:02 whoosh trầm / bass drop; chuyển cảnh whoosh ngắn (hoặc glitch); hiện số liệu khoa học → tiếng click/beep giao diện sci-fi.
  Chỉ dùng SFX tự tổng hợp trong `resource/sfx/` (có thể tổng hợp thêm `bassdrop.wav`, `beep.wav`, `glitch.wav`).

**Xử lý mâu thuẫn (giữ quy tắc cũ):**
- Vị trí phụ đề: người dùng đã chốt custom 80% (quy tắc 5b), không đổi về "1/3 dưới" của bản mới — vì vùng này vẫn bị UI Shorts che.
- Nhạc: không tải nhạc ngoài pool người dùng cung cấp (quy tắc 3); chọn track hợp không khí nhất trong pool.
- SFX: không lấy từ nguồn ngoài (quy tắc 6).
- Hiệu ứng rung từ khoá chỉ làm nếu `video.py` hỗ trợ; nếu chưa, dùng pop_spring + tô màu như hiện tại.

**Cờ công cụ cho quy tắc 8 (đã hỗ trợ từ 2026-11-06):**
- `build_storyboard.py ... --ramp`: speed ramping (cảnh đầu 0.7x; cảnh khác 0.7x rồi tua 2.5x) + Ken Burns ảnh 15% ease-in-out.
- `finalize_with_title.py ... --word-subs --shake --hook-fx x,y --hook-end 1.8 --bassdrop --glitch-every 4`: phụ đề từng cụm 1-2 từ (cụm `--highlight` giữ nguyên khối), từ khoá rung, chỉnh màu/độ nét 3 giây đầu + vòng tròn & mũi tên đỏ, bass drop lúc 0:00, beep ở số liệu, glitch xen kẽ whoosh. SFX mới: `resource/sfx/bassdrop.wav`, `beep.wav`, `glitch.wav`.
- Thiếu: font Be Vietnam Pro ExtraBold/Montserrat Black (hiện chỉ có Bold).

## 9. Đăng video YouTube bằng API (từ 2026-11-23)

Mặc định đăng/hẹn giờ Shorts bằng `scripts/yt_upload.py` (YouTube Data API v3), **không** upload bằng tay trong Studio
qua chrome-devtools nữa (tốn token). Hướng dẫn đầy đủ + nhật ký đăng: `HUONG-DAN-DANG-YOUTUBE-API.md`.
- Chạy bằng `.venv/bin/python`; luôn `--dry-run` trước; khung giờ mặc định `--slots 11:00,19:00`, tối đa 2 Shorts/ngày
  (quy tắc 13, từ 2026-12-01), nối tiếp lịch đã hẹn trên kênh. Các video đã hẹn theo khung cũ 07:00/11:00/19:00 giữ nguyên.
- Dùng skill `dang-youtube`; `--after-last` tự xếp lịch nối tiếp, script tự bỏ video trùng tiêu đề đã có trên kênh.
- Kênh giới hạn ~10 upload/24h (tính cả Studio): gặp `uploadLimitExceeded` thì để hôm sau chạy nốt.
- Sau khi đăng, cập nhật bảng nhật ký trong `HUONG-DAN-DANG-YOUTUBE-API.md`.

## 10. Video dài 16:9 mỗi thứ Sáu (từ 2026-11-26)

Người dùng muốn **mỗi thứ Sáu hằng tuần đăng 1 video dài** dạng phim tài liệu kể chuyện (khuôn mẫu: "Sự sụp đổ của Nokia",
`storage/nokia-full/` + `nokia-su-sup-do-kich-ban.md`), lịch đăng **18:00 thứ Sáu** (giờ VN).
- Series chung `video-dai`: file `~/Downloads/video-fb/video-dai/NN-<slug>.mp4` (+ `NN-<slug>.vi.srt`), tiêu đề/mô tả nối thêm vào
  `video-dai-tieu-de.md` (đúng format bảng + `### N.` + khối ```), đăng bằng
  `.venv/bin/python scripts/yt_upload.py video-dai --only N --start <YYYY-MM-DD thứ Sáu> --slots 18:00` (dry-run trước).
- Định dạng: 16:9 1920×1080, ~8–12 phút, chia chương có thẻ "CHƯƠNG N", motion graphics dựng bằng code (tái dùng `lib.py`/`fx.py`
  của `storage/nokia-full/`), giọng Gemini đọc theo từng chương (xem "Bổ sung 2026-11-30" bên dưới), nhạc nền xoay trong pool + tự nhỏ khi có lời, mốc chương trong mô tả.
- Kịch bản viết trước để người dùng duyệt; mọi số liệu kiểm chứng bằng web và ghi nguồn; không chèn clip/logo/ảnh bìa gốc của bên thứ ba
  (dựng lại + nhãn "ẢNH MINH HOẠ"). Quy tắc 1 (câu theo dõi ngắn ở cuối), 3, 4 vẫn áp dụng; quy tắc 5b/6 (khung dọc, phụ đề 80%) chỉ dành cho Shorts.
- Bắt đầu làm video của tuần sau sớm (kịch bản → duyệt → dựng mất ~2–3 giờ máy), để kịp đăng trước thứ Sáu.

**Bổ sung 2026-11-30 (người dùng yêu cầu, áp dụng cho mọi video dài):**
- **Giọng đọc: luôn dùng `gemini:Puck-Bac`** cho toàn bộ video dài, không xoay vòng, thay cho Charon-Bac trước đây
  (vd `voice.tts(text, "gemini:Puck-Bac", 1.1, ...)` trong `tts_all.py`). Quy tắc 5 (xoay vòng Bắc/Nam) chỉ áp dụng cho Shorts.
- **Luôn có thumbnail tự làm** (1280×720 JPG/PNG, < 2 MB): dựng bằng code từ chính cảnh/ảnh của video, chữ 3–5 từ to, đậm,
  tương phản cao, gợi tò mò; không dùng logo/ảnh bìa gốc của bên thứ ba. Lưu cạnh video thành `NN-<slug>.thumb.jpg`
  — `yt_upload.py` tự tìm file này và đặt thumbnail ngay sau khi upload (dry-run báo "THIẾU" nếu chưa có; video đã đăng thì
  `yt_upload.py video-dai --set-thumbs --only N`). Không có thumbnail thì chưa báo hoàn thành (video Nokia không có thumbnail chỉ được 13 lượt xem).
- **Hook (30–60 giây đầu) viết thật chi tiết và hay:** vào thẳng cú sốc/nghịch lý có con số cụ thể, không chào hỏi; nêu câu hỏi
  lớn mà video sẽ trả lời; hé lộ trước 1–2 khoảnh khắc hấp dẫn nhất sẽ có ở sau (không lộ đáp án). Viết hook thành nhiều câu ngắn,
  ghi rõ hình ảnh dự kiến cho từng câu trong kịch bản gửi duyệt.
- **Hình ảnh trong hook phải khớp từng câu chữ:** mỗi câu (hoặc cụm từ khoá) trong hook có một hình riêng minh hoạ đúng nghĩa đen,
  đổi hình theo mốc thời gian của câu đó; không dùng hình chung chung kéo dài qua nhiều câu.
- **Thêm hình ảnh minh hoạ thật** xen với motion graphics: tìm trên Pexels (video `api.pexels.com/videos`, ảnh `api.pexels.com/v1/search`,
  `orientation=landscape`, khoá `pexels_api_keys` trong `config.toml`), xem contact sheet rồi chọn; nếu Pexels không có thì tìm trên mạng
  ở nguồn có giấy phép rõ (Wikimedia Commons, NASA/cơ quan chính phủ, Unsplash, Pixabay). Ảnh ≥ 1920 px chiều rộng, không logo/watermark,
  ghi nguồn + giấy phép vào mô tả video. Vẫn giữ nhãn "ẢNH MINH HOẠ" khi ảnh chỉ gần đúng.


## 11. Quy tắc viết hook & chọn hình cho hook — mọi video, mọi chủ đề (từ 2026-11-30)

Người dùng yêu cầu: **hook phải thật hay, hình ảnh phải thật khớp**. Áp dụng cho Shorts (câu đầu + 3 giây đầu) và video dài
(30–60 giây đầu), bổ sung cho quy tắc 6, 7, 8, 10. Khuôn mẫu tham khảo: phần hook bản 2 của `voyager-hanh-trinh-kich-ban.md`.

**Lời hook:**
1. **Mở bằng tình huống người xem tự hình dung được, hoặc cú sốc có con số.** Không mở bằng ngày tháng kiểu bản tin
   ("Ngày 18/11/2026, …"), không chào hỏi, không câu dẫn. Ví dụ tốt: "Nếu ngay bây giờ bạn nhắn tin cho con tàu này… phải tới
   giờ này ngày mai nó mới nhận được."
2. **Quy con số lớn về thứ quen thuộc** như xe máy, điện thoại, sân bóng, tòa nhà, đời người (vd 25,9 tỉ km ≈ đi xe máy 60 km/h
   gần 50.000 năm). Tự tính và ghi phép tính vào bảng nguồn.
3. **Tạo một câu hỏi bỏ ngỏ:** hé lộ khoảnh khắc hấp dẫn nhất nhưng giữ lại đáp án ("Câu đó là gì, lát nữa bạn sẽ được nghe tận
   tai"). Video **bắt buộc phải trả lời** câu hỏi đó: Shorts trả lời ở cú chốt cuối; video dài trả lời trong phần đầu hoặc giữa
   rồi nhắc lại ở đoạn kết.
4. **Dùng tương phản, nghịch lý:** kỳ vọng so với thực tế (vd "làm để chạy 5 năm → đã chạy 49 năm"), nhỏ cạnh lớn, cũ cạnh mới.
5. **Tìm góc gần gũi với người Việt nếu có thật** (vd lời chào tiếng Việt trên đĩa vàng, "năm 1802, năm nhà Nguyễn thành lập").
   Chỉ dùng khi kiểm chứng được.
6. Câu ngắn, mỗi câu 1 ý; câu đầu ≤ 20 từ; dùng `...` trước điểm nhấn. Video dài: hé lộ trước tối đa 2–3 khoảnh khắc, không lộ đáp án.
7. Không hứa điều video không có, không đưa số liệu chưa kiểm chứng (quy tắc 6, 7).
8. Giữ người xem sau hook: video dài thì **mỗi chương kết bằng một câu kéo sang chương sau**; Shorts thì dòng 2 trên khung tiêu đề
   gợi tò mò, không lộ đáp án (quy tắc 6).

**Hình ảnh hook:**
1. **Mỗi câu (hoặc cụm từ khoá) có 1 hình riêng minh hoạ đúng nghĩa đen**, đổi hình đúng mốc thời gian của câu: nói "xe máy" thì
   thấy xe máy, nói "đĩa vàng" thì thấy đĩa vàng. Không để một hình chung chung kéo qua nhiều câu, không dùng 1 hình cho 2 câu liền nhau.
2. **Cảnh 0–2 giây** phải động, chủ thể rõ, tương phản cao, càng "wow" càng tốt (vũ trụ, drone, thiên nhiên, time-lapse).
   Không mở bằng cảnh đời thường (tay cầm điện thoại, người ngủ) **dù câu thoại nói về đời thường**: lúc đó chọn hình đẩy
   ý câu đó lên mức ngoạn mục (vd "nhắn tin" → bong bóng tin nhắn phóng từ Trái Đất ra vũ trụ).
3. Chủ thể chính ưu tiên **hình thật** (NASA/cơ quan chính phủ, Pexels clip/ảnh theo quy tắc 7); dùng motion graphics cho
   con số, so sánh, bản đồ. Hình gần đúng thì gắn nhãn "ẢNH MINH HOẠ".
4. Con số hiện trên màn hình **đúng lúc được đọc** (kèm beep); chữ trên màn hình 3–5 từ, không chép nguyên câu thoại.
5. Nhịp hình: Shorts ≤ 2,5 giây mỗi cảnh; video dài ≤ 4 giây mỗi lớp hình trong hook.

**Khi gửi kịch bản để duyệt:** phần hook phải trình bày dạng **bảng `# | Lời đọc | Hình ảnh | Chữ`** (Shorts thì ghi
"Cảnh mở 0–2s" + hình cho từng câu trong storyboard). Trước khi gửi, tự kiểm 5 câu:
(1) Câu đầu có khiến người xem dừng lướt không? (2) Có câu hỏi bỏ ngỏ nào được trả lời ở sau không?
(3) Con số lớn đã được quy về thứ quen thuộc chưa? (4) Mỗi câu đã có hình riêng đúng nghĩa đen chưa?
(5) Cảnh 0–2 giây có động và "wow" không?

## 12. Luôn tạo thumbnail cho mọi video (từ 2026-11-30)

Người dùng yêu cầu: **video nào cũng phải có thumbnail tự làm**, kể cả Shorts (video dài đã có yêu cầu ở quy tắc 10).
Làm ngay sau khi render xong mỗi video/batch, trước khi báo hoàn thành hoặc đăng. Video chưa có thumbnail thì chưa coi là xong.
Khuôn mẫu đã duyệt: series `hien-tuong-ky-la-p2` #11–20.

**Shorts: ảnh dọc 1080×1920, dựng bằng `scripts/make_shorts_thumb.py`**
- Bố cục cố định: nhãn series + số tập, dòng chữ trắng 2–3 từ, **chữ vàng rất to** (thường là con số gây sốc), ảnh thật nét
  bo góc ở giữa (nhãn đỏ "ẢNH THẬT · <NƠI>"), hộp đỏ chữ vàng = **dòng 2 khung tiêu đề của video** (gợi tò mò, không lộ đáp án,
  quy tắc 6), dòng ghi nguồn ảnh nhỏ ở đáy. Nền là chính ảnh đó làm mờ và tối đi.
- Ảnh: **ưu tiên ảnh thật đúng sự vật** từ Wikimedia Commons / NASA / NOAA / Pexels, tìm bằng
  `.claude/skills/tao-series-dong-vat/scripts/image_search_sheets.py search ... commons|pexels`, xem contact sheet rồi chọn.
  Không lấy khung hình từ video vì đã dính chữ tiêu đề và phụ đề. Ảnh chỉ gần đúng thì đổi nhãn thành "ẢNH MINH HOẠ".
  Vùng cắt nên rộng ≥ 900 px (script cảnh báo nếu nhỏ hơn).
- Cấu hình mỗi series: `storage/thumbs/<series>/cfg.json` + ảnh gốc cùng thư mục (xem docstring của script).
  Chạy `.venv/bin/python -I scripts/make_shorts_thumb.py storage/thumbs/<series>/cfg.json [số tập ...]`.
  Hộp đỏ 1 dòng thì `"ph": 860`, 2 dòng thì `"ph": 760`.
- Xuất ra cạnh video: `~/Downloads/video-fb/<series>/NN-<slug>.thumb.jpg`. `yt_upload.py` tự đặt làm thumbnail khi đăng
  (YouTube chỉ dùng ảnh này ở bản 16:9: tìm kiếm, đề xuất, trang kênh); `fb_upload_reels.py` tự đặt làm ảnh bìa Reel.
- **Ghép thumbnail vào đầu video (người dùng chọn 2026-11-30):** Shorts feed chỉ lấy ảnh bìa từ khung hình có trong video,
  nên sau khi dựng thumbnail, ghép ảnh vào **0,1 giây (3 khung) đầu video** kèm 0,1 giây lặng để tiếng vẫn khớp, rồi mới đăng:
  `ffmpeg -loop 1 -framerate 30 -t 0.1 -i <thumb.jpg> -f lavfi -t 0.1 -i anullsrc=r=44100:cl=stereo -i <goc.mp4>
  -filter_complex "[0:v]scale=1080:1920,setsar=1,format=yuv420p,fps=30[t];[2:v]setsar=1[m];[t][1:a][m][2:a]concat=n=2:v=1:a=1[v][a]"
  -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 18 -c:a aac -b:a 192k -movflags +faststart <NN-slug.mp4>`
  (cất bản gốc vào `<series>/_goc/`). Sau khi đăng, nhắc người dùng chọn khung đầu tiên làm ảnh thu nhỏ trong app YouTube
  trên điện thoại (không làm được qua API). Video đã đăng cần sửa: `yt_upload.py <series> --delete [--only N]` /
  `fb_upload_reels.py <series> --delete [--only N]` rồi đăng lại.
- **Xem lại ảnh trước khi giao** (ghép contact sheet 10 ảnh rồi đọc): chữ không tràn, không lỗi font (font không có chữ Hán,
  tên tác giả chữ Hán thì viết phiên âm), ảnh đúng chủ đề, panel không để khoảng trống lớn phía dưới.
- **Ghi nguồn:** ảnh CC BY / CC BY-SA bắt buộc ghi tác giả. Thêm dòng `Ảnh thumbnail: <tác giả> · <giấy phép> · <nguồn>` ngay
  sau dòng `Nguồn:` trong mô tả của từng tập ở `<series>-tieu-de.md`.

**Video dài 16:9:** giữ đúng quy tắc 10 (1280×720, `NN-<slug>.thumb.jpg`, < 2 MB).

## 13. Chiến lược tăng trưởng & bật kiếm tiền theo số liệu Analytics (từ 2026-12-01)

Rút ra từ YouTube Analytics 28 ngày (03–30/11/2026, `scripts/yt_analytics.py`): 91,7K lượt xem, 94% từ bảng tin Shorts,
lượt xem trung vị đứng yên ~1K/video suốt 2 tháng dù đăng 20–28 Shorts/tuần; chỉ 0,8 đăng ký, 0,02 chia sẻ, 0,05 bình luận
trên 1.000 lượt xem; video dài (Nokia) 33 lượt xem. **Áp dụng cho mọi video mới; các video đã render/đã hẹn giờ giữ nguyên,
đăng hết hàng chờ rồi mới chuyển sang cách làm mới.** Bổ sung cho quy tắc 6, 7, 10, 11; mâu thuẫn thì theo quy tắc này.

**Mục tiêu kiếm tiền (YPP):** 1.000 đăng ký + **4.000 giờ xem video dài** trong 12 tháng. Giờ xem Shorts không được tính, và
mốc 10 triệu lượt xem Shorts/90 ngày còn cách khoảng 30 lần → **video dài là con đường chính**, Shorts dùng để kéo người đăng ký
và dẫn sang video dài. Mốc 90 ngày (đến 28/02/2027): 700–800 đăng ký, 12–16 video dài, ≥ 1.000 giờ xem video dài.

**A. Chọn chủ đề — chỉ làm nhóm đã được số liệu chứng minh**
- Lượt xem đi theo **tỉ lệ ở lại** (engaged views / views; hệ số tương quan 0,51), gần như không theo % thời lượng đã xem (0,22).
  Nhóm video giữ 63% người xem có trung vị 1.331 lượt xem, nhóm giữ 33% chỉ có 845 lượt và **0 đăng ký**.
- **Ưu tiên** (giữ 65–75% người xem): vũ trụ và hiện tượng thiên nhiên hoành tráng có con số gây sốc (Sao Thổ nổi trên nước,
  cầu vồng tròn, âm thanh lớn nhất lịch sử, cực quang 1859, ảnh Webb), địa danh kỷ lục (Sơn Đoòng, hố sụt 662 m),
  hành vi động vật lạ **có cảnh quay đẹp** (sóc giả chôn hạt, cá voi, voi, hổ trắng).
- **Không làm** (giữ 16–33%): chủ đề đời thường/khó hình dung (độ ẩm, bò cho sữa, bài thử thị giác), động vật hiền không có
  khoảnh khắc kịch tính (gấu trúc ăn tre, hải ly, chim cánh cụt nhịn ăn), tiền bạc, cơ thể nói suông.
- Ưu tiên làm **phần 2 / góc mới cho các video thắng lớn** (sóc, cá voi, voi, cá sấu, cầu vồng, Sơn Đoòng, hổ trắng),
  vẫn phải khác góc khai thác (quy tắc 7).
- Mỗi topic trong `<series>_topics.json` có thêm 2 trường bắt buộc: `"nhom"` (`vu-tru|thien-nhien|dong-vat|dia-danh|ky-luc`)
  và `"canh_mo"` (mô tả cảnh 0–2 giây: động, chủ thể rõ, "wow"). **Chưa tìm được cảnh mở mạnh thì đổi chủ đề.**

**B. Kéo người xem tương tác và đăng ký**
- Câu hỏi CTA cuối video (quy tắc 1) viết dạng **chọn A/B hoặc đoán số, trả lời được trong 1–2 từ**
  (vd "Bạn đoán Sao Thổ hay Sao Mộc nổi được? Bình luận 1 hoặc 2!"), không hỏi chung chung kiểu "Bạn có muốn...?".
- Câu theo dõi cuối nêu **lời hứa của series** (vd "Theo dõi để mỗi ngày thêm 1 kỷ lục vũ trụ!"), vẫn ≤ 12 từ.
- Khi đăng: ghim bình luận đáp án/câu hỏi phụ; trả lời bình luận trong 24 giờ đầu.

**C. Nhịp đăng Shorts:** 2 Shorts/ngày (`yt_upload.py` mặc định `--slots 11:00,19:00`). Thời gian tiết kiệm được dồn sang video dài.

**D. Video dài (bổ sung quy tắc 10)**
- **Chỉ làm chủ đề cùng nhóm với Shorts** (vũ trụ, thiên nhiên, kỷ lục Trái Đất, động vật). Không làm kinh doanh/công nghệ
  (bài học Nokia: 33 lượt xem vì lệch khán giả).
- Thử 3 dạng, mỗi dạng 2–3 video rồi so sánh: (1) **tổng hợp mở rộng** (10–15 chủ đề Shorts tốt nhất, viết lại sâu hơn,
  có đoạn chuyển, **không** ghép nguyên Shorts dọc), (2) **phim tài liệu 1 chủ đề** (Voyager, Sơn Đoòng...), (3) **bảng xếp hạng**
  "Top 10 ...". Tiêu đề chứa từ khoá người ta hay tìm (tìm kiếm đã đem về 4% lượt xem của kênh).
- Mỗi video dài: chọn 3–5 Shorts cùng chủ đề và **gắn "Video liên quan" trỏ về video dài** (làm tay trong Studio/app; API không hỗ trợ).
  Nhắc người dùng làm việc này sau khi đăng.
- Có thể đổi 1–2 Shorts/tuần thành **teaser của video dài** (câu cuối: "Bản đầy đủ có trên kênh!").

**E. Giảm rủi ro bị từ chối khi xét duyệt YPP** (chính sách "nội dung không chân thực / sản xuất hàng loạt")
- Không đăng video gần trùng nhau; đa dạng khuôn (hook_type, cấu trúc, dạng video dài).
- Video dài phải có phần phân tích và kể chuyện riêng, không chỉ đọc lại dữ kiện; ghi nguồn đầy đủ.
- Đề xuất với người dùng **tự đọc lồng tiếng cho video dài** (ít nhất phần mở đầu) khi đến gần mốc xét duyệt.

**F. Công cụ bắt buộc**
- **Trước khi dựng** (sau khi viết topics.json): `.venv/bin/python -I scripts/check_topics.py <series>_topics.json`.
  Phải hết LỖI (độ dài, câu đầu ≤ 20 từ, câu theo dõi ≤ 12 từ, câu hỏi CTA, từ nhạy cảm, highlight có trong kịch bản,
  `nhom`, `canh_mo`, ≥ 3 hook_type, ≤ 2 khuôn "Nếu..."). CẢNH BÁO thì xem lại, có lý do thì giữ.
- **Mỗi thứ Hai**: `.venv/bin/python scripts/yt_analytics.py --days 28` → đọc BẢNG MỤC TIÊU (tỉ lệ ở lại trung vị ≥ 60%,
  đăng ký ≥ 2 / chia sẻ ≥ 0,5 / bình luận ≥ 0,5 trên 1.000 lượt xem, tiến độ YPP) và danh sách video giữ người xem kém nhất,
  rồi cập nhật mục A nếu xuất hiện nhóm chủ đề mới mạnh/yếu. Không kết luận từ 1 video (quy tắc 7: đo sau 72 giờ).

## 14. Quy trình làm video: tab Opus viết, tab Sonnet dựng (từ 2026-12-01)

Người dùng luôn làm với **2 tab**: tab **Opus** chỉ chọn chủ đề, viết kịch bản (chờ duyệt) và viết **hướng dẫn dựng chi tiết**, rồi dừng;
tab **Sonnet** thu giọng, dựng, làm thumbnail, file tiêu đề và đăng. Ở tab Opus không chạy TTS/dựng/đăng; ở tab Sonnet không sửa lời thoại.

| | Tab Opus (kịch bản + hướng dẫn) | Tab Sonnet (dựng + đăng) |
|---|---|---|
| Shorts | skill `kich-ban-video-ngan` → `<series>_topics.json` (có `canh` cho từng câu) + `<series>-kich-ban-chi-tiet.md` (`scripts/make_handoff.py`) | skill `dung-video-ngan` (bắt đầu bằng `scripts/series_status.py <series>`) |
| Video dài | skill `kich-ban-video-dai` → `<slug>-kich-ban.md` theo mẫu `.claude/skills/kich-ban-video-dai/references/kich-ban-mau.md` (có 🎬/🔤 từng đoạn + mục "Hướng dẫn dựng") | skill `dung-video-dai` (khung `scripts/new_long_video.py <NN> <slug>`) |

- Kết thúc ở tab Opus luôn đưa người dùng đoạn lệnh ngắn để dán sang tab Sonnet. Tab Sonnet gặp cảnh không tìm được / lời có vấn đề
  thì ghi lại và báo, người dùng mang về tab Opus sửa.
- Skill cũ `tao-series-dong-vat` đã gộp vào 2 skill Shorts; thư mục `.claude/skills/tao-series-dong-vat/scripts/` + `references/agent_brief.md` vẫn là bộ công cụ dựng Shorts.
- Không để 2 phiên cùng dựng 1 series.
- **Tiết kiệm token (từ 2026-12-01):** tab Opus chỉ viết kịch bản + hướng dẫn dựng, trong đó phần hình ghi **query tiếng Anh + mô tả hình cần có + điều cần tránh + phương án dự phòng**; KHÔNG tự tìm/tải/xem contact sheet ảnh, clip. Tab Sonnet tìm và chọn hình.

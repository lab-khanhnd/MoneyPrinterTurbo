# Bổ sung cho series "Sự thật kỳ vĩ" (2026-11-04) — đọc SAU agent_brief.md

Lý do: phân tích kênh 2026-11-04 cho thấy video giữ chân tốt (40-66% "Stayed to watch") đều mở bằng cảnh NGOẠN MỤC
(Trái Đất từ vũ trụ, thợ lặn dưới biển). Video flop (10-24%) mở bằng cảnh đời thường: tay cầm điện thoại, người ngồi/ngủ,
đôi tay, tế bào đồ hoạ. Vì vậy:

1. **Cảnh 0-2 giây = cảnh ngoạn mục nhất của cả video**, đúng chủ thể (xem trường `opening` của topic). Rõ chủ thể ngay
   khung đầu, có chuyển động mạnh/đẹp. Ưu tiên clip 4K, màu rực, tương phản cao. Tìm riêng 2-3 query chỉ cho cảnh mở.
2. **Cấm trong cả video**: cảnh cận tay, người cầm điện thoại, người ngồi văn phòng, người ngủ, stock người mẫu cười
   vào máy, đồ hoạ tế bào/3D rẻ tiền. Khi lời thoại nói "nhiều người nghĩ...", dùng cảnh thiên nhiên/động vật liên quan
   chứ không dùng cảnh người.
3. Cảnh cần "kỳ vĩ": ưu tiên flycam/timelapse/slow-motion của thiên nhiên. Lời thoại nói số liệu trừu tượng
   (vd "27 triệu tấn", "450 triệu năm") → dùng cảnh rộng hùng vĩ của chủ thể, không dùng đồ thị/chữ.
4. Kiểm tra cuối bằng grid dày hơn: `fps=1/1.5,scale=180:320,tile=8x4` (grid 6 giây từng bỏ sót cảnh sai). Soát thêm:
   chữ/biển hiệu/logo, lịch hoặc năm trên màn hình mâu thuẫn với lời thoại, clip AI/hoạt hình.
5. Chủ đề không phải con vật: "con vật chính" trong agent_brief.md hiểu là "chủ thể chính" (tia sét, hang động, cực quang,
   núi lửa, sa mạc, đỉnh núi, bầu trời sao).
6. Riêng #3 Sơn Đoòng: Pexels/Pixabay có thể có rất ít cảnh đúng hang Sơn Đoòng; thử "son doong", "hang son doong",
   "giant cave sunlight", "cave jungle sunbeam", "cave clouds". Cảnh hang khác chỉ dùng khi trông giống (hang khổng lồ, có
   nắng rọi/rừng trong hang); không dùng hang có lối đi bê tông, đèn màu du lịch, người chụp ảnh tự sướng.
7. Mẹo vận hành (từ agent #1): truyền CAND_DIR tuyệt đối cho build_storyboard.py; khi tạo grid kiểm tra thêm
   `-reinit_filter 0` trước `-i` (thiếu nó grid chỉ ra cuối video); pixabay_search_sheets.py hôm nay lỗi JSON → chỉ dùng Pexels.

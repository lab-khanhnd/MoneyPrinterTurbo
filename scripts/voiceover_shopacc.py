"""Lồng tiếng Edge TTS (miễn phí) + nhạc nền xoay vòng cho các video slide ai-shopacc.

Video gốc (không tiếng) nằm ở storage/shopacc/goc. Mỗi video có 5 cảnh độ dài cố định
(theo template.html): hook 3.4s, nhóm 2.6s, danh sách 5.2 + 0.32*n s, đối tượng 6.2s, CTA 6.5s.
Hook + nhóm đọc chung một câu; mỗi câu đặt đúng vào đầu cảnh, câu nào dài hơn cảnh thì
tăng tốc (atempo) cho vừa. Nhạc nền xoay vòng theo resource/songs/*.mp3, tự nhỏ đi khi có lời.

    .venv/bin/python scripts/voiceover_shopacc.py [slug ...]
"""
import glob
import os
import shutil
import subprocess
import sys
import time

import edge_tts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "storage/shopacc/goc")
WORK = os.path.join(ROOT, "storage/shopacc/work")
DST = "/Users/duykhanhnguyen/Workspace/Caerux/AI/ai-shopacc/video/out"
SONGS = sorted(glob.glob(os.path.join(ROOT, "resource/songs/*.mp3")))
VOICE = "vi-VN-NamMinhNeural"
RATE = "+12%"
LEAD = 0.15  # chờ một chút sau khi chuyển cảnh rồi mới đọc
TAIL = 0.25  # chừa khoảng lặng trước cảnh tiếp theo

CTAS = [
    "Cần tài khoản giá rẻ? Nhắn dép lào ở trang cá nhân, hoặc vào nhóm để được hỗ trợ nhé!",
    "Muốn dùng mà tiết kiệm? Nhắn dép lào ở trang cá nhân, hoặc vào nhóm để được hỗ trợ ngay!",
]

# slug -> (số mục trong danh sách, [mở đầu, danh sách, đối tượng])
VIDEOS = {
    "01-chat-ai": (10, [
        "Đi học, đi làm mà chưa có trợ lý AI là thiệt lắm đó! Mở màn là nhóm Chat AI.",
        "ChatGPT, Claude, Gemini, Grok, Perplexity... muốn dùng AI nào cũng có.",
        "Tóm tắt bài, viết báo cáo, lên ý tưởng content, trả lời khách, đều nhanh hơn hẳn.",
    ]),
    "02-lap-trinh": (11, [
        "Không biết code mà vẫn tự làm được web? Có AI là được hết!",
        "Cursor, GitHub Copilot, Windsurf cho dân code. Lovable, Replit dựng web chỉ bằng lời nói.",
        "Lập trình viên code nhanh gấp đôi, sinh viên IT làm đồ án nhẹ cả người.",
    ]),
    "03-anh-video": (14, [
        "Làm TikTok, bán hàng online mà chưa dùng AI tạo video thì phí lắm!",
        "Midjourney tạo ảnh, Kling và Runway dựng video, CapCut với Canva chỉnh sửa trong vài phút.",
        "Ảnh sản phẩm đẹp không cần studio, video ra đều tay, không lo watermark.",
    ]),
    "04-giong-noi-am-nhac": (5, [
        "Ngại nói trước camera? Cứ để AI đọc thay bạn!",
        "ElevenLabs đọc như người thật, Suno viết lời là ra bài hát, HeyGen tạo video avatar.",
        "Làm video review không cần thu âm, bán khoá học không cần lên hình.",
    ]),
    "05-thiet-ke": (4, [
        "Designer, sinh viên kiến trúc ơi, phần mềm bản quyền đây rồi!",
        "Adobe, Figma, AutoCAD, thêm kho Freepik, đủ bộ mà giá lại dễ thở.",
        "Thiết kế đồ hoạ, làm đồ án, làm UI UX hay chạy quảng cáo, đều dùng được ngay.",
    ]),
    "06-van-phong": (11, [
        "Ngày nào cũng tăng ca vì slide với báo cáo? Thử bộ công cụ này xem!",
        "Gamma gõ chủ đề là có slide, Notion sắp xếp công việc, Grammarly sửa tiếng Anh giúp bạn.",
        "Dân văn phòng, giáo viên hay chủ doanh nghiệp nhỏ, đều xong việc trước giờ về.",
    ]),
    "07-hoc-tap": (7, [
        "Muốn học thêm kỹ năng mà khoá học thì đắt quá? Có cách rồi đây!",
        "Coursera, Udemy có chứng chỉ quốc tế, Duolingo học ngoại ngữ, Quizlet ôn thi siêu nhanh.",
        "Học sinh ôn thi, người đi làm lấy chứng chỉ, ai cũng học thả ga.",
    ]),
    "08-giai-tri": (11, [
        "Xem phim, nghe nhạc mà cứ bị quảng cáo chen ngang? Khó chịu lắm đúng không!",
        "Spotify, YouTube Premium, HBO Max, FPT Play, VieON, cả Xbox Game Pass cũng có.",
        "Mọt phim, fan bóng đá, người mê nhạc hay game thủ, ai cũng có gói hợp.",
    ]),
    "09-mang-xa-hoi": (10, [
        "Muốn có tích xanh như người nổi tiếng? Dễ hơn bạn nghĩ đấy!",
        "Meta Verified, X Premium, LinkedIn, Telegram, Discord Nitro, cả Locket Gold cũng có luôn.",
        "Tăng uy tín cho KOL, nổi bật khi tìm việc, hay đơn giản là chơi Locket cho vui.",
    ]),
    "10-vpn-bao-mat": (14, [
        "Dùng wifi quán cà phê, liệu có an toàn không? Xem ngay nhóm bảo mật nhé!",
        "ExpressVPN, NordVPN, Surfshark, Proton giúp ẩn danh, Kaspersky chặn virus, mã độc.",
        "Không lo lộ mật khẩu, dùng được app bị chặn vùng, bảo vệ cả gia đình.",
    ]),
}


def duration(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path,
    ])
    return float(out)


def tts(text, path):
    if os.path.exists(path):
        return
    for attempt in range(20):  # Edge hay trả NoAudioReceived ngẫu nhiên
        try:
            edge_tts.Communicate(text, VOICE, rate=RATE).save_sync(path + ".part")
            os.replace(path + ".part", path)
            return
        except edge_tts.exceptions.EdgeTTSException as e:
            print(f"  thử lại ({type(e).__name__})")
            time.sleep(2 + min(attempt, 6))
    raise RuntimeError(f"TTS thất bại: {text}")


def make_video(index, slug, n_items, lines):
    lens = [3.4 + 2.6, 5.2 + n_items * 0.32, 6.2, 6.5]
    texts = lines + [CTAS[index % len(CTAS)]]
    song = SONGS[index % len(SONGS)]
    work = os.path.join(WORK, slug)
    os.makedirs(work, exist_ok=True)
    src = os.path.join(SRC, f"{slug}.mp4")
    total = duration(src)

    inputs = ["-i", src, "-stream_loop", "-1", "-i", song]
    filters, start = [], 0.0
    for i, (text, length) in enumerate(zip(texts, lens)):
        raw = os.path.join(work, f"s{i + 1}.mp3")
        tts(text, raw)
        d = duration(raw)
        room = length - LEAD - TAIL
        tempo = max(1.0, d / room)
        flag = " !" if tempo > 1.2 else ""
        print(f"  câu {i + 1}: {d:.2f}s / {room:.2f}s{f' -> x{tempo:.2f}' if tempo > 1 else ''}{flag}")
        inputs += ["-i", raw]
        delay = int((start + LEAD) * 1000)
        filters.append(f"[{i + 2}:a]atempo={tempo:.3f},adelay={delay}|{delay}[a{i}]")
        start += length

    mix = "".join(f"[a{i}]" for i in range(len(texts)))
    filters += [
        f"{mix}amix=inputs={len(texts)}:normalize=0,volume=1.5,apad=whole_dur={total:.3f},"
        f"atrim=0:{total:.3f},aformat=sample_rates=44100:channel_layouts=stereo,asplit[v][k]",
        # Nhạc nền ~0,3 ở khoảng lặng, tự nhỏ đi khi có lời (sidechain), fade vào/ra
        f"[1:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,volume=0.3,"
        f"afade=t=in:d=0.5,afade=t=out:st={total - 1.5:.3f}:d=1.5,"
        "aformat=sample_rates=44100:channel_layouts=stereo[b]",
        "[b][k]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300[bd]",
        "[v][bd]amix=inputs=2:normalize=0:duration=first[aout]",
    ]
    tmp = os.path.join(work, f"{slug}.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", *inputs,
        "-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}",
        "-movflags", "+faststart", tmp,
    ], check=True)
    shutil.copyfile(tmp, os.path.join(DST, f"{slug}.mp4"))
    print(f"✓ {slug}.mp4  nhạc: {os.path.basename(song)}")


if __name__ == "__main__":
    only = sys.argv[1:]
    for index, (slug, (n, lines)) in enumerate(VIDEOS.items()):
        if not only or slug in only:
            print(slug)
            make_video(index, slug, n, lines)

"""Bước 1 của quy trình CLAUDE.md mục 6: tạo audio.mp3 + subtitle.srt cho cả series (stop_at="subtitle").

Cách dùng (chạy từ thư mục gốc dự án):
    .venv/bin/python -I generate_audio_batch.py <ten-series>_topics.json <ten-series>_result.json bgm1.mp3 bgm2.mp3 ...

topics.json: list {"n", "slug", "t1", "t2", "script", ...}. Danh sách bgm lấy theo `ls resource/songs/*.mp3`
tại thời điểm chạy, gán xoay vòng theo thứ tự video. Giọng đọc cũng xoay vòng theo VOICES (Gemini TTS,
giọng Nam, xen kẽ Bắc / Nam — quy tắc 5 trong CLAUDE.md). Kết quả (task_id, bgm, t1/t2) ghi dần vào result.json
trong thư mục dự án để không mất khi /tmp bị xoá.
"""
import sys, os, json
PROJECT_DIR = "/Users/duykhanhnguyen/Workspace/Caerux/AI/MoneyPrinterTurbo"
sys.path.insert(0, PROJECT_DIR); os.chdir(PROJECT_DIR)
from cli import parse_args, build_video_params, prepare_cli_files
from app.services import task as tm
from app.utils import utils
from app.config import config

# edge_tts_timeout là giới hạn TỔNG thời gian stream; audio ~70s trên mạng chậm vượt 60s.
config.app["edge_tts_timeout"] = 240
# Gemini: Charon (trầm) / Puck (sáng); hậu tố -Bac / -Nam chọn chỉ dẫn giọng vùng miền trong voice.py.
VOICES = ["gemini:Charon-Bac", "gemini:Puck-Nam", "gemini:Puck-Bac", "gemini:Charon-Nam"]
topics_path, result_path, bgms = sys.argv[1], sys.argv[2], sys.argv[3:]
topics = json.load(open(topics_path))
res = []
for i, x in enumerate(topics):
    bgm = bgms[i % len(bgms)]
    voice_name = x.get("voice") or VOICES[i % len(VOICES)]  # topic có thể chỉ định giọng để nối tiếp vòng xoay
    args = parse_args(["--video-subject", x["slug"], "--video-script", x["script"], "--video-terms", "animal", "--stop-at", "subtitle"])
    params = build_video_params(args); params.voice_rate = 1.1; params.voice_name = voice_name
    prepare_cli_files(params, stop_at="subtitle")
    tid = None
    for attempt in range(4):
        cand = utils.get_uuid()
        r = tm.start(task_id=cand, params=params, stop_at="subtitle", allow_server_file_input=True)
        if r.get("state") != tm.const.TASK_STATE_FAILED and os.path.exists(f"storage/tasks/{cand}/subtitle.srt"):
            tid = cand; break
        print(f"RETRY {x['n']} {r.get('error')}", flush=True)
    print(f"{'SUCCESS' if tid else 'FAILED'} {x['n']} {tid}", flush=True)
    res.append({"index": x["n"], "subject": x["slug"], "task_id": tid, "bgm": bgm, "voice": voice_name, "t1": x["t1"], "t2": x["t2"],
                "status": "audio_done" if tid else "audio_failed"})
    json.dump(res, open(result_path, "w"), ensure_ascii=False, indent=1)
print("ALLDONE", flush=True)

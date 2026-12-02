"""Template: render một series 10 video bằng kịch bản tự viết, bỏ qua Gemini.

Cách dùng: copy file này ra một đường dẫn scratch, điền SERIES_NAME và TOPICS
(mỗi topic có subject/script/terms đã viết ở Bước 2 của SKILL.md), rồi chạy:

    cd /Users/duykhanhnguyen/Workspace/Caerux/AI/MoneyPrinterTurbo
    .venv/bin/python /path/to/filled_in_script.py > /tmp/<series>.log 2>&1 &

Không sửa PROJECT_DIR nếu vẫn làm việc trong đúng project này.
"""

import sys, time, json, os

PROJECT_DIR = "/Users/duykhanhnguyen/Workspace/Caerux/AI/MoneyPrinterTurbo"
sys.path.insert(0, PROJECT_DIR)
os.chdir(PROJECT_DIR)

from cli import parse_args, build_video_params, prepare_cli_files
from app.services import task as tm
from app.utils import utils

# Tên series, dùng để đặt tên file log/summary — không ảnh hưởng đến pipeline.
SERIES_NAME = "TEN_SERIES_O_DAY"

# Điền đúng 10 (hoặc bao nhiêu tuỳ ý) chủ đề đã viết ở Bước 2.
# "terms" là chuỗi 1 dòng, các cụm từ khoá cách nhau bằng dấu phẩy.
TOPICS = [
    {
        "index": 1,
        "subject": "Chủ đề ngắn gọn — đây chỉ để log, không ảnh hưởng nội dung video",
        "terms": "keyword one,keyword two,keyword three,keyword four,keyword five",
        "script": (
            "<Sự thật gây sốc nhất> ... (toàn bộ kịch bản đã viết, kết thúc bằng câu hỏi CTA "
            "và câu kêu gọi like/subscribe theo đúng SKILL.md)"
        ),
    },
    # ... thêm các topic còn lại
]

TRANSIENT_MARKERS = (
    "503", "unavailable", "overloaded", "high demand", "rate limit", "429",
    "timeout", "timed out", "synthesize audio", "connectivity",
)

results = []
for topic in TOPICS:
    i = topic["index"]
    subject = topic["subject"]
    argv = [
        "--video-subject", subject,
        "--video-script", topic["script"],
        "--video-terms", topic["terms"],
        "--stop-at", "video",
    ]
    args = parse_args(argv)
    params = build_video_params(args)
    prepare_cli_files(params, stop_at="video")

    attempt = 0
    max_attempts = 10
    delay = 20
    task_id = None
    while True:
        attempt += 1
        task_id = utils.get_uuid()
        print(f"=== [{i}/{len(TOPICS)}] attempt {attempt} task_id={task_id} subject={subject[:50]!r} ===", flush=True)
        try:
            result = tm.start(task_id=task_id, params=params, stop_at="video", allow_server_file_input=True)
        except Exception as e:
            result = {"state": "FAILED", "error": f"{type(e).__name__}: {e}"}

        state = result.get("state") if isinstance(result, dict) else None
        error = str(result.get("error", "")) if isinstance(result, dict) else ""

        if state != tm.const.TASK_STATE_FAILED:
            print(f"SUCCESS [{i}/{len(TOPICS)}] task_id={task_id}", flush=True)
            results.append({"index": i, "subject": subject, "task_id": task_id, "status": "success"})
            break

        is_transient = any(m in error.lower() for m in TRANSIENT_MARKERS)
        if is_transient and attempt < max_attempts:
            print(f"transient error, retrying in {delay}s: {error[:200]}", flush=True)
            time.sleep(delay)
            delay = min(int(delay * 1.3), 90)
            continue
        else:
            print(f"FAILED [{i}/{len(TOPICS)}] task_id={task_id} error={error[:400]}", flush=True)
            results.append({"index": i, "subject": subject, "task_id": task_id, "status": "failed", "error": error})
            break

print("=== BATCH SUMMARY ===", flush=True)
print(json.dumps(results, ensure_ascii=False, indent=2), flush=True)

summary_path = os.path.join(PROJECT_DIR, f"{SERIES_NAME}_result.json")
with open(summary_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print(f"summary written to {summary_path}", flush=True)

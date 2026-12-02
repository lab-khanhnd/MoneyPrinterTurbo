"""(Tuỳ chọn) in bảng "Danh sách ảnh/clip" có LINK từ các ảnh đã chọn trên contact sheet của tim_hinh.py.

  bang_hinh.py <cand_dir> <chon.tsv>  > bang.md
chon.tsv mỗi dòng: <tên file trong assets/> TAB <tên sheet, vd pv_volcano_eruption> TAB <số ô> TAB <dùng ở đâu>
Cột "Link": [trang] = trang nguồn để kiểm giấy phép, [tải] = link tải thẳng bản lớn. tai_hinh.py đọc đúng bảng này.
"""
import sys, json, re
cand, tsv = sys.argv[1], sys.argv[2]
print("| Tên file trong assets/ | Nguồn | Link | Tác giả · giấy phép | Dùng ở |\n|---|---|---|---|---|")
for line in open(tsv, encoding="utf-8"):
    if not line.strip() or line.startswith("#"): continue
    name, js, i, use = (line.rstrip("\n").split("\t") + [""])[:4]
    it = json.load(open(f"{cand}/{js}.json"))[int(i)]; src = js.split("_")[0]
    dl = re.sub(r"\?utm_source=.*$", "", it["dl"])
    if src == "pv": s = f"Pexels clip {it['id']} ({it['dur']}s, {it['w']}×{it['h']})"; who = f"{it['author']} · Pexels License"
    elif src == "pi": s = f"Pexels ảnh {it['id']} ({it['w']}×{it['h']})"; who = f"{it['author']} · Pexels License"
    elif src == "ci": s = f"Commons `{it['title'][5:]}` ({it['w']}×{it['h']})"; who = f"{it['author']} · {it['lic']}"
    else: s = f"NASA `{it['nasa_id']}` ({it['title'][:40]})"; who = "NASA · PD"
    print(f"| `{name}` | {s} | [trang]({it['page']}) · [tải]({dl}) | {who} | {use} |")

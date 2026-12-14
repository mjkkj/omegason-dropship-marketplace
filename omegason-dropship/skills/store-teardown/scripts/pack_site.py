#!/usr/bin/env python3
"""Đóng gói báo cáo để publish: chỉ copy ảnh/video mà index.html thật sự dùng.

Dùng:  python3 -I pack_site.py <index.html> <img_dir> <site_dir> [--vid <vid_dir>] [--max 560]

- Quét index.html tìm mọi "img/<name>.jpg" và "vid/<name>.mp4" (kể cả trong JS),
  nén lại ảnh (560px, q74) vào <site_dir>/img, copy video vào <site_dir>/vid.
- Ghi <site_dir>/files.json = [{"as":..., "path":...}] để đưa thẳng vào
  mcp__claude-artifacts__publish_files.
- In ra tên ảnh được tham chiếu nhưng không tìm thấy -> sửa trước khi publish.
Ảnh được nhận khi HTML/JS có 'img/<name>.jpg' hoặc chuỗi trần '<name>' trùng tên file
trong <img_dir>. Đừng ghép tên từ mảnh (vd 'ad_'+id) — script không đoán được.
"""
import json, os, re, shutil, sys
from PIL import Image

def main():
    a = sys.argv[1:]
    if len(a) < 3:
        sys.exit(__doc__)
    html, imgd, site = a[:3]
    vidd = a[a.index("--vid") + 1] if "--vid" in a else None
    mx = int(a[a.index("--max") + 1]) if "--max" in a else 560
    t = open(html).read()
    os.makedirs(f"{site}/img", exist_ok=True)
    shutil.copy(html, f"{site}/index.html")
    files = [{"as": "index.html", "path": os.path.abspath(f"{site}/index.html")}]
    missing = []
    names = set(re.findall(r"img/([A-Za-z0-9_.-]+?)\.jpg", t))
    # Tên ảnh viết trần trong JS (vd I('best_abc')) cũng được tính nếu có file trùng tên.
    have = {f[:-4] for f in os.listdir(imgd) if f.endswith(".jpg")}
    names |= {q for q in re.findall(r"['\"]([A-Za-z0-9_.-]+)['\"]", t) if q in have}
    for n in sorted(names):
        src = f"{imgd}/{n}.jpg"
        if not os.path.exists(src):
            missing.append(n); continue
        im = Image.open(src); im.thumbnail((mx, mx * 2))
        im.save(f"{site}/img/{n}.jpg", "JPEG", quality=74, optimize=True, progressive=True)
        files.append({"as": f"img/{n}.jpg", "path": os.path.abspath(f"{site}/img/{n}.jpg")})
    for n in sorted(set(re.findall(r"vid/([A-Za-z0-9_.-]+?)\.mp4", t))):
        src = f"{vidd}/{n}.mp4" if vidd else None
        if not src or not os.path.exists(src):
            missing.append("vid/" + n); continue
        os.makedirs(f"{site}/vid", exist_ok=True)
        shutil.copy(src, f"{site}/vid/{n}.mp4")
        files.append({"as": f"vid/{n}.mp4", "path": os.path.abspath(f"{site}/vid/{n}.mp4")})
    json.dump(files, open(f"{site}/files.json", "w"), indent=0)
    size = sum(os.path.getsize(f["path"]) for f in files)
    print(f"{len(files)} files, {size/1e6:.1f} MB -> {site}/files.json")
    if missing:
        print("THIẾU:", missing)

if __name__ == "__main__":
    main()

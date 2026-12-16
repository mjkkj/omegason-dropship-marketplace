#!/usr/bin/env python3
"""Tải ảnh song song, resize + nén JPEG để nhúng vào báo cáo artifact.

Dùng:  python3 -I fetch_images.py <manifest.tsv> <img_dir> [--max 720]
manifest.tsv: mỗi dòng "name<TAB>url" (dòng bắt đầu bằng # bị bỏ qua).
Tên file ra: <img_dir>/<name>.jpg. Bỏ qua file đã có. In ra các ảnh lỗi.

Mẹo URL ảnh Shopify: thêm ?width=800 (hoặc &width=800) để tải bản nhỏ.
Ảnh quảng cáo WinningHunter: https://media.winninghunter.com/metalibrary/image/<hash>.jpg
"""
import concurrent.futures as cf, io, os, subprocess, sys
from PIL import Image

def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    man, out = a[0], a[1]
    mx = int(a[a.index("--max") + 1]) if "--max" in a else 720
    os.makedirs(out, exist_ok=True)
    jobs = []
    for line in open(man):
        if not line.strip() or line.startswith("#"):
            continue
        name, url = line.rstrip("\n").split("\t")[:2]
        jobs.append((name, url))

    def one(j):
        name, url = j
        path = f"{out}/{name}.jpg"
        if os.path.exists(path):
            return name, True
        b = subprocess.run(["curl", "-s", "-m", "60", "-A", "Mozilla/5.0", "-L", url], capture_output=True).stdout
        try:
            im = Image.open(io.BytesIO(b)).convert("RGB")
            im.thumbnail((mx, mx * 2))
            im.save(path, "JPEG", quality=78, optimize=True, progressive=True)
            return name, True
        except Exception as e:
            return name, f"ERR {e} ({len(b)} bytes)"

    bad = 0
    with cf.ThreadPoolExecutor(10) as ex:
        for name, ok in ex.map(one, jobs):
            if ok is not True:
                bad += 1
                print(name, ok)
    print(f"done {len(jobs)} | lỗi {bad}")

if __name__ == "__main__":
    main()

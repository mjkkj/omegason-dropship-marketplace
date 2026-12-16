#!/usr/bin/env python3
"""Kéo dữ liệu công khai của một store Shopify qua các endpoint JSON mở.

Dùng:  python3 -I shopify_pull.py <domain> <raw_dir> [--pages 4] [--sample 30]

Ghi vào <raw_dir>:
  products_p<N>.json      sản phẩm mới nhất (Shopify trả theo thứ tự mới -> cũ), 250/trang
  collections.json        TOÀN BỘ collection (gộp mọi trang) kèm products_count
  best_<handle>.json      tới 250 sp của mỗi collection có tên kiểu best/top/trending/popular
  type_<handle>.json      mẫu <sample> sp của các collection lớn nhất (đại diện từng dòng sp)
  pull_log.txt            URL đã gọi + HTTP code

Chỉ đọc dữ liệu công khai mà storefront tự phát ra; không đăng nhập, không vượt rào.
Nếu host bị proxy chặn: thêm domain + cdn.shopify.com vào allowlist môi trường.
"""
import json, os, re, subprocess, sys, time

def get(url, log):
    r = subprocess.run(["curl", "-s", "-m", "60", "-A", "Mozilla/5.0", "-L",
                        "-w", "\n%{http_code}", url], capture_output=True)
    body, _, code = r.stdout.rpartition(b"\n")
    log.write(f"{code.decode()} {url}\n")
    try:
        return json.loads(body)
    except Exception:
        return None

def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    dom = re.sub(r"^https?://", "", a[0]).strip("/")
    out = a[1]
    pages = int(a[a.index("--pages") + 1]) if "--pages" in a else 4
    sample = int(a[a.index("--sample") + 1]) if "--sample" in a else 30
    os.makedirs(out, exist_ok=True)
    log = open(os.path.join(out, "pull_log.txt"), "a")
    base = f"https://{dom}"

    n_prod = 0
    for p in range(1, pages + 1):
        d = get(f"{base}/products.json?limit=250&page={p}", log)
        ps = (d or {}).get("products", [])
        if not ps:
            break
        json.dump(d, open(f"{out}/products_p{p}.json", "w"))
        n_prod += len(ps)
        time.sleep(0.5)

    cols = []
    for p in range(1, 41):
        d = get(f"{base}/collections.json?limit=250&page={p}", log)
        cs = (d or {}).get("collections", [])
        if not cs:
            break
        cols += cs
        time.sleep(0.3)
    json.dump({"collections": cols}, open(f"{out}/collections.json", "w"))

    best = [c for c in cols if re.search(r"(^|-)(best|bestsellers?|top|trending|popular|most-loved)(-|$)", c["handle"])]
    for c in best[:6]:
        d = get(f"{base}/collections/{c['handle']}/products.json?limit=250", log)
        if d and d.get("products"):
            json.dump(d, open(f"{out}/best_{c['handle']}.json", "w"))

    big = sorted(cols, key=lambda c: -(c.get("products_count") or 0))
    skip = re.compile(r"^(all|frontpage|best|top|new|sale)")
    picked = [c for c in big if not skip.search(c["handle"])][:15]
    for c in picked:
        d = get(f"{base}/collections/{c['handle']}/products.json?limit={sample}", log)
        if d and d.get("products"):
            json.dump(d, open(f"{out}/type_{c['handle']}.json", "w"))
        time.sleep(0.3)

    print(f"products(newest): {n_prod} | collections: {len(cols)} | best-type: {[c['handle'] for c in best[:6]]}")
    print(f"type samples: {[c['handle'] for c in picked]}")
    if not n_prod and not cols:
        print("Không lấy được gì: store có thể không phải Shopify, đã tắt JSON, hoặc bị proxy chặn (xem pull_log.txt).")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Tóm tắt các tín hiệu kinh doanh từ dữ liệu shopify_pull.py đã kéo.

Dùng:  python3 -I catalog_stats.py <raw_dir> [--best best_<handle>.json]

In ra (đủ để viết mục Sản phẩm / Ngách / Đang lên):
  - Collection lớn nhất (products_count) -> quy mô từng dòng sp
  - product_type, vendor, option names, bậc giá + compare_at
  - Lịch tạo sp theo ngày (phát hiện "đợt tung hàng")
  - Tag theo tiền tố (launch-*, *test*, theme/state/...) -> giải mã quy trình nội bộ
  - Collection bán chạy: giá theo nhóm test A/B, ngày tạo, tag chủ đề phổ biến
"""
import collections as C, glob, json, os, re, sys

def tags(p):
    t = p.get("tags", [])
    return t if isinstance(t, list) else [x.strip() for x in t.split(",") if x.strip()]

def price(p):
    v = p.get("variants") or [{}]
    return v[0].get("price"), v[0].get("compare_at_price")

def load(f):
    try:
        return json.load(open(f)).get("products", [])
    except Exception:
        return []

def show(title, counter, n=25):
    print(f"\n## {title}")
    for k, v in counter.most_common(n):
        print(f"  {v:>6}  {k}")

def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    raw = a[0]
    cols = json.load(open(f"{raw}/collections.json")).get("collections", [])
    print(f"# Collections: {len(cols)}")
    for c in sorted(cols, key=lambda c: -(c.get("products_count") or 0))[:40]:
        print(f"  {c.get('products_count'):>7}  {c['handle']}  ({(c.get('published_at') or '')[:10]})")

    new = sum((load(f) for f in sorted(glob.glob(f"{raw}/products_p*.json"))), [])
    types = sum((load(f) for f in glob.glob(f"{raw}/type_*.json")), [])
    allp = new + types
    print(f"\n# Newest products pulled: {len(new)}")
    if new:
        print(f"  range created_at: {new[-1]['created_at'][:10]} -> {new[0]['created_at'][:10]}")
    show("Created per day (newest pull) — đợt tung hàng", C.Counter(p["created_at"][:10] for p in new), 20)
    show("product_type (newest)", C.Counter(p.get("product_type") for p in new))
    show("product_type (type samples)", C.Counter(p.get("product_type") for p in types))
    show("vendor", C.Counter(p.get("vendor") for p in allp), 10)
    show("options", C.Counter(" | ".join(o["name"] + ":" + "/".join(o["values"][:6]) for o in p.get("options", [])) for p in allp), 12)
    show("base price / compare_at", C.Counter(str(price(p)) for p in allp), 15)

    pref = C.Counter()
    for p in allp:
        for t in tags(p):
            pref[re.split(r"[-_:]", t)[0] + "-*"] += 1
    show("tag prefixes", pref, 30)
    special = C.Counter(t for p in allp for t in tags(p)
                        if re.search(r"launch|test|wave|batch|sold|top\d|gap|expan|promo|utm|ab-|variant-", t, re.I))
    show("tags vận hành (launch/test/wave/...)", special, 40)

    bests = [a[a.index("--best") + 1]] if "--best" in a else glob.glob(f"{raw}/best_*.json")
    for bf in bests:
        b = load(bf if os.path.isabs(bf) or os.path.exists(bf) else f"{raw}/{bf}")
        if not b:
            continue
        print(f"\n# BESTSELLER collection {os.path.basename(bf)}: {len(b)} sp (thứ tự = thứ tự collection)")
        show("giá gốc", C.Counter(str(price(p)) for p in b), 10)
        show("ngày tạo", C.Counter(p["created_at"][:10] for p in b), 15)
        grp = lambda p: next((t for t in tags(p) if re.search(r"test-?[ab]\b|price-test", t)), "-")
        for n in (10, 24, 60, len(b)):
            print(f"  top{n}: " + str(C.Counter(grp(p) for p in b[:n]).most_common()))
        show("tag phổ biến trong bestseller", C.Counter(t for p in b for t in tags(p)), 40)
        print("\n  Top 15:")
        for i, p in enumerate(b[:15], 1):
            print(f"  {i:>2}. {p['title'][:80]} | {price(p)} | {p['created_at'][:10]} | {p['handle']}")

if __name__ == "__main__":
    main()

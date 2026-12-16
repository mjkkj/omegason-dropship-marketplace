#!/usr/bin/env python3
"""Gói dữ liệu đối thủ cho MỘT ngách: kéo collection của ngách, so với danh sách bán chạy theo id sản phẩm.

Dùng:  python3 -I niche_pack.py <domain> <collection_handle> <best.json> <out_dir> [--name <tên ngách>] [--pages 2]
                                [--match <regex>]

  <best.json>  file best_*.json do scripts/shopify_pull.py (bản chép từ store-teardown) kéo (thứ tự trong file = hạng).
  Ghi ra:
    <out_dir>/<name>.md         gói dữ liệu đưa cho agent viết hồ sơ ngách (xem references/niche-dossier-schema.md)
    <out_dir>/raw/<name>.json   sản phẩm thô của collection (để kiểm lại)

Sản phẩm bán chạy của một ngách không phải lúc nào cũng nằm trong collection cùng tên (vd mẫu hạng 2
"Electrical Lineworker" không có trong collection `lineworkers`). Vì vậy gói liệt kê thêm các mẫu bán chạy
khớp --match theo tên/tag (mặc định: tên collection) mà không nằm trong collection. Đếm cả hai nhóm khi chọn ngách.

Gói gồm: số sản phẩm, mẫu nằm trong danh sách bán chạy (hạng, giá, ngày tạo, tag test giá), phân bố loại sản phẩm,
bậc giá, lịch tạo sản phẩm theo tuần, tag hay gặp, toàn bộ tên mẫu (concept + slogan họ dùng).
Mỗi trang Shopify trả tối đa 250 sản phẩm; collection lớn hơn thì gói chỉ có phần mới nhất (ghi rõ trong gói).
Chỉ đọc JSON công khai của storefront; không đăng nhập.
"""
import collections as C, json, os, re, subprocess, sys, time

def get(url):
    r = subprocess.run(["curl", "-s", "-m", "60", "-A", "Mozilla/5.0", "-L", url], capture_output=True)
    try:
        return json.loads(r.stdout)
    except Exception:
        return None

def tags(p):
    t = p.get("tags", [])
    return t if isinstance(t, list) else [x.strip() for x in t.split(",") if x.strip()]

def clean(title):
    return re.sub(r"\s+[A-Z]{2,}\d{4,}\S*", "", title).strip()

def main():
    a = sys.argv[1:]
    if len(a) < 4:
        sys.exit(__doc__)
    dom = re.sub(r"^https?://", "", a[0]).strip("/")
    handle, best_path, out = a[1], a[2], a[3]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    name = opt("--name", handle)
    pages = int(opt("--pages", 2))
    os.makedirs(os.path.join(out, "raw"), exist_ok=True)

    prods = []
    for p in range(1, pages + 1):
        d = get(f"https://{dom}/collections/{handle}/products.json?limit=250&page={p}")
        ps = (d or {}).get("products", [])
        if not ps:
            break
        prods += ps
        time.sleep(0.4)
    if not prods:
        sys.exit(f"Không kéo được /collections/{handle}: sai handle, store chặn JSON, hoặc proxy chặn {dom}.")
    json.dump({"products": prods}, open(os.path.join(out, "raw", f"{name}.json"), "w"))

    best = json.load(open(best_path)).get("products", [])
    rank = {p["id"]: i + 1 for i, p in enumerate(best)}
    hits = sorted(((rank[p["id"]], p) for p in prods if p["id"] in rank), key=lambda x: x[0])
    ids = {p["id"] for p in prods}
    mrx = opt("--match")
    if not mrx:
        toks = [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w for w in re.split(r"[^a-z0-9]+", handle.lower()) if w]
        mrx = r"\b" + r"[\s\-_]+".join(re.escape(w) + r"(?:s|es)?" for w in toks) + r"\b"
    rx = re.compile(mrx, re.I)
    extra = [(i + 1, p) for i, p in enumerate(best) if p["id"] not in ids and rx.search(p["title"] + " " + " ".join(tags(p)))]

    def price(p):
        v = (p.get("variants") or [{}])[0]
        return v.get("price"), v.get("compare_at_price")

    L = [f"# Dữ liệu đối thủ ({dom}) cho ngách: {name}", "",
         f"- Collection `{handle}`: kéo được {len(prods)} sản phẩm" + (" (chạm giới hạn kéo; collection có thể lớn hơn)" if len(prods) >= 250 * pages else ""),
         f"- Số mẫu của ngách trong danh sách bán chạy ({os.path.basename(best_path)}, {len(best)} sản phẩm): {len(hits)} nằm trong collection"
         f" + {len(extra)} khớp tên/tag `{mrx}` nhưng ở ngoài collection = {len(hits) + len(extra)}", ""]
    L += ["## Mẫu trong danh sách bán chạy (hạng | tên | giá | giá gạch | ngày tạo | tag test/launch)"]
    for r, p in hits:
        pr, cmp_ = price(p)
        tg = [t for t in tags(p) if re.search(r"test|launch|wave|ab-|variant", t, re.I)]
        L.append(f"- #{r} | {clean(p['title'])} | ${pr} | {('$' + cmp_) if cmp_ else '-'} | {p['created_at'][:10]} | {', '.join(tg) or '-'}")
    if not hits:
        L.append("- (không có mẫu nào trong collection)")
    L += ["", "## Mẫu bán chạy khớp tên/tag nhưng không nằm trong collection (kiểm bằng mắt: có thể khớp nhầm)"]
    for r, p in extra:
        pr, cmp_ = price(p)
        L.append(f"- #{r} | {clean(p['title'])} | ${pr} | {('$' + cmp_) if cmp_ else '-'} | {p['created_at'][:10]}")
    if not extra:
        L.append("- (không có)")

    types = C.Counter(p.get("product_type") or "?" for p in prods)
    L += ["", "## Loại sản phẩm trong collection"] + [f"- {k}: {v}" for k, v in types.most_common()]

    tiers = C.Counter()
    for p in prods:
        for v in p.get("variants") or []:
            tiers[(v.get("title"), v.get("price"))] += 1
    L += ["", "## Bậc giá hay gặp (biến thể | giá | số lần)"] + [f"- {t} | ${pr} | {n}" for (t, pr), n in tiers.most_common(12)]

    weeks = C.Counter(p["created_at"][:10] for p in prods)
    L += ["", "## Ngày tạo sản phẩm (ngày | số sản phẩm), 15 ngày nhiều nhất"] + [f"- {d}: {n}" for d, n in sorted(weeks.most_common(15))]

    tg = C.Counter(t for p in prods for t in tags(p))
    L += ["", "## Tag hay gặp (tag | số sản phẩm)"] + [f"- {t}: {n}" for t, n in tg.most_common(30)]

    L += ["", "## Toàn bộ tên mẫu (tên | loại | ngày tạo)"]
    L += [f"- {clean(p['title'])} | {p.get('product_type') or '?'} | {p['created_at'][:10]}" for p in prods]
    L += ["", "Ghi chú: hạng là thứ tự trong collection bán chạy do store tự công bố, không phải doanh thu thật."]
    open(os.path.join(out, f"{name}.md"), "w").write("\n".join(L) + "\n")
    print(f"{name}: {len(prods)} sản phẩm; bán chạy: {len(hits)} trong collection + {len(extra)} khớp tên ngoài collection -> {os.path.join(out, name + '.md')}")

if __name__ == "__main__":
    main()

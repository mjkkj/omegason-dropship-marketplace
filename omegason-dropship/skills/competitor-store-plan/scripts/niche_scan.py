#!/usr/bin/env python3
"""Xếp hạng ngách ứng viên từ dữ liệu teardown: collection của đối thủ × danh sách bán chạy của họ.

Dùng:  python3 -I niche_scan.py <raw_dir> [--best best_<handle>.json] [--top 40] [--min-hits 2]
                                [--alias handle=regex ...] [--exclude regex] [--strip regex] [--out niches.md]

<raw_dir> là thư mục `raw` mà scripts/shopify_pull.py (bản chép từ store-teardown) đã kéo (cần collections.json và
ít nhất một best_*.json). Mỗi collection được coi là một ngách ứng viên; một sản phẩm bán chạy "thuộc" ngách
khi tên hoặc tag của nó khớp tên collection (từ số ít/số nhiều đều khớp). Đây là phép khớp theo chữ, nên:
  - collection có tên chung chung (loại sản phẩm, "gifts", "christmas") sẽ khớp quá nhiều: những collection khớp
    hơn 40% danh sách bán chạy bị loại tự động;
  - ngách có tên khác với chữ trên sản phẩm (vd "lineworkers" mà sản phẩm ghi "Lineman") cần --alias;
  - tên họ bố cục trong tiêu đề (vd "Cabin Rhythm", "Star Sampler") làm collection `cabins`, `stars` khớp nhầm:
    truyền --strip "Cabin Rhythm|Star Sampler|Portraits in Cloth" (lấy tên các họ bố cục từ bản teardown).
Muốn số chính xác cho một ngách đã chọn: chạy niche_pack.py (so theo id sản phẩm, không theo chữ).

Cột in ra:
  hits    số sản phẩm trong danh sách bán chạy khớp ngách
  top50   số trong đó nằm ở hạng 1–50
  best    hạng cao nhất
  catalog products_count của collection (đối thủ đã làm bao nhiêu mẫu)
  /100sp  hits trên mỗi 100 sản phẩm của collection: cao = ít mẫu mà bán được nhiều (cầu mạnh, cung còn mỏng)
  điểm    hits + 2 × top50 (thứ tự gợi ý, không phải dự báo doanh thu)
"""
import glob, json, os, re, statistics, sys

GENERIC = r"^(all|frontpage|home|new|sale|best|top|trending|popular|featured|gift|gifts|shop|size|sizes|under-|bundle)"

def tags(p):
    t = p.get("tags", [])
    return t if isinstance(t, list) else [x.strip() for x in t.split(",") if x.strip()]

def phrase_rx(text):
    toks = [w for w in re.split(r"[^a-z0-9]+", text.lower()) if w]
    if not toks:
        return None
    parts = []
    for w in toks:
        stem = w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w
        parts.append(re.escape(stem) + r"(?:s|es)?")
    return re.compile(r"\b" + r"[\s\-_]+".join(parts) + r"\b")

def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    raw = a[0]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    aliases = {}
    for i, x in enumerate(a):
        if x == "--alias" and i + 1 < len(a) and "=" in a[i + 1]:
            h, rx = a[i + 1].split("=", 1)
            aliases[h] = re.compile(rx, re.I)
    exclude = re.compile(opt("--exclude", "^$"))
    strip = re.compile(opt("--strip"), re.I) if opt("--strip") else None
    top_n, min_hits = int(opt("--top", 40)), int(opt("--min-hits", 2))

    best_file = opt("--best")
    if best_file and not os.path.isabs(best_file):
        best_file = os.path.join(raw, best_file)
    if not best_file:
        cands = sorted(glob.glob(os.path.join(raw, "best_*.json")), key=lambda f: -len(json.load(open(f)).get("products", [])))
        if not cands:
            sys.exit("Không thấy best_*.json trong " + raw + ". Kéo collection bán chạy trước (store-teardown).")
        best_file = cands[0]
    best = json.load(open(best_file)).get("products", [])
    cols = json.load(open(os.path.join(raw, "collections.json"))).get("collections", [])
    def doc(p):
        s = p["title"] + " | " + " | ".join(tags(p))
        return (strip.sub(" ", s) if strip else s).lower()
    docs = [(i + 1, p["title"], doc(p)) for i, p in enumerate(best)]

    rows, dropped = [], []
    for c in cols:
        h = c["handle"]
        if re.search(GENERIC, h) or exclude.search(h):
            continue
        rx = aliases.get(h) or phrase_rx(h)
        if rx is None:
            continue
        hit = [(r, t) for r, t, d in docs if rx.search(d)]
        if len(hit) < min_hits:
            continue
        if len(hit) > 0.4 * len(docs):
            dropped.append(h)
            continue
        ranks = [r for r, _ in hit]
        n_cat = c.get("products_count") or 0
        top50 = sum(r <= 50 for r in ranks)
        rows.append(dict(handle=h, title=c.get("title", h), hits=len(hit), top50=top50, best=min(ranks),
                         med=statistics.median(ranks), cat=n_cat, dens=(100 * len(hit) / n_cat) if n_cat else 0,
                         score=len(hit) + 2 * top50, ex=[t for _, t in hit[:2]]))

    rows.sort(key=lambda r: (-r["score"], r["best"]))
    out = [f"# Ngách ứng viên từ {os.path.basename(best_file)} ({len(best)} sản phẩm bán chạy, {len(cols)} collection)", "",
           "| # | collection | hits | top50 | best | trung vị hạng | catalog | /100sp | điểm | ví dụ |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows[:top_n], 1):
        ex = "; ".join(re.sub(r"\s+[A-Z]{2,}\d{4,}\S*", "", t)[:48] for t in r["ex"])
        out.append(f"| {i} | `{r['handle']}` ({r['title']}) | {r['hits']} | {r['top50']} | {r['best']} | {r['med']:.0f} | "
                   f"{r['cat']} | {r['dens']:.1f} | {r['score']} | {ex} |")
    if dropped:
        out += ["", f"Bỏ vì quá chung (khớp >40% danh sách bán chạy): {', '.join(dropped[:20])}"]
    out += ["", "Khớp theo chữ: kiểm lại từng ngách sẽ chọn bằng niche_pack.py. Collection lồng nhau (vd `dogs` và `dachshund`) đều hiện; chọn ngách hẹp có người mua rõ."]
    text = "\n".join(out)
    print(text)
    if opt("--out"):
        open(opt("--out"), "w").write(text + "\n")

if __name__ == "__main__":
    main()

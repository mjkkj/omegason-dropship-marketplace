#!/usr/bin/env python3
"""Rút gọn kết quả quảng cáo WinningHunter (search_facebook_ads / get_store_top_ads)
thành một bảng TSV dễ đọc + danh sách ảnh cần tải.

Dùng:  python3 -I ads_extract.py <out.tsv> <wh_result.json> [<wh_result2.json> ...] [--tag new]

<wh_result.json>: kết quả tool đã lưu ra file (khi kết quả lớn, harness tự lưu vào
thư mục tool-results; hoặc tự ghi JSON ra file). Script chịu được nhiều kiểu tên trường.

Cột TSV: id, group, handle, page, country, start, last_seen, rank, format, utm_campaign,
         caption, copy(rút gọn), image_url, video_url, landing
"""
import csv, json, re, sys
from urllib.parse import urlparse, parse_qs

def pick(d, *ks):
    for k in ks:
        v = d.get(k)
        if v not in (None, "", []):
            return v
    return ""

def rows(obj):
    if isinstance(obj, list):
        for x in obj:
            if isinstance(x, dict) and any(k in x for k in ("caption", "copy", "ad_id", "adId", "image", "urlStore", "landing_url")):
                yield x
            else:
                yield from rows(x)
    elif isinstance(obj, dict):
        for v in obj.values():
            if isinstance(v, (list, dict)):
                yield from rows(v)

def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    tag = a[a.index("--tag") + 1] if "--tag" in a else "ad"
    files = [x for i, x in enumerate(a[1:], 1) if x != "--tag" and (i == 0 or a[i - 1] != "--tag")]
    out, seen, n = [], set(), 0
    for f in files:
        txt = open(f).read()
        try:
            obj = json.loads(txt)
        except Exception:
            m = re.search(r"\{.*\}", txt, re.S)
            obj = json.loads(m.group(0)) if m else {}
        for r in rows(obj):
            land = pick(r, "urlStore", "landing_url", "landingUrl", "link_url", "url")
            key = pick(r, "ad_id", "adId", "id") or (pick(r, "caption") + land)
            if key in seen:
                continue
            seen.add(key); n += 1
            q = parse_qs(urlparse(land).query) if land else {}
            handle = ""
            m = re.search(r"/products/([^/?#]+)", land or "")
            if m: handle = m.group(1)
            img = pick(r, "image", "image_url", "imageUrl", "poster", "thumbnail")
            if isinstance(img, list): img = img[0]
            vid = pick(r, "video", "video_url", "videoUrl")
            if isinstance(vid, list): vid = vid[0]
            copy = re.sub(r"\s+", " ", str(pick(r, "copy", "body", "text")))[:220]
            out.append([f"{tag[0]}{n}", tag, pick(r, "product_handle") or handle,
                        pick(r, "pageName", "page_name", "page"), pick(r, "country", "countries"),
                        str(pick(r, "started", "start_date", "first_seen"))[:10],
                        str(pick(r, "last_seen", "lastSeen"))[:10], pick(r, "ad_rank", "rank"),
                        pick(r, "display_format", "format", "type"),
                        (q.get("utm_campaign") or [""])[0],
                        str(pick(r, "caption", "title", "headline"))[:120], copy, img, vid, land])
    with open(out_path := a[0], "a", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        if fh.tell() == 0:
            w.writerow(["id", "group", "handle", "page", "country", "start", "last_seen", "rank", "format",
                        "utm_campaign", "caption", "copy", "image_url", "video_url", "landing"])
        w.writerows(out)
    print(f"{len(out)} ads -> {out_path}")
    camp = {}
    for r in out:
        if r[9]: camp[r[9]] = camp.get(r[9], 0) + 1
    if camp: print("utm_campaign:", sorted(camp.items(), key=lambda x: -x[1]))
    pages = {}
    for r in out:
        pages[r[3]] = pages.get(r[3], 0) + 1
    print("pages:", sorted(pages.items(), key=lambda x: -x[1])[:30])

if __name__ == "__main__":
    main()

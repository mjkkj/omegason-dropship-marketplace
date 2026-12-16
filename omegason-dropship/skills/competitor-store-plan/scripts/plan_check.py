#!/usr/bin/env python3
"""Kiểm một thư mục kế hoạch trước khi giao: đường dẫn có thật không, việc nào đánh dấu xong mà thiếu kết quả,
số nào còn ghi "giả định", chỗ nào còn để trống.

Dùng:  python3 -I plan_check.py <plan_dir>

Kiểm:
  1. Mọi đường dẫn trong `backtick` của các file .md (có đuôi .md .py .json .yaml .csv .html .js .txt, hoặc là thư mục
     kết thúc bằng /) phải tồn tại: tính từ gốc kế hoạch, từ thư mục chứa file .md, hoặc (với tên trần) ở bất kỳ đâu
     trong kế hoạch. Bỏ qua: chuỗi có <...> * { }, mã model kiểu `fal-ai/x` (không có đuôi), file của skill/repo
     (scripts/, references/, assets/, thresholds.yaml), hậu tố tên file kiểu `_final.jpg`, đường dẫn URL `/en/...`.
  2. Bảng việc trong 00-MASTER-PLAN.md: đếm ✅ 🔶 ⬜; dòng ✅ phải có ít nhất một đường dẫn kết quả tồn tại
     hoặc ghi chú, nếu không thì cảnh báo.
  3. Liệt kê các dòng có chữ "giả định", "chưa kiểm", "TODO", "TBD", "???" để đưa vào mục "cần người duyệt".
Thoát với mã 1 nếu có đường dẫn hỏng.
"""
import os, re, sys

PATH_RX = re.compile(r"`([^`\s]+)`")

EXT = re.compile(r"\.(md|py|json|ya?ml|csv|html|js|txt|jpg|png)$")
EXTERNAL = ("scripts/", "references/", "assets/", "omegason-dropship/", "store-teardown/")
EXTERNAL_NAMES = {"thresholds.yaml"}

def looks_like_path(s):
    if any(ch in s for ch in "<>*{}|$=") or s.startswith(("http", "--", "-", "_", "/")) or ".." in s:
        return False
    return EXT.search(s) is not None or s.endswith("/")

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root = os.path.abspath(sys.argv[1])
    broken, flags, mds = [], [], []
    names, rels = set(), set()
    for d, ds, fs in os.walk(root):
        r = os.path.relpath(d, root)
        names.update(fs); names.update(x + "/" for x in ds)
        rels.update(os.path.normpath(os.path.join(r, x)) for x in fs + ds)
        if "/_" in "/" + r or "/raw" in "/" + r:
            continue
        mds += [os.path.join(d, f) for f in fs if f.endswith(".md")]

    def exists(p, md):
        q = p.rstrip("/")
        if os.path.exists(os.path.join(root, q)) or os.path.exists(os.path.join(os.path.dirname(md), q)):
            return True
        if "/" not in q:
            return p in names or q in names
        if any(x.endswith(os.path.normpath(q)) for x in rels):
            return True
        tail = q.split("/", 1)[1] if "/" in q else ""          # vd `quilt-store/00-MASTER-PLAN.md`: tên thư mục khi giải nén
        return bool(tail) and os.path.exists(os.path.join(root, tail))
    for f in sorted(mds):
        rel = os.path.relpath(f, root)
        for n, line in enumerate(open(f, encoding="utf8", errors="ignore"), 1):
            for m in PATH_RX.findall(line):
                if not looks_like_path(m):
                    continue
                p = m.split(":")[0]
                if p.startswith(EXTERNAL) or os.path.basename(p) in EXTERNAL_NAMES:
                    continue
                if not exists(p, f):
                    broken.append(f"{rel}:{n}  `{m}`")
            if re.search(r"giả định|chưa kiểm|\bTODO\b|\bTBD\b|\?\?\?", line, re.I):
                flags.append(f"{rel}:{n}  {line.strip()[:140]}")

    mp = os.path.join(root, "00-MASTER-PLAN.md")
    if os.path.exists(mp):
        t = open(mp, encoding="utf8").read()
        print(f"00-MASTER-PLAN.md: ✅ {t.count('✅') - 1 if '✅ đã xong' in t else t.count('✅')}  "
              f"🔶 {t.count('🔶') - 1 if '🔶 đã có' in t else t.count('🔶')}  ⬜ {t.count('⬜') - 1 if '⬜ chưa' in t else t.count('⬜')}")
        for line in t.splitlines():
            if line.startswith("|") and "✅" in line:
                paths = [m for m in PATH_RX.findall(line) if looks_like_path(m)]
                cells = [c.strip() for c in line.strip("|").split("|")]
                if not paths and (len(cells) < 4 or not cells[-1]):
                    print(f"  ✅ không có kết quả kèm theo: {line[:120]}")
    else:
        print("Thiếu 00-MASTER-PLAN.md")

    print(f"\nĐường dẫn hỏng: {len(broken)}")
    for b in broken:
        print("  " + b)
    print(f"\nDòng còn giả định / chưa kiểm ({len(flags)}): đưa vào mục cần người duyệt")
    for x in flags[:60]:
        print("  " + x)
    if len(flags) > 60:
        print(f"  ... và {len(flags) - 60} dòng nữa")
    sys.exit(1 if broken else 0)

if __name__ == "__main__":
    main()

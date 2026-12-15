#!/usr/bin/env python3
"""Bảng lãi lỗ theo cỡ/biến thể: biên gộp, lãi mỗi đơn, ROAS và CPA hòa vốn.

Dùng:  python3 -I margin_table.py --row "Throw 55x60,23.54,79.95" --row "Queen 70x80,29.86,99.95" ...
                                  [--fee-pct 2.9] [--fee-fixed 0.30] [--min-margin 60] [--compare 69.95,...]
       python3 -I margin_table.py --csv gia.csv          (cột: name,cost,price)

  cost   giá vốn tới tay khách (sản phẩm + ship + phí xưởng; ghi rõ đã gồm thuế nhập khẩu hay chưa)
  price  giá bán dự kiến
  --compare  giá của đối thủ cho cùng hàng, theo đúng thứ tự --row, để thấy mình đứng ở đâu

Công thức (phí thanh toán tính trên giá bán):
  lãi gộp mỗi đơn  = price − cost − price × fee_pct − fee_fixed
  biên trước phí   = (price − cost) / price      (con số so với min_gross_margin_pct trong thresholds.yaml)
  biên sau phí     = lãi gộp mỗi đơn / price
  CPA hòa vốn      = lãi gộp mỗi đơn       (tiền quảng cáo tối đa cho một đơn mà không lỗ)
  ROAS hòa vốn     = price / lãi gộp mỗi đơn
In ra bảng Markdown để dán thẳng vào LISTING-RULES / SUPPLY của kế hoạch.
"""
import csv, sys

def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    fp, ff = float(opt("--fee-pct", 2.9)) / 100, float(opt("--fee-fixed", 0.30))
    mm = float(opt("--min-margin", 60))
    rows = []
    if opt("--csv"):
        for r in csv.DictReader(open(opt("--csv"), encoding="utf8")):
            rows.append((r["name"], float(r["cost"]), float(r["price"])))
    for i, x in enumerate(a):
        if x == "--row":
            n, c, p = [s.strip() for s in a[i + 1].rsplit(",", 2)]
            rows.append((n, float(c), float(p)))
    comp = [float(x) for x in opt("--compare", "").split(",") if x.strip()]
    if not rows:
        sys.exit("Chưa có dòng nào (--row hoặc --csv).")
    head = "| Cỡ | Giá vốn | Giá bán | Biên trước phí | Lãi gộp/đơn sau phí | Biên sau phí | CPA hòa vốn | ROAS hòa vốn |" + (" Giá đối thủ |" if comp else "") + " Đạt ngưỡng |"
    print(head)
    print("|" + "---|" * (head.count("|") - 1))
    for i, (n, c, p) in enumerate(rows):
        g = p - c - p * fp - ff
        m = 100 * g / p
        m0 = 100 * (p - c) / p
        be = p / g if g > 0 else float("inf")
        cmp_ = f" ${comp[i]:.2f} |" if i < len(comp) else (" - |" if comp else "")
        ok = "có" if m0 >= mm else f"KHÔNG (< {mm:g}%)"
        print(f"| {n} | ${c:.2f} | ${p:.2f} | {m0:.1f}% | ${g:.2f} | {m:.1f}% | ${g:.2f} | {be:.2f} |{cmp_} {ok} |")
    print(f"\nNgưỡng biên gộp {mm:g}% so với biên trước phí. Phí thanh toán {fp * 100:g}% + ${ff:.2f}. ROAS hòa vốn là mức tối thiểu để không lỗ trên đơn đầu; "
          "so với ngưỡng giữ/tăng trong thresholds.yaml trước khi chốt giá.")

if __name__ == "__main__":
    main()

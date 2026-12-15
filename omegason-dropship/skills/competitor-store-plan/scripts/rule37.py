#!/usr/bin/env python3
"""Quy tắc 37% (bài toán dừng tối ưu) cho việc dừng, giữ, tăng ngân sách quảng cáo Meta.
Tài liệu: RULE-37-KILL-SCALE.md. Ngưỡng tuyệt đối lấy từ thresholds.yaml của Omegason (đặt cạnh file này hoặc truyền --thresholds).

Dùng:
  python3 rule37.py plan --n 12 [--budget 500] [--days 20]
        In số ứng viên của pha Nhìn (tính chính xác, không làm tròn 37%), xác suất chọn đúng ứng viên tốt nhất,
        và cách chia ngân sách, số ngày theo 37% / 63%.
  python3 rule37.py decide <so_lieu.csv> --level ad|adset|campaign|niche [--progress 0.45] [--aov 85]
        Đọc số liệu, in phán quyết cho từng ứng viên: CHỜ, GIỮ, DỪNG, TĂNG.
        --progress = phần ngân sách (hoặc số ngày) của vòng đã dùng, từ 0 đến 1. Dưới 0,37 là pha Nhìn.
        Bỏ trống thì pha Nhìn kết thúc khi mọi ứng viên đợt 1 đã tới điểm xét.
  python3 rule37.py simulate [--runs 4000] [--niches 6] [--days 20] [--budget 3000] [--aov 85] [--margin 70] [--cpa 100]
        Kiểm bằng mô phỏng: (1) bài toán gốc; (2) quy tắc áp vào 6 ngách với ngân sách tháng đầu.

CSV cho lệnh decide (dòng đầu là tên cột):
  name,wave,spend,link_clicks,atc,purchases,revenue,days_since_change
  wave = 1 cho ứng viên thuộc pha Nhìn; 2, 3... cho ứng viên vào sau. days_since_change = số ngày từ lần đổi ngân sách gần nhất.
"""
import csv, math, os, random, sys

LOOK = 1 / math.e                      # 0,368: phần của vòng dành cho pha Nhìn
GAP = 0.37                             # thua mốc quá 37% mà chưa có đơn thì dừng (quy ước, chỉnh được)
REVIEW = {"ad": 37, "adset": 100, "campaign": 100, "niche": 185}     # điểm xét theo số tiền đã chi (USD)
MIN = {"purchase": 2, "atc": 5, "click": 50}                         # số sự kiện tối thiểu để dùng một bậc đo
T = dict(min_roas=1.4, scale_roas=1.6, kill_mult=5, step=20, min_purchases=5, review=100, test_budget=500)

def load_thresholds(path):
    """Đọc các ngưỡng từ thresholds.yaml (dạng 'khoá: số'). Không có file thì dùng số mặc định ở trên."""
    names = dict(min_roas="min_roas", scale_roas="scale_roas", kill_spend_aov_multiplier="kill_mult", scale_step_pct="step",
                 min_purchases_before_scale="min_purchases", decision_review_after_spend_usd="review", default_test_budget_usd="test_budget")
    if not (path and os.path.exists(path)): return False
    for line in open(path, encoding="utf8"):
        k, _, v = line.split("#")[0].partition(":")
        if k.strip() in names:
            try: T[names[k.strip()]] = float(v)
            except ValueError: pass
    REVIEW["adset"] = REVIEW["campaign"] = T["review"]
    REVIEW["ad"] = round(LOOK * T["review"]); REVIEW["niche"] = round(LOOK * T["test_budget"] / 5) * 5     # 184 làm tròn thành 185
    return True

# ---------- toán của bài toán gốc ----------
def p_best(n, r):
    """Xác suất chọn đúng ứng viên tốt nhất trong n ứng viên khi bỏ qua r ứng viên đầu rồi lấy ứng viên đầu tiên vượt mốc."""
    return 1 / n if r == 0 else r / n * sum(1 / (i - 1) for i in range(r + 1, n + 1))

def look_count(n):
    """Số ứng viên tối ưu của pha Nhìn cho đúng n (với n nhỏ, con số này lệch khỏi 37% × n)."""
    return max(range(n), key=lambda r: p_best(n, r)) if n > 1 else 0

def plan(n, budget, days):
    r = look_count(n)
    print(f"Số ứng viên dự kiến: {n}")
    print(f"  Pha Nhìn: {r} ứng viên đầu (chỉ đo, không tăng ngân sách). Pha Nhảy: {n - r} ứng viên còn lại.")
    print(f"  Bài toán gốc: xác suất chọn đúng ứng viên tốt nhất {p_best(n, r) * 100:.1f}%; chọn ngẫu nhiên chỉ {100 / n:.1f}%.")
    if budget: print(f"  Ngân sách {budget:,.0f} USD: quỹ Nhìn {budget * LOOK:,.0f} USD, quỹ Nhảy {budget * (1 - LOOK):,.0f} USD.")
    if days: print(f"  {days} ngày: pha Nhìn {math.ceil(days * LOOK)} ngày đầu, pha Nhảy từ ngày {math.ceil(days * LOOK) + 1}.")

# ---------- thang đo và phán quyết ----------
def rungs(c):
    """Các bậc đo mà ứng viên đủ dữ liệu: (giá trị, 'cao hơn là tốt hơn')."""
    out = {}
    if c["purchases"] >= MIN["purchase"]: out["purchase"] = (c["revenue"] / c["spend"], True)
    if c["atc"] >= MIN["atc"]: out["atc"] = (c["spend"] / c["atc"], False)
    if c["link_clicks"] >= MIN["click"]: out["click"] = (c["spend"] / c["link_clicks"], False)
    return out

def compare(c, b):
    """So ứng viên c với mốc b. Trả về (bậc đo, thua bao nhiêu phần; số âm là hơn, được phép vượt mốc hay không).
    Chỉ được vượt mốc ở đúng bậc đo sâu nhất mà mốc đang có: hơn về lượt bấm không thắng được mốc đã có số liệu thêm giỏ."""
    rc, rb = rungs(c), rungs(b)
    if "purchase" in rc and "purchase" not in rb: return "purchase", -1.0, True     # có đơn thật thì hơn mốc chưa có đơn
    deepest = next((k for k in ("purchase", "atc", "click") if k in rb), None)
    for k in ("purchase", "atc", "click"):
        if k in rc and k in rb:
            (vc, hi), (vb, _) = rc[k], rb[k]
            return k, ((vb - vc) / vb if hi else (vc - vb) / vb), k == deepest
    return None, None, False

def sort_key(c):
    r = rungs(c)
    if "purchase" in r: return (3, r["purchase"][0])
    if "atc" in r: return (2, -r["atc"][0])
    if "click" in r: return (1, -r["click"][0])
    return (0, 0)

NAME = {"purchase": "ROAS", "atc": "chi phí mỗi lượt thêm giỏ", "click": "chi phí mỗi lượt bấm"}
def show(c):
    r = rungs(c)
    for k in ("purchase", "atc", "click"):
        if k in r: return f"{NAME[k]} {r[k][0]:.2f}"
    return "chưa đủ dữ liệu"

def decide(cands, level, aov, progress=None):
    """Trả về (danh sách (tên, phán quyết, lý do), tên ứng viên giữ mốc)."""
    review = REVIEW[level]; hard = T["kill_mult"] * aov
    look = [c for c in cands if c["wave"] == 1]
    look_done = (progress >= LOOK) if progress is not None else all(c["spend"] >= review for c in look)
    out, holder = [], None
    if look_done and look:
        ready = [c for c in look if c["spend"] >= review] or look
        holder = max(ready, key=sort_key)
    for c in sorted(cands, key=lambda c: c["wave"]):
        roas = c["revenue"] / c["spend"] if c["spend"] else 0
        if c["purchases"] == 0 and c["spend"] >= hard:
            out.append((c["name"], "DỪNG", f"đã chi {c['spend']:.0f} USD ≥ {T['kill_mult']:.0f} × giá trị đơn mà chưa có đơn (thresholds.yaml)")); continue
        if not look_done:
            why = "ứng viên vào sau: chờ có mốc" if c["wave"] > 1 else "pha Nhìn: giữ ngân sách đều, chưa tăng, chưa so"
            out.append((c["name"], "GIỮ", why)); continue
        if c["spend"] < review:
            out.append((c["name"], "CHỜ", f"mới chi {c['spend']:.0f} USD, điểm xét là {review:.0f} USD")); continue
        is_holder = c is holder
        k, gap, can_beat = (None, None, False) if is_holder else compare(c, holder)
        beats = is_holder or (can_beat and gap < 0)
        has_p = c["purchases"] >= MIN["purchase"]
        if floor_fail(c, aov):
            out.append((c["name"], "DỪNG", f"ROAS {roas:.2f} dưới ngưỡng giữ {T['min_roas']}; có thêm {CUSHION} đơn ngay bây giờ cũng chưa tới ngưỡng")); continue
        if beats and c["purchases"] >= T["min_purchases"] and roas >= T["scale_roas"]:
            wait = c.get("days_since_change", 99) < 2
            out.append((c["name"], "TĂNG" if not wait else "GIỮ",
                        f"{'giữ mốc' if is_holder else 'vượt mốc'}, ROAS {roas:.2f} ≥ {T['scale_roas']}, {c['purchases']:.0f} đơn: tăng {T['step']:.0f}%"
                        + (" sau khi đủ 48 giờ từ lần đổi trước" if wait else "")))
            if not is_holder: holder = c
            continue
        if beats:
            if not is_holder: holder = c
            out.append((c["name"], "GIỮ", f"{'đang giữ mốc' if is_holder else 'vượt mốc, thành mốc mới'} ({show(c)}); chưa đủ {T['min_purchases']:.0f} đơn hoặc ROAS chưa tới {T['scale_roas']} nên chưa tăng")); continue
        if has_p and roas >= T["min_roas"]:
            out.append((c["name"], "GIỮ", f"ROAS {roas:.2f} đạt ngưỡng giữ nhưng không vượt mốc: giữ nguyên ngân sách")); continue
        if has_p:
            out.append((c["name"], "GIỮ", f"ROAS {roas:.2f} đang dưới ngưỡng giữ {T['min_roas']}, nhưng mới {c['purchases']:.0f} đơn (thêm {CUSHION} đơn là đạt): giữ nguyên, xét lại lần sau")); continue
        if gap is None:
            out.append((c["name"], "CHỜ", "chưa đủ sự kiện để so với mốc")); continue
        if gap < 0:
            out.append((c["name"], "GIỮ", f"hơn mốc về {NAME[k]} nhưng mốc đã có số liệu sâu hơn: giữ nguyên, chờ đủ dữ liệu")); continue
        if gap > GAP:
            out.append((c["name"], "DỪNG", f"thua mốc {gap * 100:.0f}% về {NAME[k]} và chưa có đơn")); continue
        out.append((c["name"], "GIỮ", f"kém mốc {gap * 100:.0f}% về {NAME[k]}, trong biên {GAP * 100:.0f}%: giữ nguyên ngân sách"))
    return out, (holder["name"] if holder else None)

CUSHION = 2          # số đơn "cho thêm" khi xét ngưỡng giữ, để không dừng oan vì ít dữ liệu
FLOOR_MIN_P = 2      # phải có ít nhất chừng này đơn mới xét ngưỡng giữ
def floor_fail(c, aov):
    """Dưới ngưỡng giữ một cách chắc chắn: kể cả khi cộng thêm CUSHION đơn thì ROAS vẫn dưới min_roas."""
    return c["purchases"] >= FLOOR_MIN_P and (c["revenue"] + CUSHION * aov) / c["spend"] < T["min_roas"]

def read_csv(path):
    rows = []
    for r in csv.DictReader(open(path, encoding="utf8")):
        f = lambda k, d=0.0: float(r.get(k) or d)
        rows.append(dict(name=r["name"], wave=int(f("wave", 1)), spend=f("spend"), link_clicks=f("link_clicks"), atc=f("atc"),
                         purchases=f("purchases"), revenue=f("revenue"), days_since_change=f("days_since_change", 99)))
    return rows

# ---------- mô phỏng ----------
def poisson(lam):
    if lam <= 0: return 0
    if lam > 30: return max(0, round(random.gauss(lam, math.sqrt(lam))))
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= random.random()
        if p <= L: return k
        k += 1

def sim_classic(n, runs):
    r = look_count(n); best = none = other = 0
    for _ in range(runs):
        v = [random.random() for _ in range(n)]; bar = max(v[:r]) if r else -1
        pick = next((x for x in v[r:] if x > bar), None)
        if pick is None: none += 1
        elif pick == max(v): best += 1
        else: other += 1
    return r, best / runs, none / runs, other / runs

def sim_niches(look_frac, runs, days=20, budget=3000.0, n=6, aov=85.0, margin=0.70, use_rule=True, seed=11, cpa_med=100.0):
    """n ngách chạy song song. CPA thật của mỗi ngách rút ngẫu nhiên quanh trung vị cpa_med (mặc định 100 USD); số đơn và lượt thêm giỏ theo Poisson.
    Trả về trung bình: tiền chi, doanh thu, lãi gộp sau quảng cáo; tỷ lệ ngách tốt thật (ROAS thật ≥ ngưỡng tăng) bị dừng oan;
    tỷ lệ ngách lỗ thật (ROAS thật < 1) còn chạy tới cuối vòng; phần tiền chi vào ngách lỗ thật."""
    random.seed(seed); tot = [0.0, 0.0, 0.0]; good = good_killed = bad = bad_alive = 0; bad_spend = 0.0
    base = budget / days / n
    for _ in range(runs):
        cpa = [cpa_med * math.exp(random.gauss(0, 0.5)) for _ in range(n)]
        catc = [c / 10 * math.exp(random.gauss(0, 0.3)) for c in cpa]
        daily = [base] * n; alive = [True] * n
        st = [dict(name=str(i), wave=1, spend=0.0, link_clicks=0.0, atc=0.0, purchases=0.0, revenue=0.0, days_since_change=99) for i in range(n)]
        spent = 0.0
        for d in range(1, days + 1):
            for i in range(n):
                if not alive[i]: continue
                s = min(daily[i], budget - spent)
                if s <= 0: continue
                p = poisson(s / cpa[i]); st[i]["spend"] += s; spent += s
                st[i]["purchases"] += p; st[i]["revenue"] += p * aov
                st[i]["atc"] += poisson(s / catc[i]); st[i]["link_clicks"] += poisson(s / 1.2); st[i]["days_since_change"] += 1
            if use_rule and d % 2 == 0:
                res, _ = decide([st[i] for i in range(n) if alive[i]], "niche", aov, progress=d / days)
                for name, verdict, _why in res:
                    i = int(name)
                    if verdict == "DỪNG": alive[i] = False
                    elif verdict == "TĂNG": daily[i] *= 1 + T["step"] / 100; st[i]["days_since_change"] = 0
        rev = sum(s["revenue"] for s in st)
        tot[0] += spent; tot[1] += rev; tot[2] += rev * margin - spent
        for i in range(n):
            true_roas = aov / cpa[i]
            if true_roas >= T["scale_roas"]: good += 1; good_killed += not alive[i]
            if true_roas < 1: bad += 1; bad_alive += alive[i]; bad_spend += st[i]["spend"]
    return [t / runs for t in tot] + [good_killed / max(good, 1), bad_alive / max(bad, 1), bad_spend / max(tot[0], 1)]

def simulate(runs, days=20, budget=3000.0, n_niches=6, aov=85.0, margin=0.70, cpa_med=100.0):
    print("1) Bài toán gốc (không được quay lại, chỉ biết thứ hạng):")
    for n in (3, 4, 6, 12, 20, 100):
        r, b, none, other = sim_classic(n, runs * 5)
        print(f"   n={n:>3}: bỏ qua {r:>2} | chọn đúng tốt nhất {b * 100:4.1f}% (công thức {p_best(n, r) * 100:4.1f}%) | không ai vượt mốc {none * 100:4.1f}% | chọn nhầm ứng viên kém hơn {other * 100:4.1f}%")
    kw = dict(days=days, budget=budget, n=n_niches, aov=aov, margin=margin, cpa_med=cpa_med)
    print(f"2) {n_niches} ngách chạy song song, {days} ngày, {budget:,.0f} USD, giá trị đơn {aov:g} USD, biên gộp {margin * 100:.0f}%, CPA thật trung vị {cpa_med:g} USD:")
    global LOOK
    keep, keep_r = LOOK, REVIEW["niche"]
    line = lambda r: f"chi {r[0]:5.0f} | doanh thu {r[1]:5.0f} | lãi gộp sau quảng cáo {r[2]:6.0f} | ngách tốt bị dừng oan {r[3] * 100:3.0f}% | ngách lỗ còn chạy cuối vòng {r[4] * 100:3.0f}% | tiền vào ngách lỗ {r[5] * 100:3.0f}%"
    print("   Chia đều, không quy tắc     :", line(sim_niches(0, runs, use_rule=False, **kw)))
    for f in (0.10, 0.20, 0.37, 0.50, 0.70):
        LOOK = f; REVIEW["niche"] = round(f * budget / n_niches)        # pha Nhìn và điểm xét cùng đổi theo f (ngân sách mỗi ngách)
        print(f"   Pha Nhìn {f * 100:3.0f}% rồi áp quy tắc:", line(sim_niches(f, runs, **kw)))
    LOOK, REVIEW["niche"] = keep, keep_r
    print("   (Ngách tốt = ROAS thật từ ngưỡng tăng trở lên, khoảng 1 trong 10 ngách theo giả định này. Ngách lỗ = ROAS thật dưới 1.)")

def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("plan", "decide", "simulate"): sys.exit(__doc__)
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    here = os.path.dirname(os.path.abspath(__file__))
    used = load_thresholds(opt("--thresholds", os.path.join(here, "thresholds.yaml")))
    if a[0] == "plan":
        plan(int(opt("--n", 6)), float(opt("--budget", 0)), int(opt("--days", 0)))
    elif a[0] == "simulate":
        simulate(int(opt("--runs", 4000)), int(opt("--days", 20)), float(opt("--budget", 3000)), int(opt("--niches", 6)),
                 float(opt("--aov", 85)), float(opt("--margin", 70)) / 100, float(opt("--cpa", 100)))
    else:
        level = opt("--level", "ad"); aov = float(opt("--aov", 85)); pr = opt("--progress")
        rows = read_csv(a[1]); res, holder = decide(rows, level, aov, float(pr) if pr else None)
        print(f"Cấp: {level} | điểm xét {REVIEW[level]:.0f} USD | ngưỡng {'đọc từ thresholds.yaml' if used else 'mặc định'}: giữ {T['min_roas']}, tăng {T['scale_roas']}, đủ {T['min_purchases']:.0f} đơn")
        print(f"Mốc hiện tại: {holder or 'chưa có (đang ở pha Nhìn)'}")
        for name, verdict, why in res: print(f"  {verdict:<5} {name:<28} {why}")
        print("Đây là đề xuất. Mọi thay đổi ngân sách phải ghi Decision Record và được người duyệt đồng ý.")

if __name__ == "__main__":
    main()

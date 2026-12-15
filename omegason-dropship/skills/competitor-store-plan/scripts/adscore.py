#!/usr/bin/env python3
"""Chấm điểm quảng cáo ảnh phẳng theo 4 chỉ số Meta (CPM, CTR, CPC, CPP) và so với mốc theo tuổi quảng cáo.
Tài liệu: FLAT-DESIGN-TEST.md.

Dùng:
  python3 adscore.py bench <lich_su.csv> --out moc.json
        Dựng thư viện mốc theo tuổi (1, 7, 14, 30 ngày) từ số liệu lịch sử.
        CSV: ad,age_days,spend,impressions,link_clicks,purchases  (số cộng dồn của ad tới đúng tuổi đó)
  python3 adscore.py score <ads.csv> [--bench moc.json] [--n 10]
        Chấm điểm và ra phán quyết cho từng ad của một lô. CSV: name,age_days,spend,impressions,link_clicks,purchases
        Không có --bench thì mốc lấy từ chính lô ad trong file (dùng cho lô đầu tiên). --n = số ad lúc bật lô.
  python3 adscore.py simulate [--batches 8000] [--quick]
        Mô phỏng campaign CBO, 1 ad set, 10 ad để chọn trọng số và kiểm hiệu quả phương pháp.

Điểm 100 = ngang mốc. Mốc = số liệu gộp của nhóm 37% ad tốt nhất, đo ở cùng tuổi (1, 7, 14, 30 ngày).
Bản chốt: ngày 7 giữ 37% ad điểm cao nhất của lô; ngày 14 thắng nếu điểm từ 85 và có từ 2 đơn.
"""
import csv, json, math, sys
import numpy as np

WINS = (1, 7, 14, 30)
GATE = 37.0            # mức chi trung bình mỗi ad ở ngày 7 (10 ad × 37 USD = 370 USD = 7 ngày × 53 USD)
TOP = 0.37             # nhóm làm mốc và nhóm được giữ lại ở ngày 7: 37% ad điểm cao nhất
PASS = 85.0            # ngày 14: điểm từ 85 (trong vòng 15% của mốc) mới được coi là thắng
MIN_P = 2              # và phải có ít nhất 2 đơn
KC, KP, S0 = 5.0, 1.0, 2.0   # làm mượt: cộng 5 lượt bấm, 1 đơn và 2 USD "ở mức trung bình" để số nhỏ không nhảy lung tung
# Trọng số theo tuổi: (CPM, CTR, CPC, CPP). Chọn từ mô phỏng (lệnh simulate, mục [1]); CPC = CPM chia CTR nên ba chỉ số đầu chồng lên nhau.
WEIGHTS = {1: (0.2, 0.3, 0.3, 0.2), 7: (0.2, 0.4, 0.2, 0.2), 14: (0.2, 0.4, 0.2, 0.2), 30: (0.1, 0.3, 0.3, 0.3)}
ORDER = ("cpm", "ctr", "cpc", "cpp")

# ---------- chấm điểm ----------
def pool(sp, im, cl, pu, cpp0):
    """Số liệu gộp của một nhóm ad (cộng tiền, cộng lượt, rồi mới chia)."""
    sp, im, cl, pu = (float(np.sum(x)) for x in (sp, im, cl, pu))
    return dict(cpm=sp / max(im, 1) * 1000, ctr=cl / max(im, 1), cpc=sp / max(cl, 1),
                cpp=(sp + 50) / (pu + 50 / cpp0))          # mốc CPP được kéo nhẹ về mức hòa vốn khi còn ít đơn

def log_index(sp, im, cl, pu, m, pr):
    """ln(chỉ số so với mốc m) cho 4 chỉ số; số dương là tốt hơn mốc. Kết quả có dạng (..., 4).
    Số liệu ít được kéo về mức trung bình pr (ad chưa có dữ liệu được coi như một ad trung bình, không phải ad ngang mốc)."""
    cpm = (sp + S0) / (im + S0 / pr["cpm"] * 1000) * 1000
    ctr = (cl + KC) / (im + KC / pr["ctr"])
    cpc = (sp + KC * pr["cpc"]) / (cl + KC)
    cpp = (sp + KP * pr["cpp"]) / (pu + KP)
    return np.stack([np.log(m["cpm"] / cpm), np.log(ctr / m["ctr"]), np.log(m["cpc"] / cpc), np.log(m["cpp"] / cpp)], -1)

def score(sp, im, cl, pu, m, pr, w):
    return 100 * np.exp(log_index(sp, im, cl, pu, m, pr) @ np.asarray(w))

def top_group(sp, im, cl, pu, w, cpp0):
    """Chỉ số của 37% ad điểm cao nhất (xếp hạng bằng điểm so với trung bình cả nhóm) và trung bình cả nhóm."""
    avg = pool(sp, im, cl, pu, cpp0)
    s = score(sp, im, cl, pu, avg, avg, w)
    k = max(1, math.ceil(TOP * len(s))); top = np.argsort(-s)[:k]
    return top, avg

def _get(lib, k): return lib[str(k)] if str(k) in lib else lib[k]
def bench_at(lib, age):
    """Mốc và trung bình ở một tuổi bất kỳ: nội suy theo log giữa hai khung gần nhất. Trả về (mốc, trung bình)."""
    ws = sorted(int(k) for k in lib); age = min(max(age, ws[0]), ws[-1])
    lo = max(k for k in ws if k <= age); hi = min(k for k in ws if k >= age)
    if lo == hi: return _get(lib, lo)["moc"], _get(lib, lo)["avg"]
    t = (math.log(age) - math.log(lo)) / (math.log(hi) - math.log(lo))
    mix = lambda kind: {k: math.exp((1 - t) * math.log(_get(lib, lo)[kind][k]) + t * math.log(_get(lib, hi)[kind][k])) for k in ORDER}
    return mix("moc"), mix("avg")

def weights_at(age):
    return WEIGHTS[min(WINS, key=lambda k: abs(math.log(max(age, 1)) - math.log(k)))]

def verdict(age, purchases, s, rank, n_now, n0):
    """Phán quyết theo bản chốt: ngày 7 giữ 37% ad điểm cao nhất của lô; ngày 14 thắng nếu điểm từ PASS và có từ MIN_P đơn."""
    keep = math.ceil(TOP * n0)
    if age < 7: return "THEO DÕI", f"điểm {s:.0f}; chưa tới ngày 7, chỉ kiểm lỗi kỹ thuật và phân phối"
    if age < 14:
        if n_now <= keep: return "GIỮ", f"điểm {s:.0f}; đã qua lần cắt ngày 7"
        return ("GIỮ", f"điểm {s:.0f}, hạng {rank}/{n_now}: trong nhóm {keep} ad được giữ") if rank <= keep else ("DỪNG", f"điểm {s:.0f}, hạng {rank}/{n_now}: ngoài nhóm {keep} ad được giữ")
    if s >= PASS and purchases >= MIN_P: return "THẮNG", f"điểm {s:.0f} (từ {PASS:.0f}) và {purchases:.0f} đơn: chuyển sang campaign scale"
    return "KẾT THÚC", f"điểm {s:.0f}, {purchases:.0f} đơn: chưa đủ điều kiện thắng (cần điểm từ {PASS:.0f} và từ {MIN_P} đơn)"

# ---------- đọc số liệu thật ----------
def read(path, name_col):
    rows = list(csv.DictReader(open(path, encoding="utf8")))
    f = lambda k: np.array([float(r.get(k) or 0) for r in rows])
    return [r[name_col] for r in rows], f("age_days"), f("spend"), f("impressions"), f("link_clicks"), f("purchases")

def cmd_bench(path, out, cpp0):
    """Nhóm mốc = 37% ad có điểm cao nhất ở khung sâu nhất mà ad đó đã chạy tới. Mốc mỗi khung = số liệu gộp của nhóm đó ở đúng tuổi ấy."""
    ads, age, sp, im, cl, pu = read(path, "ad"); ads = np.array(ads)
    avg = {w: pool(sp[age == w], im[age == w], cl[age == w], pu[age == w], cpp0) for w in WINS if (age == w).sum() >= 3}
    last = {}
    for i in np.argsort(age):
        if int(age[i]) in avg: last[ads[i]] = i
    idx = np.array(list(last.values()))
    sc = np.array([float(score(sp[i], im[i], cl[i], pu[i], avg[int(age[i])], avg[int(age[i])], WEIGHTS[int(age[i])])) for i in idx])
    k = max(1, math.ceil(TOP * len(idx))); top = set(ads[idx[np.argsort(-sc)[:k]]]); lib = {}
    for w in avg:
        sel = (age == w) & np.isin(ads, list(top)); m = pool(sp[sel], im[sel], cl[sel], pu[sel], cpp0)
        lib[str(w)] = dict(moc={k_: round(v, 5) for k_, v in m.items()}, avg={k_: round(v, 5) for k_, v in avg[w].items()}, n_ads=int((age == w).sum()), n_top=int(sel.sum()))
        print(f"Mốc {w:>2} ngày ({int(sel.sum())} ad nhóm đầu trong {int((age == w).sum())} ad): CPM {m['cpm']:.2f} | CTR {m['ctr'] * 100:.2f}% | CPC {m['cpc']:.2f} | CPP {m['cpp']:.2f}")
    json.dump(lib, open(out, "w"), indent=1); print(f"nhóm mốc: {len(top)} ad trong {len(idx)} ad. Đã ghi {out}")

def cmd_score(path, bench, cpp0, n0):
    names, age, sp, im, cl, pu = read(path, "name")
    lib = json.load(open(bench)) if bench else None
    print(f"{'ad':<26}{'tuổi':>5}{'chi':>7}{'CPM':>7}{'CTR':>7}{'CPC':>6}{'CPP':>7}{'điểm':>6}  phán quyết")
    for a in sorted(set(age)):
        sel = np.where(age == a)[0]; w = weights_at(a)
        if lib: m, pr = bench_at(lib, a)
        else:
            top, pr = top_group(sp[sel], im[sel], cl[sel], pu[sel], w, cpp0); t = sel[top]; m = pool(sp[t], im[t], cl[t], pu[t], cpp0)
        s = score(sp[sel], im[sel], cl[sel], pu[sel], m, pr, w)
        order = {int(i): r + 1 for r, i in enumerate(sel[np.argsort(-s)])}
        for i, sc in zip(sel, s):
            v, why = verdict(a, pu[i], sc, order[int(i)], len(sel), n0)
            if sp[i] < GATE and v in ("GIỮ", "DỪNG"): why += f"; mới chi {sp[i]:.0f} USD nên điểm chủ yếu là mức trung bình"
            cpm = sp[i] / im[i] * 1000 if im[i] else 0; ctr = cl[i] / im[i] * 100 if im[i] else 0
            cpc = sp[i] / cl[i] if cl[i] else 0; cpp = f"{sp[i] / pu[i]:.0f}" if pu[i] else "-"
            print(f"{names[i]:<26}{a:>5.0f}{sp[i]:>7.0f}{cpm:>7.1f}{ctr:>6.2f}%{cpc:>6.2f}{cpp:>7}{sc:>6.0f}  {v}: {why}")
        print(f"  mốc tuổi {a:.0f} ngày ({'thư viện' if lib else 'lấy từ chính lô này'}): CPM {m['cpm']:.2f} | CTR {m['ctr'] * 100:.2f}% | CPC {m['cpc']:.2f} | CPP {m['cpp']:.2f} | trọng số CPM, CTR, CPC, CPP = {w}")

# ---------- mô phỏng ----------
P0 = dict(aov=85.0, margin=0.70, cpm=25.0, ctr=0.015, cvr=0.021, sd_ctr=0.30, sd_cvr=0.45, rho=0.3, g_cpm=0.30, sd_cpm=0.10,
          day_noise=0.12, budget=53.0, n=10, kappa=5.0, floor=0.02, scale_spend=500.0)
cpm_mult = lambda d: 1 + 0.25 * math.exp(-(d - 1) / 2)          # ngày đầu CPM cao hơn (giai đoạn học)
ctr_mult = lambda d: 0.80 + 0.20 * math.exp(-(d - 1) / 8)       # CTR giảm dần theo tuổi (mỏi quảng cáo)

def designs(rng, p, nb):
    """Mỗi mẫu có sức hút bấm (CTR thật), sức hút mua (tỷ lệ mua sau khi bấm) và một hệ số CPM riêng.
    Trả về thêm CPP thật khi quảng cáo đã chạy ổn định: đây là 'đáp án' mà người chạy quảng cáo không nhìn thấy."""
    a = rng.standard_normal((nb, p["n"])); z = rng.standard_normal((nb, p["n"]))
    b = p["rho"] * a + math.sqrt(1 - p["rho"] ** 2) * z
    ctr = p["ctr"] * np.exp(p["sd_ctr"] * a); cvr = p["cvr"] * np.exp(p["sd_cvr"] * b)
    fac = np.exp(p["sd_cpm"] * rng.standard_normal((nb, p["n"])))
    rel = (ctr * 0.80 * np.sqrt(cvr)) / (p["ctr"] * math.sqrt(p["cvr"]))
    cpm_mature = p["cpm"] * fac * rel ** (-p["g_cpm"])
    return ctr, cvr, fac, cpm_mature / (1000 * ctr * 0.80 * cvr)

def run(rng, p, ctr, cvr, fac, days, hook=None):
    """Chạy nb lô song song. hook(day, cum, active) trả về mặt nạ ad còn bật. Trả về ảnh chụp cộng dồn ở các khung, số cộng dồn cuối và ad còn bật.
    Meta chỉ biết số liệu đã quan sát: nó dồn tiền và cho giá hiển thị rẻ hơn cho ad mà nó ƯỚC LƯỢNG là tốt, không phải ad tốt thật."""
    nb, n = ctr.shape; sp = np.zeros((nb, n)); im = np.zeros((nb, n)); cl = np.zeros((nb, n)); pu = np.zeros((nb, n))
    active = np.ones((nb, n), bool); snaps = {}; ref = p["ctr"] * math.sqrt(p["cvr"])
    for d in range(1, days + 1):
        est = ((cl + 3) / (im + 3 / p["ctr"])) * ((pu + 0.5) / (cl + 0.5 / p["cvr"])) ** 0.5
        w = est ** p["kappa"] * active; tot = w.sum(1, keepdims=True); na = active.sum(1, keepdims=True)
        share = np.where(tot > 0, w / np.maximum(tot, 1e-300), 0.0)
        share = (p["floor"] + (1 - p["floor"] * na) * share) * active
        s = p["budget"] * share
        c = p["cpm"] * fac * (est / ref) ** (-p["g_cpm"]) * cpm_mult(d) * np.exp(p["day_noise"] * rng.standard_normal((nb, n)))
        i = s / c * 1000; k = rng.poisson(i * ctr * ctr_mult(d)); b = rng.poisson(k * cvr)
        sp += s; im += i; cl += k; pu += b
        if d in WINS: snaps[d] = (sp.copy(), im.copy(), cl.copy(), pu.copy())
        if hook: active = hook(d, (sp, im, cl, pu), active)
    return snaps, (sp, im, cl, pu), active

def rank(x): return np.argsort(np.argsort(x, 1), 1).astype(float)
def spearman(a, b):
    ra, rb = rank(a), rank(b); ra -= ra.mean(1, keepdims=True); rb -= rb.mean(1, keepdims=True)
    return float(np.mean((ra * rb).sum(1) / np.sqrt((ra ** 2).sum(1) * (rb ** 2).sum(1))))

def library(rng, p, nb, weights=None, mode="top"):
    """Thư viện mốc theo tuổi, dựng từ nb lô lịch sử chạy đủ 30 ngày.
    mode 'top': nhóm mốc = 37% ad điểm cao nhất ở ngày 30; mốc mỗi khung = số liệu gộp của nhóm đó ở đúng tuổi ấy.
    mode 'best': nhóm mốc = đúng 1 ad điểm cao nhất. mode 'avg': mốc = trung bình mọi ad."""
    weights = weights or WEIGHTS
    ctr, cvr, fac, _ = designs(rng, p, nb); snaps, _, _ = run(rng, p, ctr, cvr, fac, 30)
    cpp0 = p["aov"] * p["margin"]; flat = {w: [x.ravel() for x in snaps[w]] for w in WINS}
    avg = {w: pool(*flat[w], cpp0) for w in WINS}
    s30 = score(*flat[30], avg[30], avg[30], weights[30])
    k = {"top": max(1, math.ceil(TOP * len(s30))), "best": 1, "avg": len(s30)}[mode]; top = np.argsort(-s30)[:k]
    return {w: dict(moc=pool(*[x[top] for x in flat[w]], cpp0), avg=avg[w]) for w in WINS}, snaps

def simulate(nb, quick):
    p = dict(P0); be = p["aov"] * p["margin"]; rng = np.random.default_rng(37); keep_n = math.ceil(TOP * p["n"])
    print(f"Giả định: CBO {p['budget']:.0f} USD mỗi ngày, 1 ad set, {p['n']} ad ảnh phẳng, test 14 ngày; giá trị đơn {p['aov']:.0f} USD, biên gộp {p['margin'] * 100:.0f}%, CPP hòa vốn {be:.1f} USD.")
    ctr, cvr, fac, cpp = designs(rng, p, nb)
    print(f"  CPP thật của các mẫu: trung vị {np.median(cpp):.0f} USD; {np.mean(cpp <= be) * 100:.0f}% mẫu là mẫu thắng thật (CPP thật ≤ hòa vốn).")
    snaps, _, _ = run(rng, p, ctr, cvr, fac, 30)
    sp7 = snaps[7][0]; sp14 = snaps[14][0]
    print(f"  Meta phân phối lệch: ad nhận nhiều nhất chiếm {np.mean(sp14.max(1) / sp14.sum(1)) * 100:.0f}% tiền sau 14 ngày; số ad chi tới {GATE:.0f} USD: {np.mean((sp7 >= GATE).sum(1)):.1f}/10 ở ngày 7, {np.mean((sp14 >= GATE).sum(1)):.1f}/10 ở ngày 14.")
    print(f"  Ad được Meta dồn tiền nhiều nhất trùng với mẫu tốt nhất thật trong {np.mean(np.argmin(cpp, 1) == np.argmax(sp14, 1)) * 100:.0f}% số lô.")
    print(f"  Số đơn trung bình mỗi ad: {snaps[1][3].mean():.2f} sau 1 ngày, {snaps[7][3].mean():.2f} sau 7 ngày, {snaps[14][3].mean():.2f} sau 14 ngày, {snaps[30][3].mean():.2f} sau 30 ngày.")

    HEAVY = {1: (0.1, 0.3, 0.3, 0.3), 7: (0.1, 0.2, 0.2, 0.5), 14: (0.1, 0.1, 0.2, 0.6), 30: (0.1, 0.1, 0.1, 0.7)}
    EQ = {w: (0.25, 0.25, 0.25, 0.25) for w in WINS}
    print("\n[1] Chọn trọng số: tương quan thứ hạng giữa điểm ở từng tuổi và CPP thật (1,0 = xếp hạng đúng hoàn toàn)")
    y = -np.log(cpp); grid = [(a, b, c, 10 - a - b - c) for a in range(11) for b in range(11 - a) for c in range(11 - a - b)]
    for w in WINS:
        f = snaps[w]; avg = pool(*f, be); L = log_index(*f, avg, avg)
        res = sorted(((spearman(L @ (np.array(g) / 10), y), g) for g in grid), reverse=True)
        single = [spearman(L[..., k], y) for k in range(4)]; c_ = lambda W: spearman(L @ np.array(W[w]), y)
        print(f"  {w:>2} ngày | chỉ CPM {single[0]:.3f} | chỉ CTR {single[1]:.3f} | chỉ CPC {single[2]:.3f} | chỉ CPP {single[3]:.3f} | tốt nhất trên lưới {res[0][0]:.3f} {tuple(x / 10 for x in res[0][1])} | bộ đang dùng {WEIGHTS[w]} {c_(WEIGHTS):.3f} | bằng nhau {c_(EQ):.3f} | nặng CPP {HEAVY[w]} {c_(HEAVY):.3f}")

    print("\n[2] Thư viện mốc theo tuổi (nhóm 37% ad tốt nhất ở ngày 30, đo lại ở từng tuổi)")
    lib, hs = library(np.random.default_rng(1), p, nb)
    for w in WINS:
        m, a = lib[w]["moc"], lib[w]["avg"]
        print(f"  mốc {w:>2} ngày: CPM {m['cpm']:.2f} | CTR {m['ctr'] * 100:.2f}% | CPC {m['cpc']:.2f} | CPP {m['cpp']:.1f}   (trung bình mọi ad: CPM {a['cpm']:.2f}, CTR {a['ctr'] * 100:.2f}%, CPC {a['cpc']:.2f}, CPP {a['cpp']:.1f})")
    print("  Nếu dùng mốc 30 ngày cho mọi tuổi thay vì mốc đúng tuổi, điểm của cùng một ad bị lệch:")
    for w in (1, 7, 14):
        f = [x.ravel() for x in hs[w]]
        a = score(*f, lib[w]["moc"], lib[w]["avg"], WEIGHTS[w]); b = score(*f, lib[30]["moc"], lib[30]["avg"], WEIGHTS[w])
        print(f"    ad {w:>2} ngày tuổi: điểm trung vị {np.median(a):.0f} với mốc đúng tuổi, {np.median(b):.0f} với mốc 30 ngày; tỷ lệ ad đạt từ {PASS:.0f} điểm: {np.mean(a >= PASS) * 100:.0f}% so với {np.mean(b >= PASS) * 100:.0f}%")
    if not quick:
        print("  Mốc ổn định sau bao nhiêu lô? Độ dao động của điểm mà một ad trung bình nhận được ở ngày 14, khi mốc dựng từ ít lô:")
        f = [x.ravel() for x in hs[14]]; a14 = lib[14]["avg"]
        for k in (1, 3, 10, 30):
            v, v1 = [], []
            for j in range(150):
                for mode, acc in (("top", v), ("best", v1)):
                    lb = library(np.random.default_rng(1000 + j), p, k, mode=mode)[0][14]
                    acc.append(float(score(a14["cpm"] * 1.0, 1000.0, 1000 * a14["ctr"], 1000 * a14["ctr"] * a14["cpc"] / a14["cpp"], lb["moc"], lb["avg"], WEIGHTS[14])) if False else
                               float(np.exp(np.array([math.log(lb["moc"]["cpm"] / a14["cpm"]), math.log(a14["ctr"] / lb["moc"]["ctr"]), math.log(lb["moc"]["cpc"] / a14["cpc"]), math.log(lb["moc"]["cpp"] / a14["cpp"])]) @ np.array(WEIGHTS[14])) * 100))
            print(f"    {k:>2} lô ({k * 10} ad): mốc nhóm 37% cho {np.mean(v):.0f} điểm ±{np.std(v):.0f} | mốc chỉ 1 ad tốt nhất cho {np.mean(v1):.0f} điểm ±{np.std(v1):.0f}")

    def evaluate(tag, hook, grad, seed=2026, pp=p, show=True):
        r = np.random.default_rng(seed); c, v, f_, tc = designs(r, pp, nb)
        _, cum, act = run(r, pp, c, v, f_, 14, hook)
        g = grad(cum, act, tc); bev = pp["aov"] * pp["margin"]
        test = cum[3].sum(1) * bev - cum[0].sum(1); scale = (g * pp["scale_spend"] * (bev / tc - 1)).sum(1); win = tc <= bev; ng = g.sum()
        out = dict(value=float(np.mean(test + scale)), test=float(np.mean(test)), scale=float(np.mean(scale)), grads=float(g.sum(1).mean()),
                   prec=float((g & win).sum() / max(ng, 1)), recall=float((g & win).sum() / max(win.sum(), 1)), se=float(np.std(test + scale) / math.sqrt(nb)))
        if show: print(f"  {tag:<52} tổng {out['value']:6.0f} ±{out['se']:.0f} | lãi test {out['test']:5.0f} | lãi scale {out['scale']:5.0f} | số mẫu chọn {out['grads']:.2f} | chọn đúng {out['prec'] * 100:3.0f}% | bắt được {out['recall'] * 100:3.0f}% mẫu thắng")
        return out
    def sc(cum, lib_, W, d, age_matched=True):
        m, pr = bench_at(lib_, d if age_matched else 30); return score(*cum, m, pr, W[min(WINS, key=lambda k: abs(math.log(d) - math.log(k)))])
    def keep_top(lib_, W, day, k, by="score"):
        def hook(d, cum, act):
            if d != day: return act
            s = sc(cum, lib_, W, d) if by == "score" else cum[2] / np.maximum(cum[1], 1)
            s = np.where(act, s, -np.inf); thr = -np.sort(-s, 1)[:, k - 1:k]; return act & (s >= thr)
        return hook
    def both(h1, h2): return lambda d, cum, act: h2(d, cum, h1(d, cum, act))
    def passed(lib_, W, line=PASS, age_matched=True):
        return lambda cum, act, tc: act & (sc(cum, lib_, W, 14, age_matched) >= line) & (cum[3] >= MIN_P)
    def top2(key):
        def grad(cum, act, tc):
            k = np.where(act & (cum[3] >= MIN_P), key(cum), -np.inf); idx = np.argsort(-k, 1)[:, :2]
            g = np.zeros_like(act); np.put_along_axis(g, idx, True, 1); return g & np.isfinite(k)
        return grad
    def gate_hook(lib_, W):
        return lambda d, cum, act: act & ~((cum[0] >= GATE) & (sc(cum, lib_, W, d) < 63))
    cpp_hook = lambda d, cum, act: act & ~((cum[0] >= GATE) & (cum[3] == 0))
    cpp_grad = lambda cum, act, tc: act & (cum[3] >= MIN_P) & (cum[0] / np.maximum(cum[3], 1) <= be)
    perfect = lambda cum, act, tc: tc <= be
    by_spend, by_ctr = top2(lambda c: c[0]), top2(lambda c: c[2] / np.maximum(c[1], 1))
    final = lambda lib_, W=WEIGHTS, k=keep_n, line=PASS: (keep_top(lib_, W, 7, k), passed(lib_, W, line))

    print(f"\n[3] So các cách làm trên cùng một ngân sách test (14 ngày × {p['budget']:.0f} USD = {14 * p['budget']:.0f} USD mỗi lô, {nb} lô, bộ số ngẫu nhiên khác với lúc chọn tham số).")
    print(f"    'Tổng' = lãi gộp của 14 ngày test + lãi kỳ vọng khi chạy tiếp mỗi mẫu được chọn thêm {p['scale_spend']:.0f} USD (tính bằng CPP thật). ± là sai số chuẩn.")
    evaluate("A. Để Meta tự chọn (lấy 2 ad chi nhiều nhất)", None, by_spend)
    evaluate(f"B. Chỉ nhìn CTR (ngày 7 giữ {keep_n}, lấy 2 ad CTR cao nhất)", keep_top(None, None, 7, keep_n, "ctr"), by_ctr)
    evaluate("C. Chỉ nhìn CPP (tắt ad chi 37 USD chưa có đơn)", cpp_hook, cpp_grad)
    evaluate("G. Điểm + cổng 37 USD (tắt khi <63, thắng khi ≥100)", gate_hook(lib, WEIGHTS), passed(lib, WEIGHTS, 100))
    evaluate(f"F. BẢN CHỐT: ngày 7 giữ {keep_n} điểm cao nhất, thắng ≥{PASS:.0f}", *final(lib))
    evaluate("F1. Như F, trọng số bằng nhau", *final(library(np.random.default_rng(1), p, nb, weights=EQ)[0], EQ))
    evaluate("F2. Như F, trọng số nặng CPP", *final(library(np.random.default_rng(1), p, nb, weights=HEAVY)[0], HEAVY))
    evaluate("F3. Như F, dùng mốc 30 ngày cho mọi tuổi", keep_top(lib, WEIGHTS, 7, keep_n), passed(lib, WEIGHTS, PASS, age_matched=False))
    evaluate("F4. Như F, không cắt ở ngày 7", None, passed(lib, WEIGHTS))
    evaluate("F5. Như F, thêm cắt ở ngày 1 (giữ 8)", both(keep_top(lib, WEIGHTS, 1, 8), keep_top(lib, WEIGHTS, 7, keep_n)), passed(lib, WEIGHTS))
    evaluate("P. Chọn đúng hoàn toàn mẫu thắng thật, không cắt", None, perfect)

    print("\n[4] 'Tổng' khi đổi số ad giữ lại ở ngày 7 (dòng) và ngưỡng thắng ở ngày 14 (cột)")
    lines = (60, 70, 80, 85, 90, 100, 115); print("        " + "".join(f"{g:>7}" for g in lines))
    for k in (2, 3, 4, 5, 7, 10):
        print(f"   {k:>4} " + "".join(f"{evaluate('', *final(lib, k=k, line=g), show=False)['value']:>7.0f}" for g in lines))

    if not quick:
        def row(tag, pp, seed):
            lb = library(np.random.default_rng(seed), pp, nb)[0]; e = lambda h, g: evaluate("", h, g, pp=pp, show=False)
            a, b, c_, f_, pf = e(None, by_spend), e(keep_top(None, None, 7, keep_n, "ctr"), by_ctr), e(cpp_hook, cpp_grad), e(*final(lb)), e(None, perfect)
            print(f"  {tag:<34} Meta tự chọn {a['value']:5.0f} | chỉ CTR {b['value']:5.0f} | chỉ CPP {c_['value']:5.0f} | bản chốt {f_['value']:5.0f} (chọn đúng {f_['prec'] * 100:.0f}%, bắt {f_['recall'] * 100:.0f}%) | chọn đúng hoàn toàn {pf['value']:5.0f}")
        print("\n[5] Độ nhạy theo giả định (sai số chuẩn mỗi ô khoảng ±14)")
        for rho in (-0.3, 0.0, 0.3, 0.6): pp = dict(p); pp["rho"] = rho; row(f"bấm nhiều ↔ mua nhiều, tương quan {rho:+.1f}", pp, 2)
        for sdv in (0.25, 0.45, 0.70): pp = dict(p); pp["sd_cvr"] = sdv; row(f"sức mua giữa các mẫu lệch {sdv}", pp, 6)
        for bud in (26.5, 53.0, 106.0): pp = dict(p); pp["budget"] = bud; row(f"ngân sách {bud:.0f} USD mỗi ngày", pp, 3)
        for kap in (0.0, 2.5, 5.0, 8.0): pp = dict(p); pp["kappa"] = kap; row(f"Meta dồn tiền, số mũ {kap}", pp, 4)
        for ss in (250.0, 1000.0): pp = dict(p); pp["scale_spend"] = ss; row(f"chạy tiếp {ss:.0f} USD mỗi mẫu được chọn", pp, 1)

def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("bench", "score", "simulate"): sys.exit(__doc__)
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    cpp0 = float(opt("--breakeven-cpp", 59.5))
    if a[0] == "bench": cmd_bench(a[1], opt("--out", "moc.json"), cpp0)
    elif a[0] == "score": cmd_score(a[1], opt("--bench"), cpp0, int(opt("--n", 10)))
    else: simulate(int(opt("--batches", 8000)), "--quick" in a)

if __name__ == "__main__":
    main()

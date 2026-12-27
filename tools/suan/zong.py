"""把所有原始计数算成网页要用的 assets/data.js。用法：python3 tools/suan/zong.py <原始数据目录>（目录里有 shi/ lun/ misc/，来自 raw-* 三个分支）"""
import csv, glob, gzip, json, sys
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; RAW = Path(sys.argv[1]); sys.path.insert(0, str(ROOT / 'tools'))
from nations import NATIONS, SUBFIELD_ZH
R = list(csv.DictReader(open(ROOT / 'data/topics.csv', encoding='utf8')))
NAT = [n[0] for n in NATIONS]; NM = [n[1] for n in NATIONS]; h = np.array([n[2] == 'hum' for n in NATIONS]); core = np.isin(NAT, ['hist', 'lit', 'phil']); soc = h & ~core
nat = np.array([NAT.index(r['nation']) for r in R]); prov = np.array([r['province'] for r in R]); GS = (core, soc, ~h)
L1, L2, LK = (np.load(RAW / f'lun/{f}.npz') for f in ('l1', 'l2', 'links'))
by = lambda a: np.array([a[nat == i].sum(0) for i in range(30)]).astype(float)
r1 = lambda a, k=1: np.round(np.asarray(a, float), k).tolist()
D = {'nat': NM, 'grp': [0 if core[i] else 1 if soc[i] else 2 for i in range(30)]}
D['ren'] = json.load(open(ROOT / 'build/renwu.json'))['5']; D['shumu'] = json.load(open(ROOT / 'build/shumu.json'))
# 国会图书馆
C, N, NC = Counter(), 0, 0
for f in glob.glob(str(RAW / 'shi/loc-*/loc_*.json')):
    j = json.load(open(f)); N += j['n']; NC += j['nocls']
    for d, g, l, v in j['d']: C[(d, g, l)] += v
K = {**{c: 0 for c in 'ABCDEFMNPZ'}, **{c: 1 for c in 'GHJKL'}, **{c: 2 for c in 'QRSTUV'}}
def loc(lang=None):
    o = []
    for d in range(1800, 2020, 10):
        t = [0, 0, 0]
        for (dd, g, l), v in C.items():
            if dd == d and g in K and (lang is None or l == lang): t[K[g]] += v
        if sum(t) > 300: o.append([d, *t])
    return o
D['loc'] = loc(); D['locchi'] = loc('chi'); D['locn'] = [N, NC]
# 论文 1950—2025
Y = slice(150, 226); V, X, O = by(L1['vol'])[:, Y], by(L1['volx'])[:, Y], by(L1['volc'])[:, Y]
D['lun'] = {k: {'n': A.sum(0).astype(int).tolist(), 's': [r1(100 * A[i] / A.sum(0), 2) for i in np.where(h)[0]]} for k, A in (('all', V), ('x', X), ('c', O))}; D['hs'] = np.where(h)[0].tolist()
D['abs'] = {k: [A[m].sum(0).astype(int).tolist() for m in GS] for k, A in (('all', V), ('x', X))}
# 学生：中国本科在校生（教育部、统计年鉴），美国学士（NCES 322.10），各国毕业生（UNESCO）
CN = {1997: (1986125, 192847, 871281, 78225, 192220), 1998: (2234647, 221078, 966763, 87356, 210734), 2004: (7378436, 845784, 2424903, 164514, 558369), 2006: (9433395, 1041387, 2958802, 188067, 688777), 2007: (10243030, 1100855, 3205516, 197269, 736800), 2008: (11042207, 1152206, 3475740, 204809, 778706), 2009: (11798511, 1201046, 3718959, 213986, 830050),
      2010: (12656132, 1251280, 3995779, 226030, 883847), 2011: (13496577, 1287275, 4275808, 235342, 942912), 2015: (15766848, 1077234, 5247875, 275293, 1152058), 2019: (17508204, 1180999, 5879763, 293879, 1348593), 2021: (18931044, 1272888, 6439996, 315781, 1508482), 2022: (19656436, 1314583, 6742664, 330960, 1599714)}
D['cn'] = [[y, round(100 * (1 - sum(v[1:]) / v[0]), 1)] for y, v in CN.items()]; D['cn0'] = [[1947, 47.6], [1949, 33.1], [1952, 22.5], [1957, 9.6], [1960, 6.6]]
CH = {1997: 3612 + 194673 + 27454, 1998: 3899 + 230290 + 30531, 2004: 5886 + 1191886 + 45299, 2008: 8316 + 2058291 + 57444, 2011: 9187 + 2534078 + 67854, 2015: 9357 + 1474010 + 73419 + 1489311, 2021: 11864 + 1862465 + 98705 + 1862791, 2022: 12400 + 1925719 + 107200 + 1941644}
D['cnh'] = [[y, round(100 * v / CN[y][0], 1)] for y, v in CH.items()]
US = {'y': [1970, 1975, 1980, 1985, 1990, 1995, 2000, 2005, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021]}
import html, re
t = open(next(RAW.glob('misc/misc-nces/*322.10.html')), encoding='utf8', errors='replace').read(); T = {}
for tr in re.findall(r'<tr.*?</tr>', t, re.S | re.I):
    c = [re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', x))).strip() for x in re.findall(r'<t[dh].*?</t[dh]>', tr, re.S | re.I)]
    if len(c) > 15 and c[0] and re.match(r'[\d,]+$', c[1]): T[c[0].rstrip('0123456789')] = [int(x.replace(',', '')) for x in c[1:]]
s = lambda *k: np.sum([T[x] for x in k], 0); tot = s('Total')
D['us'] = [[y + 1, round(a, 2), round(b, 2)] for y, a, b in zip(US['y'], 100 * s('English language and literature/letters', 'Foreign languages, literatures, and linguistics', 'Philosophy and religious studies') / tot, 100 * s('Computer and information sciences and support services') / tot)]
A = {}
for r in csv.DictReader(gzip.open(RAW / 'shi/misc-uis/uis_OPRI_NATIONAL.csv.gz', 'rt', encoding='utf8')):
    if r['INDICATOR_ID'] == 'FOSGP.5T8.F200' and r['VALUE']: A.setdefault(r['COUNTRY_ID'], {})[int(r['YEAR'])] = float(r['VALUE'])
P = [c for c, a in A.items() if len(set(range(2000, 2024)) & set(a)) >= 18]; D['uis'] = []
for y in range(2000, 2024):
    v = [np.interp(y, sorted(A[c]), [A[c][z] for z in sorted(A[c])]) for c in P]; D['uis'].append([y, round(float(np.median(v)), 2), round(float(np.mean(v)), 2)])
D['uisn'] = len(P); last = [(c, A[c]) for c in P]; f = lambda a, lo, hi: np.mean([a[y] for y in range(lo, hi) if y in a]) if any(y in a for y in range(lo, hi)) else np.nan
ch = [(c, f(a, 2000, 2004), f(a, 2020, 2024)) for c, a in last]; D['uisud'] = [int(sum(b > a for _, a, b in ch)), int(sum(b < a for _, a, b in ch))]; D['uisc'] = [[c, round(a, 1), round(b, 1)] for c, a, b in ch if a == a and b == b]
# 引用贸易：五年一段，文科十国 × 三十国
F = L2['fx'].sum(0).astype(float)[:, :, :30]; per = [(a, a + 5) for a in range(1950, 2025, 5)]; per[-1] = (2020, 2026); D['per'] = per
# 科学史、社科类考古、人文综合、文物保护、博物馆学几类混进了许多旧的医学、化学文章，算文理往来时剔去
PV = sorted({(r['nation'], r['province']) for r in R}); pc = np.array([core[NAT.index(n)] and p not in ('1207', '3302', '1206', '1209', '1200') for n, p in PV]); fin, fo = L2['fin'].astype(float), L2['fout'].astype(float); fo = fo[:, :, :30]; cl = lambda i: [k for k, (n, p) in enumerate(PV) if n == NAT[i] and (not core[i] or pc[k])]
D['out'] = [[[int(fin[a - 1950:b - 1950, j][:, cl(i)].sum()) for j in range(30)] for i in D['hs']] for a, b in per]; D['inn'] = [[[int(fo[a - 1950:b - 1950, cl(i)][:, :, j].sum()) for j in range(30)] for i in D['hs']] for a, b in per]
q = lambda m, a, b: F[max(0, a - 1950):b - 1949][:, m]
D['jie'] = [[y, *[round(100 * a[max(0, y - 1951):y - 1948].sum() / q(~h, y - 1, y + 1).sum(), 2) for a in (fin[:, ~h][:, :, pc], F[:, ~h][:, :, soc])]] for y in range(1955, 2025)]   # 理工农医的参考文献里，文科占多少
ai = NAT.index('ai'); D['ai'] = [[y, *[round(100 * F[y - 1952:y - 1947, ai][:, m].sum() / F[y - 1952:y - 1947, ai].sum(), 2) for m in (core, soc)], round(100 * F[y - 1952:y - 1947, ai][:, NAT.index('lit')].sum() / F[y - 1952:y - 1947, ai].sum(), 2)] for y in range(1960, 2024)]
D['net'] = [[y, round(float((fin[y - 1951:y - 1948][:, ~core][:, :, pc]).sum() / fo[y - 1951:y - 1948][:, pc][:, :, ~core].sum()), 3)] for y in range(1955, 2025)]
D['self'] = [[NM[i], *[round(100 * q(np.arange(30) == i, y - 2, y + 2)[:, :, h].sum() / q(np.arange(30) == i, y - 2, y + 2).sum(), 1) for y in (1970, 1990, 2010, 2023)]] for i in np.where(~h)[0]]
# 谁在用
W = L1['wiki'].astype(float); wl = ['de', 'en', 'es', 'fr', 'ja', 'ru', 'zh']; sh = lambda a: r1([100 * a[m].sum() / a.sum() for m in GS], 1)
now = F[70:76].sum((0, 1)); D['use'] = {'pub': sh(X[:, 70:76].sum(1)), 'core': sh(O[:, 70:76].sum(1)), 'cite': sh(now), 'patent': sh(by(LK['patent_l']).sum(1)), 'news': sh(by(LK['news_l']).sum(1)), 'tweet': sh(by(LK['tweet_l']).sum(1)), 'nsf': sh(by(LK['nsf_l']).sum(1)), 'nih': sh(by(LK['nih_l']).sum(1)), **{'w_' + l: sh(by(W[j, :, :, 1]).sum(1)) for j, l in enumerate(wl)}}
pu = np.load(ROOT / 'data/pucha.npz'); la = by(pu['land']); D['use']['top'] = sh(la[:, 40:45].sum(1)); D['top'] = [[1980 + k, *r1([100 * la[m][:, max(0, k - 1):k + 2].sum() / la[:, max(0, k - 1):k + 2].sum() for m in GS[:2]], 2)] for k in range(0, 45)]
XY = by(L1['volx'])[:, 150:221].sum(1); VY = by(L1['vol'])[:, 200:221].sum(1)
D['per1'] = {'w_en': r1([1e4 * by(W[1, :, :, 0])[m][:, 150:221].sum() / XY[m].sum() for m in GS], 0), **{k: r1([1e4 * by(LK[k + '_p'])[m][:, 200:221].sum() / VY[m].sum() for m in GS], 0) for k in ('patent', 'news', 'tweet', 'nih', 'nsf')}}
D['policy'] = {'f': ['人文与社科', '生物医学与健康', '生命与地球科学', '物理与工程', '数学与计算机'], 'pub': [8.5, 37.2, 13.8, 29.8, 10.8], 'cite': [38.1, 40.1, 17.4, 2.6, 1.8], 'cov': [12.34, 5.72, 5.96, .62, .93]}
# 水质：Crossref 登记的，三年滑动
S = lambda k: L1[k][1].astype(float); w3 = lambda a, y: a[..., y - 1801:y - 1798, :].sum(-2); yr = list(range(1950, 2026)); au, lg, ty, fu = S('aut'), S('lang'), S('typ'), S('fund')
def ser(f): return [[round(float(f(m, min(y, 2024))), 2) for y in yr] for m in GS]
D['zhi'] = {'y': yr, 'solo': ser(lambda m, y: 100 * w3(au[m].sum(0), y)[1] / w3(au[m].sum(0), y)[1:].sum()), 'big': ser(lambda m, y: 100 * w3(au[m].sum(0), y)[5:].sum() / w3(au[m].sum(0), y)[1:].sum()), 'en': ser(lambda m, y: 100 * w3(lg[m].sum(0), y)[0] / w3(lg[m].sum(0), y)[:17].sum()), 'book': ser(lambda m, y: 100 * w3(ty[m].sum(0), y)[4:].sum() / w3(ty[m].sum(0), y).sum()), 'fund': ser(lambda m, y: 100 * fu[m][:, y - 1801:y - 1798].sum() / w3(ty[m].sum(0), y).sum())}
AG = L2['age'].astype(float); med = lambda a: float(np.interp(.5, a.cumsum() / a.sum(), np.arange(len(a)) + .5)); ag = lambda m, y: AG[max(0, y - 1951):y - 1948][:, m].sum((0, 1))
D['zhi']['age'] = [[round(med(ag(m, min(y, 2024))), 2) for y in yr] for m in GS]; D['zhi']['old'] = [[round(100 * ag(m, min(y, 2024))[51:].sum() / ag(m, min(y, 2024)).sum(), 2) for y in yr] for m in GS]
a = AG[70:76].sum(0); B = [0, 3, 6, 11, 21, 51, 101, 201, 228]; D['shen'] = [[s, e - 1, int(a[:, s:e].sum()), *r1([100 * a[m][:, s:e].sum() / a[:, s:e].sum() for m in GS], 1)] for s, e in zip(B, B[1:])]
D['lang24'] = [[LL, *r1([100 * w3(lg[m].sum(0), 2024)[j] / w3(lg[m].sum(0), 2024)[:17].sum() for m in GS], 1)] for j, LL in enumerate(['英', '中', '西', '法', '德', '葡', '俄', '日', '韩', '印尼', '意', '阿', '土', '波', '乌', '荷', '其他'])]
# 流量：文科每个省（二级学科）逐年份额（万分比，Crossref），每个主题五年一格篇数
x, v = L1['volx'].astype(float), L1['vol'].astype(float); tot = x.sum(0); D['sheng'] = []
smooth = lambda s: np.convolve(np.pad(s, 1, mode='edge'), np.ones(3) / 3, 'valid')
for n, p in PV:
    i = NAT.index(n)
    if not h[i]: continue
    m = (nat == i) & (prov == p); s = smooth(1e4 * x[m].sum(0)[Y] / tot[Y]); D['sheng'].append([SUBFIELD_ZH.get(p, p), i, r1(s, 1), int(x[m][:, 223:226].sum() / 3)])
D['ti'] = []; T5 = np.add.reduceat(x[:, 150:225], range(0, 75, 5), axis=1); TT = T5.sum(0)
for k in np.where(h[nat])[0]: D['ti'].append([R[k]['zh'], R[k]['en'], int(nat[k]), SUBFIELD_ZH.get(prov[k], prov[k]), T5[k].astype(int).tolist()])
D['t5'] = TT.astype(int).tolist()
# 石鱼：主题份额五年内跌三成，十年内能不能回到九成
def fish(M, m):
    S = M / M.sum(0); t = ok = 0; L = []
    for k in np.where(m)[0]:
        s = np.convolve(S[k], np.ones(3) / 3, 'same'); y = 1960
        while y <= 2010:
            if M[k, y - 1801:y - 1798].sum() >= 90 and s[y - 1795] < s[y - 1800] * .7:
                t += 1; b = s[y - 1795:y - 1784].max() >= s[y - 1800] * .9; ok += b; L.append((b, k, y)); y += 10
            else: y += 1
    return t, ok, L
D['fish'] = {}
for nm_, M in (('all', v), ('x', x)):
    z = [fish(M, m[nat]) for m in GS]; D['fish'][nm_] = [[a, b, round(100 * b / a, 1)] for a, b, _ in z]
# 分流谱
FE = []
for l in (ROOT / 'data/fenliu.txt').read_text('utf8').splitlines():
    if not l or l[0] == '#': continue
    c = l.split('｜'); 
    if c[3] == '隐': continue
    m = np.zeros(len(R), bool)
    for q_ in c[6].split():
        if q_[0] == '-': m &= prov != q_[1:]; continue
        m |= (prov == q_) if q_.isdigit() else (nat == NAT.index(q_))
    FE.append([c[0], c[1], int(c[2]), c[3], c[4], c[5], m])
used = sum(f[6].astype(int) for f in FE); print('分流谱：没归到的主题', int((used == 0).sum()), '重复', int((used > 1).sum()), {R[k]['nation'] + R[k]['province'] for k in np.where(used != 1)[0]})
D['fen'] = [[*f[:6], r1(smooth(100 * x[f[6]].sum(0)[Y] / tot[Y]), 2)] for f in FE]
J = json.dumps(D, ensure_ascii=False, separators=(',', ':'), default=lambda o: o.item()); (ROOT / 'build/data.json').write_text(J, 'utf8'); (ROOT / 'assets/data.js').write_text('window.D=' + J + ';', 'utf8')
print((ROOT / 'assets/data.js').stat().st_size // 1024, 'KB')
for k in ('loc', 'locchi', 'locn', 'cn', 'cnh', 'us', 'uis', 'uisud', 'use', 'per1', 'fish', 'shen'): print(k, D[k])
print('jie', D['jie'][::8]); print('ai', D['ai'][::8]); print('net', D['net'][::6]); print('top', D['top'][::6]); print([ (f[1], f[6][-1]) for f in D['fen']])

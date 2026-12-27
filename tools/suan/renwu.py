"""名人这把尺：维基数据里以学问为业的人，按“生年 + 40”放到时间轴上，三类各占多少。人次，一人兼两业算两次。"""
import json, sys
from pathlib import Path
import numpy as np
from zhiye import WEN, SHE, LI
ROOT = Path(__file__).resolve().parents[2]; RAW = Path(sys.argv[1]) / 'shi/misc-people'
G = {q: 0 for q in WEN} | {q: 1 for q in SHE} | {q: 2 for q in LI}
def load(s):
    T = {}
    for l in list(open(RAW / f'people_{s}.tsv', encoding='utf8'))[1:]:
        o, b, n = l.rstrip('\n').split('\t'); q = o.split('/')[-1].rstrip('>')
        if q in G and b: T.setdefault(int(float(b.split('^^')[0].strip('"'))) * 10, np.zeros(3))[G[q]] += int(n.split('^^')[0].strip('"'))
    return T
def series(s):
    T = load(s); D = np.array(sorted(T)); N = np.array([T[d] for d in D]); out = []
    for y in list(range(-600, 1400, 20)) + list(range(1400, 1700, 10)) + list(range(1700, 2016, 5)):
        b = y - 40; w = np.interp(b, [-700, 1300, 1500, 1700, 1800, 1950], [90, 60, 30, 14, 9, 6]); k = np.exp(-.5 * ((D + 5 - b) / w) ** 2); v = (N * k[:, None]).sum(0)
        out.append([y, *np.round(100 * v / v.sum(), 2).tolist(), int(N[np.abs(D + 5 - b) <= 1.5 * w].sum())])
    return out
R = {str(s): series(s) for s in (5, 15, 40)}; R['n'] = {str(s): int(sum(v.sum() for v in load(s).values())) for s in (5, 15, 40)}
json.dump(R, open(ROOT / 'build/renwu.json', 'w'))
if __name__ == '__main__':
    print(R['n']); [print(r) for r in R['5'][::12]]

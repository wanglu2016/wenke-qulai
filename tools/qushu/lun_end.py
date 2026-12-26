"""汇总第二遍，配上书名。"""
from common import *
A, B, O = Path('in1'), Path('in2'), Path('out'); O.mkdir(exist_ok=True); t = {}; K = {'ex': [], 'im': []}
for p in sorted(B.glob('**/l2_*.npz')):
    x = np.load(p)
    for k in ('fin', 'fout', 'age', 'fx'): t[k] = t.get(k, 0) + x[k]
    for k in K: K[k].append((x[k + 'k'], x[k + 'v']))
np.savez_compressed(O / 'l2.npz', **{k: v.astype(np.int32) for k, v in t.items()})
T = {r[0]: r for r in json.load(open(next(A.glob('**/titles.json'))))['titles']}; R = {}
for nm, L in K.items():
    k = np.concatenate([a for a, _ in L]); v = np.concatenate([b for _, b in L]); wid = k >> np.uint64(8); era = ((k >> np.uint64(5)) & np.uint64(7)).astype(int); g = (k & np.uint64(31)).astype(int)
    u, j = np.unique(wid, return_inverse=True); E = np.zeros((len(u), 8), np.int64); np.add.at(E, (j, era), v); tot = E.sum(1); pick = set(np.argsort(-tot)[:1200].tolist())
    for e in range(8): pick |= set(np.argsort(-E[:, e])[:200].tolist())
    pick = np.array(sorted(pick)); G = np.zeros((len(u), 30), np.int32) if len(u) < 4e7 else None; np.add.at(G, (j, g), v)
    R[nm] = [[int(u[p]), *(T.get(int(u[p]), [0, -1, 0, 0, '', ''])[1:]), E[p].tolist(), G[p].tolist()] for p in pick]
    print(nm, len(u), int(v.sum()), len(R[nm]))
json.dump(R, open(O / 'jinchukou.json', 'w'), ensure_ascii=False)
for f in ('l1.npz', 'links.npz', 'wtop.json', 'newsdom.json', 'newstop.json', 'patenttop.json'):
    for p in A.glob(f'**/{f}'): (O / f).write_bytes(p.read_bytes())

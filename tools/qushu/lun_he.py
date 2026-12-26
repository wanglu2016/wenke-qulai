"""合并第一遍；再数专利、新闻与博客、推特、美国两大基金会各自碰到哪些学问。"""
from common import *
import gc, heapq
IN, O = Path('in1'), Path('out'); O.mkdir(exist_ok=True); t = {}
for p in sorted(IN.glob('**/l1_*.npz')):
    x = np.load(p)
    for k in x.files: t[k] = t.get(k, 0) + x[k]
np.savez_compressed(O / 'l1.npz', **{k: v.astype(np.int32) for k, v in t.items()})
T, W, wl = [], [], []
for p in sorted(IN.glob('**/ti_*.json')): d = json.load(open(p)); T += d['titles']; W += d['wtop']; wl = d['wl']
json.dump({'titles': T, 'wl': wl}, open(O / 'titles.json', 'w'), ensure_ascii=False)
b = {}
for r in W: b.setdefault((r[0], r[2]), []).append(r)
json.dump([r for v in b.values() for r in sorted(v, key=lambda r: -r[4])[:3]], open(O / 'wtop.json', 'w'), ensure_ascii=False)
ps = sorted(IN.glob('**/ix_*.npy')); n = sum(np.load(p, mmap_mode='r').shape[0] for p in ps); ix = np.empty(n, np.uint64); a = 0
for p in ps: v = np.load(p); ix[a:a + len(v)] = v; a += len(v); del v; p.unlink()
gc.collect(); ix.sort(kind='quicksort'); np.save(O / 'ix.npy', ix); print('索引', n, flush=True)
def look(w):
    """论文编号 → 主题、年份"""
    j = np.searchsorted(ix, w.astype(np.uint64) << np.uint64(21)); j[j == n] = 0; m = ix[j]; ok = (m >> np.uint64(21)) == w; lo = (m & np.uint64((1 << 21) - 1)).astype(np.int64)
    return ok, lo >> 8, np.minimum((lo & 255), NY - 1)
c = connect('4GB'); B = 'https://storage.googleapis.com/sciscinet-neo/v2/'; out = {}
def tab(name, sql, extra=None, ne=0):
    r = run(c, sql); w = plain(r['w'], np.uint64); ok, k, y = look(w); a = plain(r['n'], np.int64)
    print(name, len(w), ok.mean(), flush=True); P = np.zeros((NT, NY), np.int64); L = P.copy(); np.add.at(P, (k[ok], y[ok]), 1); np.add.at(L, (k[ok], y[ok]), a[ok]); out[name + '_p'], out[name + '_l'] = P, L
def ev(name, sql, ne):
    r = run(c, sql); w = plain(r['w'], np.uint64); ok, k, y = look(w); E = np.zeros((NT, ne), np.int64); np.add.at(E, (k[ok], plain(r['e'], int)[ok]), plain(r['n'], np.int64)[ok]); out[name + '_e'] = E
S = lambda n: f"read_parquet('{B}{n}.parquet')"
def go(f):
    try: f()
    except Exception as e: print('没成', str(e)[:400], flush=True)
go(lambda: tab('patent', f"select substr(paperid,2)::ubigint w, count(distinct patent) n from {S('sciscinet_link_patents')} group by 1"))
NB = [0, 4490855, 4890335, 5377354, 6009555, 6836899, 7640598, 8925112, 10524402]
pc = "case " + ' '.join(f'when p>={NB[j]} then {j}' for j in range(len(NB) - 1, -1, -1)) + ' end'
go(lambda: ev('patent', f"select w, ({pc}) e, count(*) n from (select substr(paperid,2)::ubigint w, try_cast(regexp_extract(patent,'^us-(\\d+)-',1) as ubigint) p from {S('sciscinet_link_patents')} where patent like 'us-%') where p is not null group by all", len(NB)))
go(lambda: tab('news', f"select substr(paperid,2)::ubigint w, count(distinct newsfeed_id) n from {S('sciscinet_link_newsfeed')} group by 1"))
go(lambda: ev('news', f"select substr(paperid,2)::ubigint w, least(greatest(left(timestamp,4)::int-2000,0),26) e, count(*) n from {S('sciscinet_newsfeed_metadata')} where timestamp is not null group by all", 27))
go(lambda: tab('tweet', f"select substr(paperid,2)::ubigint w, count(distinct tweet_id) n from {S('sciscinet_link_twitter')} group by 1"))
go(lambda: tab('nsf', f"select substr(paperid,2)::ubigint w, count(distinct award_id) n from {S('sciscinet_link_nsf')} group by 1"))
go(lambda: tab('nih', f"select substr(paperid,2)::ubigint w, count(distinct award_id) n from {S('sciscinet_link_nih')} group by 1"))
try:
    dom = c.execute(f"select regexp_extract(subj_id,'^https?://(?:www\\.)?([^/]+)',1) d, count(*) n from {S('sciscinet_newsfeed_metadata')} group by 1 order by 2 desc limit 60").fetchall(); json.dump(dom, open(O / 'newsdom.json', 'w'))
    r = c.execute(f"select substr(paperid,2)::ubigint w, any_value(doi), count(*) n from {S('sciscinet_newsfeed_metadata')} group by 1 order by 3 desc limit 40000").fetchall()
    w = np.array([x[0] for x in r], np.uint64); ok, k, y = look(w); json.dump([[int(x[0]), x[1], x[2], int(k[j]), int(y[j]) + Y0] for j, x in enumerate(r) if ok[j] and HSS[NAT_OF[k[j]]]][:400], open(O / 'newstop.json', 'w'))
    r = c.execute(f"select substr(paperid,2)::ubigint w, count(distinct patent) n from {S('sciscinet_link_patents')} group by 1 order by 2 desc limit 1500000").fetchall()
    w = np.array([x[0] for x in r], np.uint64); ok, k, y = look(w); json.dump([[int(x[0]), x[1], int(k[j]), int(y[j]) + Y0] for j, x in enumerate(r) if ok[j] and HSS[NAT_OF[k[j]]]][:400], open(O / 'patenttop.json', 'w'))
except Exception as e: print('榜', str(e)[:300])
np.savez_compressed(O / 'links.npz', **out); print({k: int(v.sum()) for k, v in out.items()})

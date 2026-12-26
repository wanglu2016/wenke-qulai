"""论文第二遍：1950—2026 年的每一条引用。谁引谁（国 × 省）、引多老的书、文科最被外人借用的著作、文科最爱借的外来货。"""
from common import *
i, n = int(sys.argv[1]), int(sys.argv[2]); limit = int(os.environ.get('LIMIT') or 0); O = Path('out'); O.mkdir(exist_ok=True)
ix = np.load(next(Path('in').glob('**/ix.npy'))); meta = np.empty(len(ix), np.uint32)
for a in range(0, len(ix), 20_000_000): s = slice(a, a + 20_000_000); meta[s] = ix[s] & np.uint64((1 << 21) - 1); ix[s] >>= np.uint64(21)
YA = 1950; N2 = Y1 - YA + 1
c = connect('5GB'); fin = np.zeros((N2, NN, NP), np.int64); fout = np.zeros((N2, NP, NN), np.int64); age = np.zeros((N2, NN, 228), np.int64); fx = np.zeros((2, N2, NN, NN + 1), np.int64)
acc = {'ex': [], 'im': []}
def squash(L, m=1):
    k = np.concatenate([x[0] for x in L]); v = np.concatenate([x[1] for x in L]); u, j = np.unique(k, return_inverse=True); w = np.bincount(j, v).astype(np.int64); q = w >= m; return [(u[q], w[q])]
fs = shard(i, n, limit); t0 = time.time()
for q, u in enumerate(fs):
    r = run(c, f"""select k, y, cr, coalesce(try_cast(substr(r,23) as ubigint),0) w from (select t.k k, cr, publication_year-{YA} y, unnest(referenced_works) r from (select publication_year, coalesce(list_contains(indexed_in,'crossref'),false)::int cr, primary_topic.id tid, referenced_works from read_parquet('{u}')
        where publication_year between {YA} and {Y1} and type in {TYPES} and not coalesce(is_xpac,false) and {counted('primary_location.source.display_name','title','publication_year')}) p join t on p.tid=t.id)""")
    k, y, w, x = plain(r['k'], np.int64), plain(r['y'], np.int64), plain(r['w'], np.uint64), plain(r['cr'], np.int64); o = np.argsort(w); k, y, w, x = k[o], y[o], w[o], x[o]
    j = np.searchsorted(ix, w); j[j == len(ix)] = 0; ok = ix[j] == w; k, y, w, x, m = k[ok], y[ok], w[ok], x[ok], meta[j[ok]]
    ct = (m >> 8).astype(np.int64); py = (m & 255).astype(np.int64) + 1800; a = np.clip(y + YA - py, 0, 227); sn, cn = NAT_OF[k], NAT_OF[ct]
    fin += np.bincount((y * NN + sn) * NP + PROV_OF[ct], minlength=N2 * NN * NP).reshape(N2, NN, NP)
    fout += np.bincount((y * NP + PROV_OF[k]) * NN + cn, minlength=N2 * NN * NP).reshape(N2, NP, NN)
    age += np.bincount((y * NN + sn) * 228 + a, minlength=N2 * NN * 228).reshape(N2, NN, 228)
    fx += np.bincount(((x * N2 + y) * NN + sn) * (NN + 1) + cn, minlength=2 * N2 * NN * (NN + 1)).reshape(2, N2, NN, NN + 1)
    era = ((y + YA) // 10 - 195).astype(np.uint64)                       # 五十年代 0 … 二十年代 7
    for nm, z in (('ex', HSS[cn] & ~HSS[sn]), ('im', ~HSS[cn] & HSS[sn])):
        key = (w[z] << np.uint64(8)) | (era[z] << np.uint64(5)) | sn[z].astype(np.uint64); u_, v_ = np.unique(key, return_counts=True); acc[nm].append((u_, v_))
        if len(acc[nm]) > 25: acc[nm] = squash(acc[nm])
    if q % 10 == 0 or limit: print(q + 1, len(fs), int(fin.sum()), f'{time.time()-t0:.0f}s', flush=True)
ex, im = squash(acc['ex'], 2)[0], squash(acc['im'], 2)[0]
np.savez_compressed(O / f'l2_{i}.npz', fin=fin, fout=fout, age=age, fx=fx, exk=ex[0], exv=ex[1], imk=im[0], imv=im[1]); print('完成', len(ex[0]), len(im[0]), f'{time.time()-t0:.0f}s')

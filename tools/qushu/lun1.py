"""论文第一遍：1800—2026 年，逐主题逐年计数；语言、文体、作者数、国家、有没有资助；维基百科引用到的论文；给第二遍用的索引。"""
from common import *
i, n = int(sys.argv[1]), int(sys.argv[2]); limit = int(os.environ.get('LIMIT') or 0); O = Path('out'); O.mkdir(exist_ok=True)
c = connect('9GB'); wk = sorted(Path('in').glob('**/wiki_*.parquet'))
WL = [p.stem[5:] for p in wk]
if wk: c.execute(f"create table wd as select 'https://doi.org/'||doi doi, n, lang from read_parquet({[str(p) for p in wk]})")
vol = np.zeros((NT, NY), np.int64); Z = lambda *s: np.zeros(s, np.int64)
# 末尾一维 x：有没有在 Crossref 登记。微软学术 2021 年底停办，没有 DOI 的成果从此大半收不进来，只看总数会把“少收”当成“少写”
lang, typ, aut, cty, fund = Z(2, NN, NY, len(LANGS)), Z(2, NN, NY, 6), Z(2, NN, NY, 8), Z(2, NN, NY, len(CTRY)), Z(2, NN, NY)
volx, volc = vol.copy(), vol.copy()                                  # 只数 Crossref 登记过的；只数核心来源的
wiki = Z(len(WL), NT, NY, 2); index, titles, wtop = [], [], []
NATC = 'case ' + ' '.join(f'when k in ({",".join(str(t) for t in np.where(NAT_OF[:-1] == q)[0])}) then {q}' for q in range(NN)) + ' end'
c.execute(f'create table nt as select k, ({NATC})::utinyint g from t')
fs = shard(i, n, limit); t0 = time.time()
def add(a, sql, *ix):
    r = run(c, sql); np.add.at(a, tuple(plain(r[x], int) for x in ix), plain(r['n'], np.int64))
lc = 'case ' + ' '.join(f"when language='{l}' then {j}" for j, l in enumerate(LANGS[:-2])) + f' when language is null then {len(LANGS)-1} else {len(LANGS)-2} end'
cc = 'case ' + ' '.join(f"when cn='{l}' then {j}" for j, l in enumerate(CTRY[:-2])) + f' when cn is null then {len(CTRY)-1} else {len(CTRY)-2} end'
tc = 'case ' + ' '.join(f"when ty='{l}' then {j}" for j, l in enumerate(TYPE_LIST)) + ' end'
for q, u in enumerate(fs):
    retry(lambda: (c.execute('drop table if exists w'), c.execute(f"""create table w as select cast(substr(p.id,23) as ubigint) wid, publication_year y, type ty, t.k k, coalesce(cited_by_count,0) c, title, src, coalesce(is_xpac,false) x, language, na, cn, fu, doi, coalesce(cr,false)::int cr, coalesce(co,false)::int co
        from (select id, doi, publication_year, type, primary_topic.id tid, cited_by_count, title, is_xpac, language, authors_count na, primary_location.source.display_name src, institutions[1].country_code cn, coalesce(len(funders),0) fu, list_contains(indexed_in,'crossref') cr, primary_location.source.is_core co from read_parquet('{u}')) p left join t on p.tid=t.id""")))
    r = run(c, 'select wid, k, least(greatest(y-1800,0),255) y from w where k is not null and y is not null')
    index.append((plain(r['wid'], np.uint64) << np.uint64(21)) | (plain(r['k'], np.uint64) << np.uint64(8)) | plain(r['y'], np.uint64))
    c.execute(f'create or replace table s as select w.*, nt.g from w join nt on w.k=nt.k where not x and y between {Y0} and {Y1} and ty in {TYPES} and {counted(year="y")}')
    Y = f'y-{Y0} y'
    add(vol, f'select k, {Y}, count(*) n from s group by all', 'k', 'y')
    add(volx, f'select k, {Y}, count(*) n from s where cr=1 group by all', 'k', 'y')
    add(volc, f'select k, {Y}, count(*) n from s where co=1 group by all', 'k', 'y')
    add(lang, f'select cr, g, {Y}, {lc} j, count(*) n from s group by all', 'cr', 'g', 'y', 'j')
    add(typ, f'select cr, g, {Y}, {tc} j, count(*) n from s group by all', 'cr', 'g', 'y', 'j')
    add(aut, f'select cr, g, {Y}, case when na is null or na=0 then 0 when na<=3 then na when na<=5 then 4 when na<=10 then 5 when na<=50 then 6 else 7 end j, count(*) n from s group by all', 'cr', 'g', 'y', 'j')
    add(cty, f'select cr, g, {Y}, {cc} j, count(*) n from s group by all', 'cr', 'g', 'y', 'j')
    add(fund, f'select cr, g, {Y}, count(*) n from s where fu>0 group by all', 'cr', 'g', 'y')
    if wk:
        c.execute(f'create or replace table m as select w.wid, w.k, w.y, w.c, w.title, wd.n, wd.lang from w join wd on lower(w.doi)=wd.doi where w.k is not null and w.y between {Y0} and {Y1}')
        for j, l in enumerate(WL):
            r = run(c, f"select k, {Y}, count(*) a, sum(n)::bigint b from m where lang='{l}' group by all"); a, b = plain(r['k'], int), plain(r['y'], int)
            np.add.at(wiki[j, :, :, 0], (a, b), plain(r['a'], np.int64)); np.add.at(wiki[j, :, :, 1], (a, b), plain(r['b'], np.int64))
        wtop += c.execute("select lang, wid, k, y, n, left(title,200) from m qualify row_number() over (partition by lang, k order by n desc)<=2").fetchall()
    hs = ','.join(str(x) for x in np.where(HSS)[0])
    titles += c.execute(f'select wid, w.k, y, c, left(title,220), ty from w join nt on w.k=nt.k where c>=400 or (c>=120 and g in ({hs}))').fetchall()
    if q % 10 == 0 or limit: print(q + 1, len(fs), int(vol.sum()), int(wiki.sum()), len(titles), f'{time.time()-t0:.0f}s', flush=True)
np.savez_compressed(O / f'l1_{i}.npz', vol=vol, volx=volx, volc=volc, lang=lang, typ=typ, aut=aut, cty=cty, fund=fund, wiki=wiki)
ix = np.concatenate(index); ix.sort(); np.save(O / f'ix_{i}.npy', ix)
json.dump({'titles': titles, 'wtop': wtop, 'wl': WL}, open(O / f'ti_{i}.json', 'w'), ensure_ascii=False); print('完成', len(ix), f'{time.time()-t0:.0f}s')

"""零散来源，一次取回：QLever/Wikidata 的人物、UNESCO 的毕业生、美国学位、统计年鉴、古代书目原文。写进 out/misc/。"""
from common import *
import io, zipfile, gzip, traceback
O = Path('out/misc'); O.mkdir(parents=True, exist_ok=True)
def job(f):
    try: f(); print('好', f.__name__, flush=True)
    except Exception: print('没成', f.__name__, traceback.format_exc()[-900:], flush=True)
def sparql(q):
    for ep in ('https://qlever.dev/api/wikidata', 'https://qlever.cs.uni-freiburg.de/api/wikidata'):
        try:
            return get(ep + '?' + urllib.parse.urlencode({'query': q}), tries=3, timeout=600, head={'Accept': 'text/tab-separated-values'}).decode()
        except Exception as e: print(ep, str(e)[:200])
    raise RuntimeError('sparql')
PFX = 'PREFIX wd: <http://www.wikidata.org/entity/> PREFIX wdt: <http://www.wikidata.org/prop/direct/> PREFIX wikibase: <http://wikiba.se/ontology#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> '
def people():
    # 每个有生年的人 × 职业；按语言版本数分两档。职业 × 25 年 × 人数
    for s in (1, 5, 15, 40):
        q = PFX + f'''SELECT ?occ ?bin (COUNT(DISTINCT ?p) AS ?n) WHERE {{ ?p wdt:P31 wd:Q5 . ?p wdt:P106 ?occ . ?p wdt:P569 ?b . ?p wikibase:sitelinks ?s . FILTER(?s >= {s}) BIND(FLOOR(YEAR(?b)/10) AS ?bin) }} GROUP BY ?occ ?bin'''
        (O / f'people_{s}.tsv').write_text(sparql(q))
    q = PFX + '''SELECT ?occ ?en ?zh ?n WHERE { { SELECT ?occ (COUNT(DISTINCT ?p) AS ?n) WHERE { ?p wdt:P31 wd:Q5 . ?p wdt:P106 ?occ . ?p wikibase:sitelinks ?s . FILTER(?s >= 5) } GROUP BY ?occ HAVING(?n >= 30) } OPTIONAL { ?occ rdfs:label ?en . FILTER(LANG(?en)="en") } OPTIONAL { ?occ rdfs:label ?zh . FILTER(LANG(?zh)="zh") } } ORDER BY DESC(?n)'''
    (O / 'occ.tsv').write_text(sparql(q))
def people_top():
    # 语言版本最多的人：生年、职业
    q = PFX + '''SELECT ?p ?en ?zh ?s (MIN(YEAR(?b)) AS ?y) (GROUP_CONCAT(DISTINCT ?o; separator=" ") AS ?occ) WHERE { ?p wdt:P31 wd:Q5 . ?p wikibase:sitelinks ?s . FILTER(?s >= 60) ?p wdt:P569 ?b . ?p wdt:P106 ?o . OPTIONAL { ?p rdfs:label ?en . FILTER(LANG(?en)="en") } OPTIONAL { ?p rdfs:label ?zh . FILTER(LANG(?zh)="zh") } } GROUP BY ?p ?en ?zh ?s'''
    (O / 'people_top.tsv').write_text(sparql(q))
def uis():
    for n in ('OPRI', 'SDG'):
        z = zipfile.ZipFile(io.BytesIO(get(f'https://download.uis.unesco.org/bdds/202611/{n}.zip')))
        print(z.namelist())
        lab = next(x for x in z.namelist() if 'LABEL' in x.upper()); L = z.read(lab).decode('utf8', 'replace'); (O / f'uis_{n}_label.csv').write_text(L)
        keep = {r['INDICATOR_ID'] for r in csv.DictReader(io.StringIO(L)) if re.search(r'graduat|enrol', (r.get('INDICATOR_LABEL_EN') or '').lower()) and re.search(r'programmes|field', (r.get('INDICATOR_LABEL_EN') or '').lower())}
        for lv in ('NATIONAL', 'REGIONAL', 'COUNTRY'):
            for x in z.namelist():
                if lv in x.upper() and x.endswith('.csv') and 'METADATA' not in x.upper():
                    rd = csv.reader(io.TextIOWrapper(z.open(x), 'utf8')); h = next(rd); i = h.index('INDICATOR_ID') if 'INDICATOR_ID' in h else 0
                    with gzip.open(O / f'uis_{n}_{lv}.csv.gz', 'wt', encoding='utf8', newline='') as g:
                        w = csv.writer(g); w.writerow(h); w.writerows(r for r in rd if r[i] in keep or lv == 'COUNTRY')
def nces():
    for y in (24, 23):
        for t in ('322.10', '325.10', '325.20', '325.25', '325.30', '325.45', '325.47', '325.50', '325.53', '325.55', '325.60', '325.65', '325.70', '325.80', '325.90', '325.92', '325.95'):
            try: (O / f'nces_d{y}_{t}.html').write_bytes(get(f'https://nces.ed.gov/programs/digest/d{y}/tables/dt{y}_{t}.asp', tries=2))
            except Exception as e: print('nces', y, t, str(e)[:100])
def wikisource():
    P = {'漢書': [30], '隋書': [32, 33, 34, 35], '舊唐書': [46, 47], '新唐書': [57, 58, 59, 60], '宋史': range(202, 210), '明史': range(96, 100), '清史稿': range(145, 149)}
    for b, js in P.items():
        for j in js:
            for t in (f'{b}/卷{j:03d}', f'{b}/卷{j}'):
                try:
                    x = json.loads(get('https://zh.wikisource.org/w/api.php?' + urllib.parse.urlencode({'action': 'parse', 'page': t, 'prop': 'wikitext', 'redirects': 1, 'format': 'json', 'formatversion': 2}), tries=2))
                    if 'parse' in x: (O / f'ws_{b}_{j}.txt').write_text(x['parse']['wikitext']); break
                except Exception as e: print(t, str(e)[:100])
                time.sleep(1)
    for j in range(1, 201):
        try:
            for t in (f'四庫全書總目提要/卷{j:03d}', f'四庫全書總目提要/卷{j}'):
                x = json.loads(get('https://zh.wikisource.org/w/api.php?' + urllib.parse.urlencode({'action': 'parse', 'page': t, 'prop': 'wikitext', 'redirects': 1, 'format': 'json', 'formatversion': 2}), tries=2))
                if 'parse' in x: (O / f'ws_四库总目_{j:03d}.txt').write_text(x['parse']['wikitext']); break
        except Exception as e: print(j, str(e)[:100])
        time.sleep(.6)
def ngram():
    W = {'zh': (['哲学', '历史', '文学', '科学', '技术', '经济', '法律', '政治', '艺术', '宗教', '道德', '工程', '数学', '物理', '化学', '生物', '医学', '心理', '社会学', '数据', '计算', '人文', '智能', '算法', '诗', '儒'], ('zh', 'zh-2019', 'chi_sim_2019')),
         'en': (['theology', 'philosophy', 'history', 'literature', 'poetry', 'rhetoric', 'law', 'economics', 'psychology', 'sociology', 'science', 'physics', 'chemistry', 'biology', 'medicine', 'engineering', 'technology', 'mathematics', 'humanities', 'data', 'algorithm', 'wisdom', 'truth', 'virtue', 'evidence', 'model'], ('en', 'en-2019'))}
    r = {}
    for l, (ws, cs) in W.items():
        for c in cs:
            try:
                x = json.loads(get('https://books.google.com/ngrams/json?' + urllib.parse.urlencode({'content': ','.join(ws[:13]), 'year_start': 1700, 'year_end': 2022, 'corpus': c, 'smoothing': 0}), tries=2)) + json.loads(get('https://books.google.com/ngrams/json?' + urllib.parse.urlencode({'content': ','.join(ws[13:]), 'year_start': 1700, 'year_end': 2022, 'corpus': c, 'smoothing': 0}), tries=2))
                if x: r[l] = {'corpus': c, 'data': {d['ngram']: d['timeseries'] for d in x}}; print(l, c, len(x)); break
            except Exception as e: print(l, c, str(e)[:100])
    json.dump(r, open(O / 'ngram.json', 'w'), ensure_ascii=False)
def yearbook():
    # 中国统计年鉴“普通本、专科分学科学生数”“图书出版”等表：先把每年的目录页存下
    import concurrent.futures as cf
    def one(a):
        y, u = a
        try: b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read(); (O / f'nj_{y}_{u.rsplit("/", 1)[1]}').write_bytes(b); print(y, u, len(b), flush=True)
        except Exception as e: print(y, u, str(e)[:60], flush=True)
    L = [(y, u) for y in range(1999, 2027) for u in (f'https://www.stats.gov.cn/sj/ndsj/{y}/left.htm', f'https://www.stats.gov.cn/sj/ndsj/{y}/indexch.htm', f'https://www.stats.gov.cn/yearbook{y}_c/indexC.htm', f'https://www.stats.gov.cn/yearbook/{y}/indexC.htm')]
    with cf.ThreadPoolExecutor(6) as ex: list(ex.map(one, L))
if __name__ == '__main__':
    J = {f.__name__: f for f in (people, people_top, uis, nces, wikisource, ngram, yearbook)}
    for n in (sys.argv[1:] or J): job(J[n])

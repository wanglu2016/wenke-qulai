"""取数的公用部分。论文一侧读 OpenAlex 全库快照（公开、免登录、CC0），国与省的划法沿用《人类知识疆域图》。"""
import csv, json, os, re, sys, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
Y0, Y1 = 1800, 2026
NY = Y1 - Y0 + 1
TYPE_LIST = ['article', 'review', 'conference-paper', 'preprint', 'book', 'book-chapter']
TYPES = '(' + ','.join(f"'{t}'" for t in TYPE_LIST) + ')'
ROWS = list(csv.DictReader(open(ROOT / 'data' / 'topics.csv', encoding='utf8')))
TOPICS = [r['id'] for r in ROWS]; NT = len(TOPICS)
sys.path.insert(0, str(ROOT / 'tools'))
from nations import NATIONS  # noqa: E402
NAT = [n[0] for n in NATIONS]; NN = len(NAT)
NAT_OF = np.array([NAT.index(r['nation']) for r in ROWS] + [NN])
HSS = np.array([n[2] == 'hum' for n in NATIONS] + [False])          # 文科十国
PROV = sorted({(r['nation'], r['province']) for r in ROWS}); NP = len(PROV)
PROV_OF = np.array([PROV.index((r['nation'], r['province'])) for r in ROWS])
LANGS = ['en', 'zh', 'es', 'fr', 'de', 'pt', 'ru', 'ja', 'ko', 'id', 'it', 'ar', 'tr', 'pl', 'uk', 'nl', 'other', 'null']
CTRY = ['US', 'CN', 'GB', 'DE', 'FR', 'JP', 'IN', 'BR', 'RU', 'ID', 'ES', 'IT', 'CA', 'AU', 'KR', 'other', 'null']

BLOCK = [('Zenodo%', None), ('Time to knit', None), ('OLAC - Open Language%', None), ('Atlas of Living Australia', None), ('BioAtlas', None),
         ('Editionsprogramm Fraktionsprotokolle', None), ('Institutional Digital Library (Federal Senate)', None), ('Digital Collections at %', None),
         ('Numerical data and functional relationships%', None), ('HU Berlin - Felix Mendelssohn%', None), ('Natual Products Magnetic Resonance Database', None),
         ('Small Bodies Node%', None), ('Hispana', None), ('ESCRS Abstracts', None), ('Columbia Academic Commons%', 2026), ('University of Warwick', 2026),
         ('Universitätsbibliothek Tübingen%', 2025)]


def counted(src='src', title='title', year='y'):
    c = [f"{src} ilike '{n}'" + (f' and {year}={y}' if y else '') for n, y in BLOCK] + [f"{title} ilike 'Materials Data on %'"]
    return 'not coalesce(' + ' or '.join(f'({x})' for x in c) + ',false)'


def files():
    out, token = [], ''
    while True:
        q = {'list-type': '2', 'prefix': 'data/parquet/works/', 'max-keys': '1000'}
        if token: q['continuation-token'] = token
        x = urllib.request.urlopen('https://openalex.s3.amazonaws.com/?' + urllib.parse.urlencode(q), timeout=60).read().decode()
        out += [(int(n), k) for k, n in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>', x, re.S) if k.endswith('.parquet')]
        m = re.search(r'<NextContinuationToken>([^<]+)<', x)
        if not m: break
        token = m[1]
    return [f's3://openalex/{k}' for _, k in sorted(out, reverse=True)]


def shard(i, n, limit=0):
    f = files()[i::n]
    return f[len(f) // 2:len(f) // 2 + limit] if limit else f


def connect(mem='7GB'):
    import duckdb
    c = duckdb.connect()
    c.execute(f"install httpfs; load httpfs; set s3_region='us-east-1'; set threads=6; set memory_limit='{mem}'; set preserve_insertion_order=false; set http_retries=8; set enable_progress_bar=false")
    c.execute('create table t(id varchar, k usmallint)')
    c.executemany('insert into t values (?,?)', [(f'https://openalex.org/{t}', i) for i, t in enumerate(TOPICS)])
    return c


def retry(f, tries=6):
    for k in range(tries):
        try: return f()
        except Exception as e:
            print('重试', k, str(e)[:300], flush=True); time.sleep(5 + 12 * k)
    raise RuntimeError('读取失败')


def run(c, sql): return retry(lambda: c.execute(sql).fetchnumpy())


def plain(a, dtype):
    if np.ma.isMaskedArray(a): a = a.filled(0)
    return np.asarray(a).astype(dtype)


def get(url, tries=5, timeout=300, head=None):
    def f(): return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'wenke-qulai/1.0 (https://github.com/wanglu2016/wenke-qulai)', **(head or {})}), timeout=timeout).read()
    return retry(f, tries)

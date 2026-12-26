"""维基百科各语言版的条目正文引用了哪些论文：从官方转储的外链表里取 doi.org 链接，只留条目（名字空间 0）。"""
from common import *
import subprocess, urllib.parse as U
from collections import Counter
L = sys.argv[1]; O = Path('out'); O.mkdir(exist_ok=True); t0 = time.time()
base = f'https://dumps.wikimedia.org/{L}wiki/latest/{L}wiki-latest-'
def stream(name):
    for k in range(6):
        if os.system(f'curl -sSfL --retry 5 -C - -A "wenke-qulai (github.com/wanglu2016)" -o {name}.gz {base}{name}.sql.gz') == 0: break
        time.sleep(30)
    print(name, os.path.getsize(f'{name}.gz') // 1048576, 'MB', f'{time.time()-t0:.0f}s', flush=True)
    return name + '.gz'
f = stream('page'); ns0 = set()
p = subprocess.Popen(f"zcat {f} | LC_ALL=C grep -oaP '\\(\\d+,\\d+,\\x27' ", shell=True, stdout=subprocess.PIPE)
for l in p.stdout:
    a, b, _ = l[1:].split(b',', 2)
    if b == b'0': ns0.add(int(a))
os.remove(f); print('条目', len(ns0), f'{time.time()-t0:.0f}s', flush=True)
f = stream('externallinks'); C = Counter(); pages = set(); raw = 0; seen = set()
p = subprocess.Popen(f"zcat {f} | LC_ALL=C grep -oaP '\\(\\d+,\\d+,\\x27https?://org\\.doi\\.(dx\\.)?\\x27,\\x27/10\\.(?:[^\\x27\\\\]|\\\\.)*\\x27'", shell=True, stdout=subprocess.PIPE)
for l in p.stdout:
    raw += 1; s = l.decode('utf8', 'replace').rstrip('\n'); m = re.match(r"\((\d+),(\d+),'[^']*','/(10\..*)'$", s)
    if not m: continue
    pg = int(m[2])
    if pg not in ns0: continue
    d = U.unquote(m[3].replace("\\'", "'").replace('\\"', '"').replace('\\\\', '\\')).strip().lower().rstrip('.,;)')if '(' not in m[3] else U.unquote(m[3].replace("\\'", "'")).strip().lower().rstrip('.,;')
    d = d.split('#')[0].split('?')[0]
    if (pg, d) in seen: continue
    seen.add((pg, d)); C[d] += 1; pages.add(pg)
os.remove(f)
json.dump({'lang': L, 'raw': raw, 'pages0': len(ns0), 'citing': len(pages), 'doi': len(C), 'links': sum(C.values())}, open(O / f'wiki_{L}.json', 'w'))
import duckdb, pandas as pd
pd.DataFrame({'doi': list(C.keys()), 'n': np.array(list(C.values()), np.int32), 'lang': L}).to_parquet(O / f'wiki_{L}.parquet')
print(open(O / f'wiki_{L}.json').read(), f'{time.time()-t0:.0f}s')

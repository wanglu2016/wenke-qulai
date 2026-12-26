"""美国国会图书馆编目数据（MDSConnect 2016，图书全部）：每条记录取出版年、语言、出版地、国会图书馆分类号的字母，计数。"""
from common import *
import gzip
from collections import Counter
i, n = int(sys.argv[1]), int(sys.argv[2]); O = Path('out'); O.mkdir(exist_ok=True)
C, D = Counter(), Counter(); t0 = time.time(); tot = 0; nocls = 0
def recs(f):
    buf = b''
    while True:
        b = f.read(1 << 22)
        if not b: break
        buf += b; ps = buf.split(b'\x1d'); buf = ps.pop()
        yield from ps
for p in range(1, 44):
    if (p - 1) % n != i: continue
    u = f'https://www.loc.gov/cds/downloads/MDSConnect/BooksAll.2016.part{p:02d}.utf8.gz'
    fn = Path(f'p{p}.gz')
    for k in range(6):
        if os.system(f'curl -sSfL --retry 5 -A "Mozilla/5.0 wenke-qulai" -o {fn} {u}') == 0: break
        time.sleep(20)
    for r in recs(gzip.open(fn)):
        try:
            base = int(r[12:17]); dr = r[24:base - 1]; f8 = b''; cl = b''
            for q in range(0, len(dr), 12):
                tag = dr[q:q + 3]
                if tag in (b'008', b'050', b'090', b'055') and not (tag == b'008' and f8) and not (tag != b'008' and cl):
                    ln, st = int(dr[q + 3:q + 7]), int(dr[q + 7:q + 12]); v = r[base + st:base + st + ln]
                    if tag == b'008': f8 = v
                    else:
                        m = re.search(rb'\x1fa\s*([A-Z]{1,3})\s*\d', v); cl = m[1] if m else cl
            y = f8[7:11].decode('latin1'); y = int(y) if y.isdigit() else 0
            tot += 1
            if not cl: nocls += 1
            g = cl.decode() if cl else '-'
            C[(y if 1400 < y < 2017 else 0, g)] += 1; D[(y // 10 * 10 if 1400 < y < 2017 else 0, g[:1], f8[35:38].decode('latin1'))] += 1
        except Exception: C[(-1, '?')] += 1
    fn.unlink(); print(p, tot, nocls, f'{time.time()-t0:.0f}s', flush=True)
json.dump({'n': tot, 'nocls': nocls, 'c': [[*k, v] for k, v in C.items()], 'd': [[*k, v] for k, v in D.items()]}, open(O / f'loc_{i}.json', 'w'))

"""中国统计年鉴：从每年的目录里找出“分学科学生”“图书出版”两类表，连同原件存下。"""
from common import *
O = Path('out/misc'); O.mkdir(parents=True, exist_ok=True); log = []
def g(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=':/?=&%'), headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read()
        except Exception as e:
            if '404' in str(e): return None
            time.sleep(3)
def dec(b):
    for c in ('utf8', 'gb18030'):
        try: return b.decode(c)
        except UnicodeDecodeError: pass
    return b.decode('gb18030', 'replace')
S = [(y, f'https://www.stats.gov.cn/sj/ndsj/{y}/left.htm') for y in range(2005, 2027)] + [(y, f'https://www.stats.gov.cn/yearbook/{y}/{f}') for y in range(1996, 2005) for f in ('indexC.htm', 'indexc.htm', 'index.htm', 'mulu.htm', 'content.htm', 't09c.htm')] + [(2001, 'https://www.stats.gov.cn/tjsj/ndsj/2001c/mulu.htm'), (2002, 'https://www.stats.gov.cn/yearbook2001/indexC.htm'), (2003, 'https://www.stats.gov.cn/tjsj/ndsj/yearbook2003_c.pdf')]
for y, u in S:
    b = g(u)
    if not b: continue
    t = dec(b); log.append([y, u, len(b)]); (O / f'nj_{y}_{u.rsplit("/", 1)[1]}').write_bytes(b)
    for h, a in re.findall(r'<a[^>]*href\s*=\s*["\']?([^"\'\s>]+)["\']?[^>]*>(.*?)</a>', t, re.S | re.I):
        a = re.sub(r'<[^>]+>|\s+|&nbsp;', '', a)
        if re.search(r'分学科|分科学|分类型.*图书|图书.*(分类|出版)|各类图书|分类图书|研究生数', a):
            v = urllib.parse.urljoin(u, h.replace('\\', '/')); c = [v]
            if re.search(r'\.jpe?g$', v, re.I): c += [re.sub(r'\.jpe?g$', x, v, flags=re.I) for x in ('.xls', '.xlsx', '.htm')]
            for w in c:
                x = g(w)
                if x: n = f'njb_{y}_{re.sub(r"[^0-9A-Za-z一-鿿]", "", a)[:30]}_{w.rsplit("/", 1)[1]}'; (O / n).write_bytes(x); log.append([y, a, w, len(x)]); print(y, a, w, len(x), flush=True)
json.dump(log, open(O / 'nj_log.json', 'w'), ensure_ascii=False)

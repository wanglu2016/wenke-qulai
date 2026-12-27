"""历代书目这把尺。从维基文库的原文里抄出每一类末尾自报的部数（“右某类若干部”），分成三堆：
文（经史子集）、技（兵、农、天文历算、医）、术（五行、卜筮、堪舆、命相）。写出 data/shumu.csv 与 build/shumu.json。
《汉书》按“家”计。《隋志》取“见存”。《明志》只收明人著作，医书附在艺术类末尾，按条数单独数出。《四库》著录与存目合计。"""
import csv, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; RAW = Path(sys.argv[1]) / 'shi/misc-wikisource'
D = {c: i for i, c in enumerate('零一二三四五六七八九')}; D['〇'] = 0; D['兩'] = 2
def num(s):
    n = u = 0
    for c in s:
        if c in D: u = D[c]
        elif c in '十百千': n += (u or 1) * {'十': 10, '百': 100, '千': 1000}[c]; u = 0
        elif c == '萬': n = (n + u) * 10000; u = 0
    return n + u
N = '[一二三四五六七八九十百千萬零〇兩]+'
def text(f):
    t = (RAW / f'ws_{f}.txt').read_text('utf8'); t = re.sub(r'<ref[^>]*>.*?</ref>|<!--.*?-->|<[^>]+>', '', t, flags=re.S)
    t = re.sub(r'\{\{校\|([^|}]*)\|[^}]*\}\}', r'\1', t); t = re.sub(r"\{\{\*?\|?([^{}]*)\}\}", r'\1', t); return re.sub(r"'''?|\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r'\1', t)
rows = []
def put(book, bu, lei, n, g): rows.append([book, bu, lei, n, g])
TECH = {'農': '农', '兵': '兵', '天文': '天算', '曆': '天算', '歷': '天算', '醫': '医', '明堂': '医'}; SHU = ('五行', '蓍龜', '術數')
def grp(l):
    if any(l.startswith(k) for k in SHU): return '术'
    return next((f'技·{v}' for k, v in TECH.items() if l.startswith(k)), '文')
# 汉书
t = text('漢書_30'); H = lambda p: num(re.search(p, t)[1])
put('汉书·艺文志', '六艺', '六艺', H(rf'凡六藝({N})家'), '文'); nong = H(rf'右農({N})家'); put('汉书·艺文志', '诸子', '诸子（除农家）', H(rf'凡諸子({N})家') - nong, '文'); put('汉书·艺文志', '诸子', '农家', nong, '技·农')
put('汉书·艺文志', '诗赋', '诗赋', H(rf'凡詩賦({N})家'), '文'); put('汉书·艺文志', '兵书', '兵书', H(rf'凡兵書({N})家'), '技·兵')
for l, g in (('天文', '技·天算'), ('曆譜', '技·天算'), ('五行', '术'), ('蓍龜', '术'), ('雜占', '术'), ('形法', '术')): put('汉书·艺文志', '数术', l, H(rf'右{l}({N})家'), g)
put('汉书·艺文志', '方技', '方技', H(rf'凡方技({N})家'), '技·医')
# 隋书：类名在各段小序里，依次列出
SUI = {32: ('经', ['易', '書', '詩', '禮', '樂', '春秋', '孝經', '論語', '讖緯', '小學']), 33: ('史', ['正史', '古史', '雜史', '霸史', '起居注', '舊事', '職官', '儀注', '刑法', '雜傳', '地理', '譜系', '簿錄']), 34: ('子', ['儒', '道', '法', '名', '墨', '縱橫', '雜', '農', '小說', '兵', '天文', '曆數', '五行', '醫方']), 35: ('集', ['楚辭', '別集', '總集'])}
for j, (bu, L) in SUI.items():
    v = [num(x) for x in re.findall(rf'右({N})部', text(f'隋書_{j}'))][:len(L)]; assert len(v) == len(L), (j, v)
    for l, n in zip(L, v): put('隋书·经籍志', bu, l, n, grp(l))
# 旧唐书
a, b = text('舊唐書_46'), text('舊唐書_47')
for bu, t, p in (('经', a, r'甲部經錄'), ('史', a, r'乙部史錄')): put('旧唐书·经籍志', bu, bu + '部', num(re.search(p + rf'，{N}家，({N})部', t)[1]), '文')
for m in re.finditer(rf'右(儒家|道家|法家|名家|墨家|縱橫家|雜家|農家|小說家|曆算|兵書|五行|雜藝術|類事)({N})部', b): put('旧唐书·经籍志', '子', m[1], num(m[2]), grp(m[1]))
put('旧唐书·经籍志', '子', '天文', num(re.search(rf'右天文({N})家', b)[1]), '技·天算'); put('旧唐书·经籍志', '子', '明堂經脈', num(re.search(rf'右明堂經脈({N})家', b)[1]), '技·医'); put('旧唐书·经籍志', '子', '醫術', num(re.search(rf'共({N})家，凡三千', b)[1]), '技·医')
put('旧唐书·经籍志', '集', '集部', num(re.search(rf'凡({N})部，一萬二千二十八卷', b)[1]), '文')
# 新唐书
for j, bu in ((57, '经'), (58, '史'), (59, '子'), (60, '集')):
    for m in re.finditer(rf'右([^\n，。]{{1,8}}?)類{N}家，({N})部', text(f'新唐書_{j}')): put('新唐书·艺文志', bu, m[1], num(m[2]), grp(m[1]))
# 宋史
S = {}
for j in range(202, 210):
    bu = '经' if j == 202 else '史' if j < 205 else '子' if j < 208 else '集'
    for m in re.finditer(rf'右《?([^\n，。》]{{1,8}}?)》?類?({N})部', text(f'宋史_{j}')):
        l = m[1].rstrip('類')
        if '附' in l or l in S: continue
        S[l] = 1; put('宋史·艺文志', bu, l, num(m[2]), grp(l))
# 明史
for j, bu in ((96, '经'), (97, '史'), (98, '子'), (99, '集')):
    t = text(f'明史_{j}')
    for m in re.finditer(rf'右《?([^\n，。》]{{1,8}}?)》?\s*類，?\s*({N})部', t):
        l, n = m[1], num(m[2])
        if l == '藝術':
            k = t.rfind('已上雜藝'); y = len(re.findall('《', re.sub(r'《證治準繩全書》|《王樵傳》|《方伎傳》|《素問》|《本草綱目》', '', t[k:t.find('以上醫術')]))); put('明史·艺文志', bu, '藝術（除医）', n - y, '文'); put('明史·艺文志', bu, '醫術（附藝術）', y, '技·医')
        else: put('明史·艺文志', bu, l, n, grp(l))
# 四库
for j in range(1, 201):
    for m in re.finditer(rf'右[“「『《]?([^\n”」』》]{{1,8}}?)類[”」』》]?《?([^\n，、部]{{0,10}}?)[，、]?\s*({N})部', text(f'四库总目_{j:03d}')):
        bu = '经' if j < 45 else '史' if j < 91 else '子' if j < 148 else '集'; l = m[1]; put('四库全书总目', bu, l + ('·' + re.sub('之屬|》|，', '', m[2]) if m[2] else ''), num(m[3]), grp(l))
Y = {'汉书·艺文志': -6, '隋书·经籍志': 656, '旧唐书·经籍志': 721, '新唐书·艺文志': 1060, '宋史·艺文志': 1300, '明史·艺文志': 1644, '四库全书总目': 1782}
with open(ROOT / 'data/shumu.csv', 'w', encoding='utf8', newline='') as f: w = csv.writer(f); w.writerow(['书目', '部', '类（原文）', '部数', '归入']); w.writerows(rows)
out = []
for b, y in Y.items():
    r = [x for x in rows if x[0] == b]; s = lambda p: sum(x[3] for x in r if x[4].startswith(p)); tot = sum(x[3] for x in r)
    out.append(dict(book=b, y=y, n=tot, wen=s('文'), ji=s('技'), shu=s('术'), d={k: s('技·' + k) for k in ('兵', '农', '天算', '医')}, bu={k: sum(x[3] for x in r if x[1] == k and x[4] == '文') for k in ('经', '史', '子', '集')}))
    print(b, tot, '文 %.1f 技 %.1f 术 %.1f' % tuple(100 * s(p) / tot for p in ('文', '技', '术')), out[-1]['d'], out[-1]['bu'])
json.dump(out, open(ROOT / 'build/shumu.json', 'w'), ensure_ascii=False)

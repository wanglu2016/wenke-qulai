"""文理两边往来最多的著作。从 raw-lun 的 jinchukou.json 里按题名挑出、合并版本，写成 data/huo.csv。
用法：python3 tools/suan/huo.py <raw目录>"""
import csv, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
J = json.load(open(Path(sys.argv[1]) / 'lun/jinchukou.json'))
D = json.loads(re.search(r'\{.*\}', (ROOT / 'assets/data.js').read_text('utf8'), re.S)[0]); g = D['grp']
# 去向, 题名特征, 年份范围, 中文名, 作者, 类别, 说明
W = [
 ('ex', r'using thematic analysis in psychology', (2006, 2006), '在心理学里使用主题分析', '布劳恩、克拉克', '方法', '教人怎样把访谈稿理出头绪'),
 ('ex', r'hospital anxiety and depression scale', (1983, 1983), '医院焦虑抑郁量表', '齐格蒙德、斯奈思', '量表', '十四道题'),
 ('ex', r'consolidated criteria for reporting qualitative', (2007, 2007), '质性研究报告规范', '童等', '方法', '写访谈研究的三十二条清单'),
 ('ex', r'^the theory of planned behavior', (1991, 1991), '计划行为理论', '阿耶兹', '理论', '人为什么说了不做'),
 ('ex', r'phq-9', (2001, 2001), '患者健康问卷九题', '克伦克等', '量表', '九道题，社区体检常见'),
 ('ex', r'rating scale for depression', (1960, 1960), '汉密尔顿抑郁量表', '汉密尔顿', '量表', '由医生打分'),
 ('ex', r'cutoff criteria for fit indexes', (1999, 1999), '拟合指数的分界标准', '胡、本特勒', '统计', '问卷结构合不合用'),
 ('ex', r'inventory for measuring depression', (1961, 1961), '贝克抑郁量表', '贝克等', '量表', ''),
 ('ex', r'^the ces-d scale', (1977, 1977), '流调中心抑郁量表', '拉德洛夫', '量表', '二十道题'),
 ('ex', r'pittsburgh sleep quality', (1989, 1989), '匹兹堡睡眠质量指数', '拜斯等', '量表', ''),
 ('ex', r'global measure of perceived stress', (1983, 1983), '压力知觉量表', '科恩等', '量表', ''),
 ('ex', r'perceived usefulness, perceived ease of use', (1989, 1989), '技术接受模型', '戴维斯', '理论', '新软件有没有人肯用'),
 ('ex', r'coefficient alpha and the internal structure', (1951, 1951), '克隆巴赫 α 系数', '克隆巴赫', '统计', '一套题是不是在问同一件事'),
 ('ex', r'^self-efficacy: toward a unifying', (1977, 1977), '自我效能', '班杜拉', '理论', '相信自己做得到'),
 ('ex', r'structure of scientific revolutions', (1960, 2015), '科学革命的结构', '库恩', '文史哲', '“范式”一词从这里传开'),
 ('ex', r'computing machinery and intelligence', (1950, 1950), '计算机器与智能', '图灵', '文史哲', '登在哲学杂志《心灵》上'),
 ('ex', r'metaphors we live by', (1980, 2010), '我们赖以生存的隐喻', '莱考夫、约翰逊', '文史哲', ''),
 ('im', r'moderator.mediator variable distinction', (1986, 1986), '调节变量与中介变量', '巴伦、肯尼', '统计', ''),
 ('im', r'statistical power analysis for the behavioral sciences', (1960, 2015), '行为科学的统计功效分析', '科恩', '统计', '样本要多大才算数'),
 ('im', r'r: a language and environment|r: a language for data analysis', (1990, 2020), 'R 语言', '伊哈卡、金特尔曼等', '工具', ''),
 ('im', r'mathematical theory of communication', (1948, 1970), '通信的数学理论', '香农', '理论', ''),
 ('im', r'latent dirichlet allocation', (2002, 2003), '隐含狄利克雷分配', '布莱等', '工具', '让机器给文章归类'),
 ('im', r'^using multivariate statistics', (1983, 2020), '用多变量统计', '塔巴赫尼克、菲德尔', '统计', '教科书，出到第七版'),
 ('im', r'introduction to mediation, moderation', (2013, 2022), '中介、调节与条件过程分析', '海斯', '统计', ''),
 ('im', r'g\*power 3: a flexible', (2007, 2007), 'G*Power 3', '福尔等', '工具', '算样本量的免费软件'),
 ('im', r'measurement of observer agreement', (1977, 1977), '观察者一致性', '兰迪斯、科克', '统计', '两个人打的分对不对得上'),
 ('im', r'central role of the propensity score', (1983, 1983), '倾向得分', '罗森鲍姆、鲁宾', '统计', '没法做实验时怎样比'),
 ('im', r'^the tragedy of the commons', (1968, 1968), '公地的悲剧', '哈丁', '理论', '作者是生物学家'),
 ('im', r'^bert: pre-training', (2018, 2020), 'BERT 语言模型', '德夫林等', '工具', ''),
]
Y1 = {'科学革命的结构': 1962, '我们赖以生存的隐喻': 1980, '行为科学的统计功效分析': 1969, '隐含狄利克雷分配': 2003, '用多变量统计': 1983}   # 库里登的是重印年份，改回初版
O = []
for side, pat, (a, b), zh, who, kind, note in W:
    seen = {}
    for r in J[side]:
        if re.search(pat, r[4], re.I) and a <= r[2] <= b: seen.setdefault((r[0]), r)
    n = sum(sum(v for v, k in zip(r[7], g) if (k == 2) == (side == 'ex')) for r in seen.values()); O.append((side, zh, who, Y1.get(zh) or min(r[2] for r in seen.values()), kind, n, note)); print(side, zh, n, [(r[2], r[4][:50], sum(r[7]), r[3]) for r in list(seen.values())[:4]])
with open(ROOT / 'data/huo.csv', 'w', encoding='utf8', newline='') as f: w = csv.writer(f); w.writerow('去向 著作 作者 年份 类别 次数 说明'.split()); w.writerows(O)
js = ROOT / 'assets/data.js'; t = js.read_text('utf8'); D['huo'] = [list(o) for o in O]; js.write_text('window.D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';', 'utf8')

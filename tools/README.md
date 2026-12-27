# 怎样重算

## 1. 取数（在 GitHub Actions 上）

原始数据太大（OpenAlex 全库七百多 GB），取数和初步汇总都在 Actions 里做，结果推到 `raw-*` 分支。到仓库的 Actions 页手动运行：

| 流程 | 程序 | 结果 |
|---|---|---|
| 取数·零散 | `qushu/misc.py` `loc.py` `schema.py` | `raw-shi`：国会图书馆、名人、UNESCO、NCES、维基文库 |
| 取数·论文 | `qushu/lun1.py` `lun_he.py` `lun2.py` `lun_end.py` `wikidoi.py` | `raw-lun`：论文、引用、专利、新闻、维基 |
| 取数·年鉴 | `qushu/nianjian.py` | `raw-nj`：中国统计年鉴 |

## 2. 计算（本地，几分钟）

需要 Python 3 和 numpy。把各分支放进同一个目录：

```
git fetch origin raw-shi:refs/remotes/origin/raw-shi raw-misc:refs/remotes/origin/raw-misc raw-lun:refs/remotes/origin/raw-lun raw-nj:refs/remotes/origin/raw-nj
mkdir -p raw/nj
for b in shi misc lun; do git archive origin/raw-$b | tar x -C raw; done
git archive origin/raw-nj | tar x -C raw/nj
```

再依次运行：

```
python3 tools/suan/renwu.py raw     # 名人
python3 tools/suan/shumu.py raw     # 历代书目
python3 tools/suan/zong.py  raw     # 汇总，写 assets/data.js
python3 tools/suan/huo.py   raw     # 文理往来的著作，写 data/huo.csv 并补进 data.js
```

## 3. 其他

- `zuotu.py`：生成拓片麻点 `assets/ta.webp`。
- `ziti.py <朱雀仿宋.ttf> <思源黑体目录>`：按页面用字裁剪字体。改了文案以后要重跑。
- `nations.py`、`../data/topics.csv`：四千多个研究主题怎样归到三十个门类。
- `../data/fenliu.txt`：分流图里每门学问的分家年份和说明。

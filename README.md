# 文科去来

一份人文水文志：两千六百年里，文科占过人类学问的几成，水又流到哪里去了。

**在线看：<https://wanglu2016.github.io/wenke-qulai/>**

![首页：三种墨分别是文史哲、社会科学、理工农医，横看是年代，竖看是各占几成](docs/shouye.jpg)

长江边的涪陵有一道石梁叫白鹤梁，江水枯到底才露出来。古人在上面刻鱼题字，记下水退到了哪里，前后一千两百多年。这个网站照它的办法，给文科立一份水文志：用十几把互不相干的尺子，量文科有多大、谁在用它、它自己变了没有。

## 七页

| 页 | 看什么 |
|---|---|
| [水位](https://wanglu2016.github.io/wenke-qulai/) | 名人、历代书目、藏书、论文、学生五把尺子，量出五个大小不同的文科 |
| [分流](https://wanglu2016.github.io/wenke-qulai/fenliu.html) | 医学、物理、经济学、计算机哪一年从文科里分出去，今天各有多宽 |
| [流量](https://wanglu2016.github.io/wenke-qulai/liuliang.html) | 十个门类、五十来个学科的涨落；1479 个文科题目可以搜索 |
| [灌溉](https://wanglu2016.github.io/wenke-qulai/guangai.html) | 论文、专利、新闻、七种语言的维基百科、政策文件，谁在用文科；文理之间引用的来往 |
| [水质](https://wanglu2016.github.io/wenke-qulai/shuizhi.html) | 独著、合作、语言、图书、经费、旧书：文科怎样干活 |
| [题刻](https://wanglu2016.github.io/wenke-qulai/tike.html) | 从哪里来，往哪里去。也可以自己刻一行字，存成拓片 |
| [说明](https://wanglu2016.github.io/wenke-qulai/shuoming.html) | 来源、算法、口径，以及不准的地方 |

## 量出来的几件事

- **同一个文科，尺子不同，大小差二十几倍。** 国会图书馆的书里占 83%，登记过的论文里占 34%，政策文件的引用里占 38%，核心期刊里占 14%，专利的引用里占 3.9%。
- **文史哲退过两次潮。** 一次在 1600 到 1800 年，水流向理工；一次从 1980 年代到现在，水流向社会科学。中间将近两百年是平的。
- **“2020 年以后文科论文大跌”多半是数据库造成的。** 微软学术停办以后，没有 DOI 的文科成果收不进来了。只数有 DOI 的，文科 2020 年占 34.5%，2025 年占 33.6%。真在跌的是文史哲，从 9.8% 到 7.2%。
- **理工农医引文科，引得比任何时候都多。** 涨的全是社会科学，引得最多的是量表和研究方法。
- **越旧的书越归文史哲。** 全部引用里它占 2%，两百年以上的旧书里占三成多。
- **文科的题目更会回来。** 退潮的题目里，理工农医每二十个回来三个，文史哲回来四个，社会科学回来六个。

## 下载

整个网站的离线版：[wenke-qulai-site.zip](https://github.com/wanglu2016/wenke-qulai/raw/main/download/wenke-qulai-site.zip)。解压后双击 `index.html`，不用联网。

## 数据来源与许可

| 用在哪里 | 来源 | 许可 |
|---|---|---|
| 名人 | Wikidata，2026 年 12 月 | CC0 |
| 历代书目 | 维基文库所收正史艺文、经籍志与《四库全书总目》 | 原书公有领域 |
| 藏书 | 美国国会图书馆 MARC 图书全集，1054 万条 | 公有领域 |
| 论文与引用 | OpenAlex 全库，2.39 亿篇，2026 年 12 月 | CC0 |
| 专利、新闻、推特、基金 | SciSciNet v2 | CC BY |
| 维基百科引文 | 英、中、法、德、西、日、俄七种维基的全站转储 | CC BY-SA |
| 政策文件 | Fang 等，arXiv 2407.09854 | 引用论文数字 |
| 学生 | 《中国统计年鉴》、《北京大学教育评论》2011（2）、NCES、联合国教科文组织统计所 | 见说明页 |

程序用 [MIT](LICENSE) 许可，文字和图用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh)，数据各依原来的许可。标题字体朱雀仿宋、正文字体思源黑体，都是 SIL 开放字体许可（[assets/fonts](assets/fonts)）。拓片的麻点、水尺和石鱼由程序画成，没有用白鹤梁的照片。

## 目录

```
index.html 等七页      网页，原生 HTML、CSS、SVG，不用框架
assets/data.js        页面用到的全部数字
assets/app.js         画图的工具
data/                 题目归类表、历代书目逐类部数、分家年表、文理往来的著作
tools/qushu/          取数，在 GitHub Actions 上跑
tools/suan/           计算
download/             离线版
```

取来的中间数据放在 `raw-shi`、`raw-misc`、`raw-lun`、`raw-nj` 四个分支。重算的步骤见 [tools/README.md](tools/README.md)。

## 本地运行

双击 `index.html` 就能看。也可以：

```
python3 -m http.server 8000
```

姊妹篇：[人类知识疆域图](https://wanglu2016.github.io/zhishi-jiangyu/)、[哲学疆域图](https://wanglu2016.github.io/zhexue-jiangyu/)。

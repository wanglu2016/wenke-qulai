"""先看一眼各份数据长什么样。"""
from common import *
c = connect(); f = files(); print(len(f), f[0], f[len(f)//2])
for r in c.execute(f"describe select * from read_parquet('{f[len(f)//2]}')").fetchall(): print(r[0], '|', str(r[1])[:260])
B = 'https://storage.googleapis.com/sciscinet-neo/v2/'
for n in ('sciscinet_link_newsfeed', 'sciscinet_newsfeed_metadata', 'sciscinet_link_patents', 'sciscinet_link_nobellaureates', 'sciscinet_link_nsf', 'sciscinet_nsf_metadata', 'sciscinet_link_nih', 'sciscinet_link_twitter', 'sciscinet_twitter_metadata', 'funders'):
    try:
        print('==', n, c.execute(f"select count(*) from read_parquet('{B}{n}.parquet')").fetchone())
        print(c.execute(f"describe select * from read_parquet('{B}{n}.parquet')").fetchall())
        print(c.execute(f"select * from read_parquet('{B}{n}.parquet') limit 3").fetchall())
    except Exception as e: print(n, str(e)[:300])

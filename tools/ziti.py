"""字体按页面实际用字裁剪。用法：python3 tools/ziti.py <朱雀仿宋.ttf> <NotoSansSC 所在目录>"""
import glob, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; O = ROOT / 'assets/fonts'; O.mkdir(exist_ok=True)
t = ''.join(Path(f).read_text('utf8') for f in [*glob.glob(str(ROOT / '*.html')), *glob.glob(str(ROOT / 'assets/*.js'))])
t = ''.join(sorted(set(t) | {chr(i) for i in range(32, 127)} | set('“”‘’…—·、。，；：？！（）《》〈〉【】％')))
# 全站用的仿宋只留页面用字；“你也刻一行”要让人随意写，另做一份含常用三千七百字的，只有题刻页会下载
common = ''.join(bytes([a, b]).decode('gb2312') for a in range(0xB0, 0xD8) for b in range(0xA1, 0xFF) if not (a == 0xD7 and b > 0xF9))
for src, name, txt in ((sys.argv[1], 'zhuque', t), (sys.argv[1], 'zhuque-quan', ''.join(sorted(set(t + common)))), (f'{sys.argv[2]}/NotoSansSC-Regular.otf', 'nsc-400', t), (f'{sys.argv[2]}/NotoSansSC-Bold.otf', 'nsc-700', t)):
    (O / 'yongzi.txt').write_text(txt, 'utf8'); subprocess.run(['pyftsubset', src, f'--text-file={O}/yongzi.txt', '--flavor=woff2', '--layout-features=kern,liga,tnum,palt,vert', f'--output-file={O}/{name}.woff2'], check=True); print(name, (O / f'{name}.woff2').stat().st_size // 1024, 'KB')
(O / 'yongzi.txt').unlink()
(O / 'fonts.css').write_text('@font-face{font-family:"ZhuqueKe";src:url(zhuque.woff2) format("woff2");font-display:swap}\n@font-face{font-family:"ZhuqueQuan";src:url(zhuque-quan.woff2) format("woff2");font-display:swap}\n@font-face{font-family:"NSC";font-weight:400;src:url(nsc-400.woff2) format("woff2");font-display:swap}\n@font-face{font-family:"NSC";font-weight:600 700;src:url(nsc-700.woff2) format("woff2");font-display:swap}\n')

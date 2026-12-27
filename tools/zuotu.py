"""生成拓片的纹理：墨拓在石头上扑不匀、石面剥落留下的白斑与裂纹。输出一张可以上下左右无缝平铺的透明图，白的地方是没拓上的纸。"""
from pathlib import Path
import numpy as np, cv2
R = np.random.default_rng(764); S = 1024; O = Path(__file__).resolve().parents[1] / 'assets'
def noise(cell, seed):
    g = np.random.default_rng(seed).random((S // cell, S // cell)).astype(np.float32); g = np.pad(g, 3, mode='wrap'); k = cv2.resize(g, None, fx=cell, fy=cell, interpolation=cv2.INTER_CUBIC); o = 3 * cell; return k[o:o + S, o:o + S]
f = sum(noise(c, i) * w for i, (c, w) in enumerate(((256, .30), (128, .26), (64, .2), (32, .14), (16, .10)))); f = (f - f.min()) / (f.max() - f.min())
fine = noise(4, 40) * .55 + noise(2, 41) * .45; mid = noise(8, 42)
a = np.zeros((S, S), np.float32)
a += np.clip((fine - .705) * 5, 0, 1) * np.clip((f - .42) * 2.6, 0.03, .85)              # 细麻点，成片出现
a += np.clip((mid * .6 + fine * .4 - .74) * 9, 0, 1) * np.clip((f - .36) * 3, .06, 1)  # 小块剥落
def crack(n, st, w):
    """石头的层理和裂纹：大致横走，折折断断，不打圈。"""
    m = np.zeros((S * 3, S * 3), np.uint8)
    for _ in range(n):
        p = R.random(2) * S + S; d0 = R.normal(0, .22) + (np.pi if R.random() < .5 else 0); pts = [p.copy()]
        for _ in range(st): p = p + R.uniform(8, 30) * np.array([np.cos(d0 + R.normal(0, .5)), np.sin(d0 + R.normal(0, .5))]); pts.append(p.copy())
        for q in range(len(pts) - 1):
            if R.random() < .82: cv2.line(m, tuple(np.int32(pts[q] * 8)), tuple(np.int32(pts[q + 1] * 8)), 255, w, cv2.LINE_AA, 3)
    return np.max([m[i * S:(i + 1) * S, j * S:(j + 1) * S] for i in range(3) for j in range(3)], 0).astype(np.float32) / 255
a = np.maximum(a, crack(4, 16, 1) * np.clip(fine * 1.9 - .4, 0, 1) * .7)
a = np.clip(a, 0, 1); a = cv2.GaussianBlur(a, (0, 0), .55)
rgba = np.zeros((S, S, 4), np.uint8); rgba[..., :3] = (238, 241, 240); rgba[..., 3] = (a * 255).astype(np.uint8)
cv2.imwrite(str(O / 'ta.webp'), rgba, [cv2.IMWRITE_WEBP_QUALITY, 62]); print((O / 'ta.webp').stat().st_size // 1024, 'KB', a.mean())

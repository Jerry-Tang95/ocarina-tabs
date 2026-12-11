# -*- coding: utf-8 -*-
"""把一张/多张曲谱渲染成「音名 + 简谱」的卡片式指法图（PNG），并输出一份可打印 HTML。

用法：
    python scripts/render_cards.py spec.json

spec.json：
{
  "title": "塞尔达摇篮曲 · 完整版",
  "outdir": "D:/DSH/塞尔达摇篮曲_完整版",
  "cols": 2, "width": 600,
  "phrases": [
    {"label": "第一段", "notes": ["E","G","D","C"]},
    {"label": "第二段", "notes": ["G","F","E","D"]}
  ]
}

要点（都是踩出来的）：
- 卡片里 SVG 宽度 = 卡片宽 - 40，陶笛大约 230 px；拉满会把轮廓瑕疵放大。
- 两列足够；一列太长、四列在手机上字会糊。
- 图下固定两行：上行音名，下行简谱（带点的是高八度）。
- 长曲按段切图，每段一张，同时给一份完整 HTML 供缩放/打印。
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("bs", os.path.join(HERE, "build_sheet.py"))
bs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bs)

try:
    from PIL import Image, ImageChops
except ImportError:
    Image = None

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    shutil.which("google-chrome") or "",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]
CHROME = next((c for c in CHROME_CANDIDATES if c and os.path.exists(c)), None)

CSS = """
body{margin:0;background:#FBF8F3;font-family:'Microsoft YaHei','PingFang SC',sans-serif;color:#1B2A41}
h2{font-size:19px;margin:0;padding:16px 18px 4px;font-weight:600}
.hint{font-size:13px;color:#8A6A32;padding:0 18px 10px}
.grid{display:grid;gap:8px;padding:12px;box-sizing:border-box}
.tab{background:#fff;border:1px solid #E6DDCE;border-radius:8px;padding:6px 6px 6px}
.tn{text-align:center;font-size:16px;font-weight:700;color:#1B2A41;margin-top:3px}
.tm{text-align:center;font-size:16px;font-weight:700;color:#8A6A32;margin-top:7px}
.hi{position:relative;display:inline-block;padding-top:9px}
.hi::before{content:"";position:absolute;left:50%;top:0;transform:translateX(-50%);
  width:5px;height:5px;border-radius:50%;background:#8A6A32}
"""


def cards(notes, tab_w):
    out = []
    for n in notes:
        svg = bs.ocarina_svg(n).replace(
            'class="oc"',
            f'style="width:{tab_w - 40}px;height:auto;display:block;margin:0 auto"')
        out.append(f'<div class="tab">{svg}<div class="tn">{n}</div>'
                   f'<div class="tm">{bs.note_to_jianpu(n)}</div></div>')
    return "".join(out)


def trim(path):
    if not Image:
        return None
    im = Image.open(path).convert("RGB")
    bg = Image.new("RGB", im.size, (251, 248, 243))
    bbox = ImageChops.difference(im, bg).getbbox()
    if bbox:
        x0, y0, x1, y1 = bbox
        im = im.crop((max(x0 - 12, 0), max(y0 - 12, 0),
                      min(x1 + 12, im.width), min(y1 + 12, im.height)))
    im.save(path)
    return im.size


def shoot(html, png, width, height):
    tmp = os.path.join(os.path.dirname(png), "_tmp_render.html")
    open(tmp, "w", encoding="utf-8").write(html)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=2", f"--window-size={width},{height}",
                    f"--screenshot={png}", "file:///" + tmp.replace("\\", "/")],
                   check=False, capture_output=True)
    os.remove(tmp)
    return trim(png)


def main():
    if len(sys.argv) < 2:
        sys.exit("用法: python render_cards.py spec.json")
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    outdir = cfg.get("outdir") or os.path.dirname(os.path.abspath(sys.argv[1]))
    os.makedirs(outdir, exist_ok=True)
    cols = int(cfg.get("cols", 2))
    width = int(cfg.get("width", 600))
    tab_w = (width - 24 - 8 * (cols - 1)) // cols

    phrases = cfg.get("phrases") or [{"label": "曲谱", "notes": cfg.get("notes", [])}]
    missing = sorted({n for p in phrases for n in p["notes"] if n not in bs.FINGER})
    if missing:
        sys.exit(f"指法表里没有这些音: {missing}")
    if not CHROME:
        sys.exit("找不到 Chrome，无法截图；可只生成 HTML")

    n_total = 0
    for i, p in enumerate(phrases, 1):
        notes = p["notes"]
        n_total += len(notes)
        rows = (len(notes) + cols - 1) // cols
        html = (f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}"
                f".grid{{grid-template-columns:repeat({cols},{tab_w}px);width:{width}px}}"
                f"</style></head><body><h2>{cfg.get('title','')} · {p.get('label', '')}</h2>"
                f"<div class='hint'>{len(notes)} 个音，按顺序从左到右、从上到下</div>"
                f"<div class='grid'>{cards(notes, tab_w)}</div></body></html>")
        png = os.path.join(outdir, f"{p.get('label', f'第{i}段')}_指法图.png")
        size = shoot(html, png, width, 120 + rows * 570)
        print(p.get("label", i), len(notes), "音 →", png, size)

    blocks = []
    for p in phrases:
        blocks.append(f"<h3 style='font-size:16px;margin:22px 0 8px;padding-left:10px;"
                      f"border-left:3px solid #C8A063'>{p.get('label','')}（{len(p['notes'])} 音）</h3>"
                      f"<div class='grid' style='grid-template-columns:repeat({cols},{tab_w}px);width:{width}px'>"
                      f"{cards(p['notes'], tab_w)}</div>")
    html = (f"<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{cfg.get('title','')}</title><style>{CSS}"
            f"body{{max-width:{width + 40}px;margin:0 auto}}"
            f"h1{{font-size:21px;margin:18px 16px 6px}}"
            f".sub{{font-size:13px;color:#6B6357;margin:0 16px 10px;line-height:1.8}}</style></head><body>"
            f"<h1>{cfg.get('title','')}</h1>"
            f"<div class='sub'>共 {n_total} 个音，分 {len(phrases)} 段。深色按住，白色松开，孔里是手指名；"
            f"图下两行：音名 + 简谱（带点的是高八度）。</div>{''.join(blocks)}</body></html>")
    hp = os.path.join(outdir, f"{cfg.get('title','曲谱')}_{n_total}音.html")
    open(hp, "w", encoding="utf-8").write(html)
    print("HTML:", hp, os.path.getsize(hp), "字节")
    print("总音数:", n_total)


if __name__ == "__main__":
    main()

---
name: ocarina-tabs
description: 把任意曲谱转成逐音陶笛指法图解（12 孔 AC）。
version: 2.0.0
author: Hermes Agent + TJL
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [ocarina, sheet-music, fingering, html, png, zelda]
    category: creative
---

# 陶笛曲谱 → 逐音指法图解

## When to Use / 何时用

- 用户给一段旋律（音名、简谱数字、或游戏按键），要「做成图解」。
- 已有图解 HTML 要按首导出 PNG。
- 不适用：找乐谱源文件、转 MIDI → `music-scores`。

## 输入

写一份 JSON（照抄 `templates/songs.demo.json` 改；《时之笛》12 首的现成数据在 `templates/songs.zelda.json`，含按键、用途、难度、提示）：

```json
{"title": "曲谱集", "reference": ["C","D","E","F","G"],
 "songs": [{"cn": "小星星", "en": "Twinkle",
            "notes": ["C","C","G","G","A","A","G"],
            "use": "练习", "level": "入门", "tip": "每句收气"}]}
```

- `notes` 用音名：`C D E F G A B`、高八度 `C′ D′ E′`、升号 `C♯ D♯ F♯ G♯ A♯`、低音 `A₀ B₀`。
- 或者给 `jianpu`（`"1 1 5 5 6 6 5"`，高八度 `1'`，低音 `6,`）或 `keys`（`"C左 C上 C右"`，塞尔达按键）。
- 三种同时给会互校，任一处不一致直接报错——这是防手误用的。

## 用户直接贴简谱时：先逐字抄成音名，再核对总数

1. 1=C 时 `1..7` = `C D E F G A B`；数字**上方**有点是高一八度（`2̇` = `D′`、`3̇` = `E′`），下方有点是低八度。
2. `#4` 是 `F♯`（1=C 里最常见的变化音），不是 `F`。它在指法表里是交叉指法：左手四孔 + 右手小指 + 双拇指共 7 个孔，交付时单独提醒一句「右手只按小指」。
3. `-`、`—` 是**延长记号，不产生新卡片**；`|` 是小节线，也不产生音。抄完先数音符个数（例：九句 8+8+8+8+8+8+8+8+7 = 71），和用户预期对上再出图。
4. 拍号与速度（如 3/4、72 BPM）写进标题说明；**时值不画**——一个音一张卡片，节奏靠用户对原谱数拍。交付时主动说明并给出选项：「要不要在图下加节拍标记」。

## 一条命令

```bash
python scripts/build_sheet.py songs.json -o 图解.html
```

末尾打印 `VERIFY {...}`，**`ok: true` 才算通过**：

- `tabs`：总图数，应等于所有曲目的音数之和
- `outside`：越界的孔（中心 + 每 45° 的边缘点做点在多边形内判断），必须 0
- `mismatch`：指法不符的音，必须空
- `overlap`：互相重叠的孔，必须空

校验是纯 Python 射线法，**不需要浏览器**；只有拆 PNG 才要开浏览器。改完先跑 `--check`，比开页面快得多。

## 不能改的四件事

1. **笛身用 `assets/body_path.txt`**：它是从正规 12 孔指法图照片的 alpha 通道描出的 307 点闭合轮廓（面积吻合 99.4%）。它不是圆、不是蛋、不能手画——用户三次说「又变成圆的了」「吹嘴都不见了」都出在手画轮廓上。
2. **吹嘴朝下**：轮廓本身已含朝下的锥形短管，不用另画。
3. **两个拇指孔在吹嘴两侧的笛身轮廓之外，半径与八个指孔相同（31）**：用户要求过「孔的大小跟其他的孔一样大，现在太小了」，后来又要「放在吹嘴的两边，放在外面，不是里面」——所以它们画在笛身外、左右各一个夹着吹嘴管，不再参与「孔必须在笛身内」的校验，只查重叠。
4. **指法只查表**：`references/fingering-12hole-ac.md`，来源 Ocarina Quest 十二孔指法表，21 个音逐条抄录并互校。不凭记忆、不按常识推。

## 改版式：先出对比预览，确认后再动 SKILL

几何、孔位、标注这类改动，**先出一张 2–3 个候选并排的对比图**（同一音、同一尺寸、带方案标签），发给用户选；确认后再改 `scripts/build_sheet.py`、`SKILL.md`、`references/`、README 配图，最后才重出全部成品。用户原话：「先出一个图示给我看，确认没问题了再更新 SKILL」。

- 对比图用同一张卡片模板、同一音（选一个能把左右手都体现出来的音，如高音 D），否则看不出差别
- 每个候选给坐标，方便用户直接说「选 B」
- 预览阶段**不要**碰仓库、不要重出旧成品：改一次重出一次，会把用户手上正在用的图改乱

## 出图（按首拆 PNG）

浏览器打开 HTML，视口宽度设 1200，逐个 `.song` 截：

```python
rects = js("[...document.querySelectorAll('.song')].map(e=>{const r=e.getBoundingClientRect();return {x:r.x+scrollX,y:r.y+scrollY,w:r.width,h:r.height}})")
for i, r in enumerate(rects, 1):
    res = cdp('Page.captureScreenshot', format='png', captureBeyondViewport=True,
              clip={'x': r['x']-6, 'y': r['y']-6, 'width': r['w']+12, 'height': r['h']+12, 'scale': 1.6})
    open(f"out/{i:02d}.png", "wb").write(base64.b64decode(res['data']))
```

clip 用元素实际尺寸，音多的曲子换行也不会被裁。

批量出图更稳的做法是绕开 CDP，直接用 headless Chrome 一页一张：

```bash
chrome --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
  --window-size=600,1400 --screenshot=out.png "file:///D:/path/fig.html"
```

- Windows 上 headless 的**最小窗口宽是 500 px**：按 420 截图实际渲染的是 500 宽，右边会被裁。要窄图就按 500 出，或者靠 CSS 限宽。
- 页面高度不用估：先用 `--dump-dom` + 一段把 `document.images[0].getBoundingClientRect()` 和 `scrollHeight` 写进 `<title>` 的脚本量出来，再按该高度截；截完用 PIL 按背景色裁白边。

**给公众号/手机看的配图不要直接截整首**：一首 6 个音排成一行，缩到手机宽度后孔里的「食/中/名/小」全糊成点。做法是另建一个图页：白卡片 + 圆角 + 音名 + 简谱，**2 列、单卡 284 px**，再整块截图；29 个音这种只用来展示「自动换行」的，才用 4 列。同一篇文章里新旧对比图也要用同一套卡片模板重出，风格不一致会被看出来。

卡片内的陶笛 SVG 宽度保持 **230 px 左右**（比卡片内容区再窄一圈），不要拉满：放大会把描边轮廓的瑕疵（笛尾偏钝、颈部偏宽）放大成“形状不对了”的观感，用户以前就是在这种尺寸上看不过去的。

## 附录图集（把成品全送给读者）

要把所有曲子的图随文章分享时，一曲一图，另建一套文件名：

- 文件名用 `曲谱_<序号>_<曲名>.png`，与正文那几张演示图分开，不要混编
- 卡片页不要截图主 HTML 的 `.song`（带标题、用途、提示一堆小字），而是 `import build_sheet` 调 `ocarina_svg(note)` 拼图页——保证附录图与主文件同一套几何
- 两列、画布 600 px、截图 `scale=2`；音数多的自然变两行、三行
- 交完数一遍：正文标记数 + 附录标记数 = 应该出现的图总数

## 长曲与多段旋律（几十个音）

一段 40+ 音的长曲（完整旋律版儿歌、钢琴改编曲）默认**按乐谱的段落切**，一段一张 PNG，同时交一份完整 HTML：

```bash
python scripts/render_cards.py spec.json   # spec.json 里写 phrases: [{label, notes}, ...]
```

- 段数跟着用户的谱子走（他发四张谱就切四段），标题写「第 N 段」，让他能对着谱一段一段练
- 每段卡片页两列、画布 600 px，`scale=2` 截图后按背景色裁白边
- 再出一份把各段串起来的 HTML（可缩放、可打印），文件名带上总音数，方便确认没漏
- 交完报三个数：每段音数、总音数、以及指法表里有没有不认识的音（有就直接报错，不出图）

### 用户要「连贯、不要分段」时

照做：一张长图，01…N 连续编号，不加「第 N 段」标题；HTML 也做成一整块。技术上有两个硬限制：

1. **Chrome 单张截图高度上限约 16,384 px**（`--force-device-scale-factor=2` 下约 8,000 CSS px，两列约 28 行）。71 个音两列是 36 行，必须拆成两半渲染。
2. 拆半时**第二半页不要带标题**，两半用同一套 CSS 与 `padding`，截完各自用 PIL 按背景色裁边，再竖向拼接（中间留 16 px）；拼完检查接缝那一行有没有重复或漏掉编号。

```python
a = trim(shoot(page(1, 36), ...))       # 带标题
b = trim(shoot(page(37, 71, header=False), ...))
canvas = Image.new("RGB", (max(a.width, b.width), a.height + b.height + 16), BG)
canvas.paste(a, (0, 0)); canvas.paste(b, (0, a.height + 16))
```

长图交付时同时给 HTML：20,000 px 高的 PNG 在手机上只能靠放大看，HTML 能滚动、能打印。

## 交付前

- 放大看一张图：孔里应是 食/中/名/小/拇，深色＝按住。
- 把 `VERIFY` 的 `tabs / outside / mismatch` 三个数报给用户。
- 顺手抽查两个最容易错的音：**B**（只亮左手最上和最下两个孔 + 双拇）、**高音 D**（只亮左上小 + 右拇）。
- 曲名以曲目表为准（如「火之波莱罗」）：正文、图片文件名、插图映射三处必须是同一个字，否则某个文件名对不上、附录会静默少一张图。
- 用户拿别人的谱来对比时，先分版本再查指法：同名曲子常有「游戏内短版」和「完整旋律版」两套，两套都对；《塞尔达摇篮曲》的排查顺序和判定锚点写在 `references/fingering-12hole-ac.md` 的「同名曲子有两套」一节。

## 发布（改完必做）

本地 skill 目录是唯一能加载的入口，改完要同步到 **独立公开仓 `Jerry-Tang95/ocarina-tabs`**
（`README.md` + `assets/` + `references/` + `scripts/` + `templates/`）。

**README 必须写成「装进 Agent 直接用」而不是「命令行工具」**：用户明确要求过，这个仓库是一个 skill，装好后把需求发给 Agent 就出图。固定结构：

1. 顶部 5–6 个 shields.io 静态徽章（license / python / platform / ocarina / output / stars）
2. `docs/images/banner.png` 主图（1280×420，左文右卡片）
3. 一句话简介 + 「装进 AI Agent 之后，一句『把这段谱子做成图解』就够了」
4. **装进 Agent，直接跟它说就行**：四个 Agent 的 skills 路径、三条示例指令、Agent 自走的 5 步
5. **也可以自己跑（CLI）**：命令行用法放在这一节，标题不能叫「快速开始」——会让人以为必须先敲命令
6. 效果图（成品 / 单张细节 / 自检输出）、输入字段表、指法表、目录、已知限制

配图放 `docs/images/`，相对路径引用；截完图检查一句：图片引用路径全部存在，且 README 里没有空链接。

从零写 README 时直接复制 `templates/README.zh.md`（徽章 + 5 张图 + Agent 装法 + CLI 备选 的骨架），只改文字不重排版。

- **不要放进 `consultant-dashboard-skills`**：那是用户的运营看板仓，用户明确要求过不要往里塞。
- 新建公开仓用 `gh repo create <name> --public --source=. --remote=origin --push`（工作目录先 `git init -b main` 并提交一次）；推完用 API 确认 `private: false`。
- 推完用 Contents API 把 `scripts/build_sheet.py`、`assets/body_path.txt`、`templates/songs.demo.json`
  拉到空目录（保持 `scripts/` 旁边有 `assets/` 的结构）跑一遍，产物字节数与本地一致才算发成功。
- README 改完要验两层：拉 `raw.githubusercontent.com/<owner>/<repo>/main/README.md` 看章节是否到位（Contents API 有缓存，会回旧尺寸）；再用 `Accept: application/vnd.github.html+json` 数一遍渲染出的 `<img>`（徽章 + 配图都要计数）。
- **图换了、页面还是旧图**：不是浏览器缓存，是 camo 按 URL 缓存，Ctrl+F5 无效。判据：`contents` API 的 `size` 已经变了，但 `raw` 拉下来的字节数没变。解法是**改名**（`banner.png` → `banner-b.png`）并同步改 README 引用、删旧文件；`?v=2` 对 camo 有效但 raw CDN 不一定认，改名最稳。改完用 API 对一遍 size 与本地一致再回复用户。

## 踩过的坑

- **手画笛身** ⇒ 越画越像圆盘，用户一眼看出「没有陶笛的样子」。用资产里的轮廓。
- **按行取 alpha 左右极值当轮廓** ⇒ 多边形自交，`isPointInFill` 恒 false，误报「孔全在笛外」。要用逐点边界跟踪。
- **`svg.querySelector('path')` 取到吹嘴** ⇒ 孔位校验全假失败。筛 `fill` 含渐变的那个 path。
- **只测孔心不测边缘** ⇒ 半个圆露在笛身外看不见；四边 + 斜向都要测。
- **拇指孔画小 / 画进吹嘴管里** ⇒ 用户看不清，退回重做。要同径、画在笛身之外、吹嘴两侧（LT 186,470 / RT 430,470）。
- **孔边只探出 1px** ⇒ 45° 采样才暴露，肉眼看不出。不要缩半径也不要手改数字试；写几行脚本枚举候选中心（半径不变、保持左右对称），取第一个 `outside: 0` 的坐标落表。
- **简谱高八度画成下划线** ⇒ 那是减时线，会让人按错节奏；用数字上方的点。
- **图下只标音名不标简谱** ⇒ 会被要求补上。图下固定两行：上行音名（D、D′），下行简谱（带点的是高八度），配图导出时也一样。
- **对闭合轮廓跑 RDP 简化** ⇒ 首尾点重合让递归退化，点数一个不减，十几 KB 的 path 被复制 74 份。闭合轮廓改成按索引等距抽样（每 5 点取 1），再用面积比验收。
- **几十个音的长曲整首一张图** ⇒ 手机上看不清。默认按谱分段出图（`scripts/render_cards.py`），再附一份完整 HTML；用户明确说「连贯、不要分段」时照做，用「长曲与多段旋律」里拆半拼接的办法。
- **笛身上写「背面」小字** ⇒ 压在吹嘴管上像一块污渍。拇指圈里已经有「拇」，说明放到图注/README，不要印在管上。
- **拿旧版和新谱比「是不是同一首」** ⇒ 只看开头几个音会误判。要逐句比音程度数：本次旧版 49 音比新谱低四度、开头 8 个音完全对应，第 9 个音起分叉、且少了 5 句和 F♯——结论是「同一旋律的不同版本」，不是「一样」。用户给了完整谱就照他的谱重做，并在回复里列出「简谱 | 音名」逐句对照表。
- **拿自己的图对别人的图直接判错** ⇒ 先分清 6 孔 / 不同调 / 编号体系 / 游戏内短版 vs 完整旋律版，同名曲两套都可能是对的。

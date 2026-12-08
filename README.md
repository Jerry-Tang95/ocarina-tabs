# ocarina-tabs

![License](https://img.shields.io/badge/license-MIT-C8A063)
![Python](https://img.shields.io/badge/python-3.9%2B-3776AB)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-6B6357)
![Ocarina](https://img.shields.io/badge/ocarina-12--hole%20AC-C8A063)
![Output](https://img.shields.io/badge/output-HTML%20%2B%20PNG-1B2A41)
![Stars](https://img.shields.io/github/stars/Jerry-Tang95/ocarina-tabs?style=social)

![ocarina-tabs](docs/images/banner-b.png)

把一段曲谱变成**每个音一张陶笛指法图**：孔是深色的就按住，白色的就松开，孔里直接写是哪根手指。
输出单个 HTML（可打印、手机上能看），也能按首导出 PNG。

12 孔中音 C 调（AC）陶笛，音域 低音 A → 高音 F。

装进 AI Agent 之后，一句「把这段谱子做成图解」就够了，不用自己记命令。

<details>
<summary>目录</summary>

- [它解决什么问题](#它解决什么问题)
- [效果](#效果)
- [图解怎么看](#图解怎么看)
- [装进 Agent，直接跟它说就行](#装进-agent直接跟它说就行)
- [也可以自己跑（CLI）](#也可以自己跑cli)
- [输入怎么写](#输入怎么写)
- [输出是什么](#输出是什么)
- [指法表](#指法表)
- [示例曲目（《时之笛》12 首）](#示例曲目时之笛12-首)
- [常见问题](#常见问题)
- [更新记录](#更新记录)
- [反馈](#反馈)
- [文件结构](#文件结构)
- [它是怎么画出来的](#它是怎么画出来的)
- [二次开发](#二次开发)
- [已知限制](#已知限制)
- [数据来源与声明](#数据来源与声明)

</details>

---

## 它解决什么问题

看陶笛谱要来回换算：这个音是哪个音名 → 按哪几个孔 → 哪根手指。

一首七个音的曲子，就得换算七次。换算一次两秒，一句吹下来就断了节奏。

这个工具把「查表」换成「看图」：每个音一张完整的陶笛，照着按就行。

![流程](docs/images/flow.png?v=2)

---

## 效果

一首 8 个音的曲子（《火之波莱罗》），两张一行，手机上也看得清：

![曲谱示例](docs/images/sheet-b.png)

单张放大看：孔里写 食 / 中 / 名 / 小 / 拇，图下两行是音名和简谱，简谱数字上方的小圆点表示高八度。

![单张细节](docs/images/zoom-b.png)

---

## 图解怎么看

![图解标注](docs/images/anatomy-b.png)

| 位置 | 含义 |
|---|---|
| 深色实心孔 | 按住 |
| 白色空心孔 | 松开 |
| 孔里的 食 / 中 / 名 / 小 | 哪根手指：食指 / 中指 / 无名指 / 小指 |
| 孔里的 拇 | 背面拇指孔，画在吹嘴两侧、笛身轮廓之外 |
| 小一圈的圆（标「副」） | 中指旁的副孔，这 12 首里一直开着 |
| 图下第一行 | 音名，比如 D′ |
| 图下第二行 | 简谱，数字上方的小圆点表示高八度 |
| 左列 / 右列 | 左手 / 右手，食指一侧靠近吹嘴 |

---

## 装进 Agent，直接跟它说就行

这个仓库不只是一个脚本，还是一个 **skill**。`SKILL.md` 里写清了：什么时候该用它、输入怎么写、跑哪个命令、验收标准是什么。

把它放进 Agent 的 skills 目录：

```bash
# Claude Code
cp -r ocarina-tabs ~/.claude/skills/ocarina-tabs

# DSH
cp -r ocarina-tabs ~/.dsh/skills/ocarina-tabs

# WorkBuddy
cp -r ocarina-tabs ~/.workbuddy/skills/ocarina-tabs

# Hermes（放到自己的 skills 目录下）
cp -r ocarina-tabs "<hermes>/skills/creative/ocarina-tabs"
```

装好之后不用记命令，直接把曲谱和需求发过去：

```
把这几个音做成陶笛图解：D F A A B
```

```
《小星星》整首，C 调，出一份能发公众号的图
```

```
我只有简谱：1 1 5 5 6 6 5 4 4 3 3 2 2 1，帮我转成指法图
```

Agent 会自己走完这几步：

1. 读 `SKILL.md`，确认指法一律来自 `references/fingering-12hole-ac.md`，不许凭记忆
2. 把曲谱写成 `songs.json`（音名 / 简谱 / 游戏按键任选，写两种就互校）
3. 跑 `scripts/build_sheet.py`
4. 读脚本打印的 `VERIFY`，`outside` 不是 0、出现 `mismatch` 就回去改，改到全绿
5. 把 HTML（或按首拆好的 PNG）交给你

**验收标准写在 skill 里，不用你盯着。**

---

## 也可以自己跑（CLI）

```bash
git clone https://github.com/Jerry-Tang95/ocarina-tabs.git
cd ocarina-tabs

python scripts/build_sheet.py templates/songs.demo.json -o 图解.html
```

不需要装依赖，标准库就够（Python 3.9+）。

跑完会打印一行自检：

```
写出 图解.html 444547 字节
VERIFY {"ok": true, "tabs": 63, "outside": 0, "mismatch": [], "overlap": []}
```

![自检](docs/images/verify.png?v=2)

三个数字要看：

| 字段 | 含义 | 合格线 |
|---|---|---|
| `tabs` | 生成了多少张指法图 | 等于所有曲目的音数之和 |
| `outside` | 有孔露在笛身外 | 必须是 0 |
| `mismatch` | 指法和指法表对不上 | 必须是空 |
| `overlap` | 孔与孔重叠 | 必须是空 |

---

## 输入怎么写

写一份 JSON，`songs` 里每个对象是一首曲子：

```json
{
  "title": "陶笛练习曲",
  "reference": ["C", "D", "E", "F", "G"],
  "songs": [
    {
      "cn": "小星星",
      "en": "Twinkle Twinkle",
      "notes": ["C", "C", "G", "G", "A", "A", "G"],
      "use": "认音阶",
      "level": "入门",
      "tip": "每句结尾收气"
    }
  ]
}
```

字段说明：

| 字段 | 是否必填 | 说明 |
|---|---|---|
| `cn` | 是 | 曲名（中文） |
| `notes` / `jianpu` / `keys` | 至少一个 | 音符，三种写法任选 |
| `en` | 否 | 英文名，显示在曲名后面 |
| `use` | 否 | 用途，比如「传送到森之神殿」 |
| `level` | 否 | 难度标签，入门 / 进阶 |
| `tip` | 否 | 一句练习提示 |
| `reference` | 否 | 顶部「先认这几个音」的卡片，留空则取前几个出现过的音 |

### 三种音符写法

| 写法 | 例子 | 说明 |
|---|---|---|
| 音名 `notes` | `C` `D` `E` `F` `G` `A` `B` | 高八度写 `C′ D′ E′`；升号 `C♯ D♯ F♯ G♯ A♯`；低音 `A₀ B₀` |
| 简谱 `jianpu` | `"1 1 5 5 6 6 5"` | 高八度写 `1'`，低音写 `6,` |
| 游戏按键 `keys` | `"C左 C上 C右"` | 《时之笛》映射：`A=D`、`C下=F`、`C右=A`、`C左=B`、`C上=D′` |

三种同时给会**互相校对**，对不上直接报错。这是防手写错音用的。

---

## 输出是什么

- 一个自包含的 HTML，双击就开，手机上也能看，可直接打印
- 每首一曲一个区块，每行放 4–5 张指法图，音多的自动换行
- 图下两行：上行音名，下行简谱（带点的是高八度）
- 顶部有「先认这几个音」的对照卡

要按首导出 PNG，浏览器打开 HTML 后按 `.song` 元素逐个截：

```python
rects = js("[...document.querySelectorAll('.song')].map(e=>{const r=e.getBoundingClientRect();return {x:r.x+scrollX,y:r.y+scrollY,w:r.width,h:r.height}})")
for i, r in enumerate(rects, 1):
    res = cdp('Page.captureScreenshot', format='png', captureBeyondViewport=True,
              clip={'x': r['x']-6, 'y': r['y']-6, 'width': r['w']+12, 'height': r['h']+12, 'scale': 1.6})
    open(f"out/{i:02d}.png", "wb").write(base64.b64decode(res['data']))
```

---

## 指法表

`references/fingering-12hole-ac.md` 收录了 21 个音，来源是 [Ocarina Quest 十二孔陶笛指法表](https://ocarinaquest.com/zh/fingering-chart)，逐条抄录，再用实吹顺序互校。

主音阶（1=C）：

| 音 | 简谱 | 按住的孔 | 孔数 |
|---|---|---|---|
| C | 1 | L1 L2 L3 L4 R1 R2 R3 R4 LT RT | 10 |
| D | 2 | L1 L2 L3 L4 R1 R2 R3 LT RT | 9 |
| E | 3 | L1 L2 L3 L4 R1 R2 LT RT | 8 |
| F | 4 | L1 L2 L3 L4 R1 LT RT | 7 |
| G | 5 | L1 L2 L3 L4 LT RT | 6 |
| A | 6 | L1 L2 L4 LT RT | 5 |
| B | 7 | L1 L4 LT RT | 4 |
| C′ | 1̇ | L4 LT RT | 3 |
| D′ | 2̇ | L4 RT | 2 |
| E′ | 3̇ | L4 | 1 |

- L1–L4：左手，食指到小指，靠近吹嘴
- R1–R4：右手，食指到小指，靠近笛尾
- LT / RT：背面两个拇指孔
- LS / RS：中指旁的两个副孔，除最低三个音和 C♯、D♯ 外都开着

升降音和低音（`C♯ D♯ F♯ G♯ A♯ A₀ B₀`）见 references 里的完整表。

---

## 示例曲目（《时之笛》12 首）

`templates/` 里带的示例，也是这套工具最早的一批成品。12 首全在五个音之内（D、F、A、B、高音 D），认会五个指法就都能吹。

| # | 曲名 | 音数 | 难度 | 游戏里用来 |
|---|---|---|---|---|
| 01 | 塞尔达摇篮曲 | 6 | 入门 | 开王家纹章机关、召唤大妖精 |
| 02 | 艾波娜之歌 | 6 | 入门 | 召唤马 Epona |
| 03 | 萨莉亚之歌 | 6 | 入门 | 随时和萨莉亚对话 |
| 04 | 太阳之歌 | 6 | 入门 | 昼夜切换、定住部分怪物 |
| 05 | 时之歌 | 6 | 入门 | 开时之门、移动时间方块 |
| 06 | 风暴之歌 | 6 | 入门 | 下雨、开隐藏洞窟 |
| 07 | 森之小步舞曲 | 6 | 进阶 | 传送到森之神殿 |
| 08 | 火之波莱罗 | 8 | 进阶 | 传送到死亡火山口 |
| 09 | 水之小夜曲 | 5 | 进阶 | 传送到海利亚湖 |
| 10 | 魂之安魂曲 | 6 | 进阶 | 传送到沙漠巨像 |
| 11 | 暗之夜曲 | 7 | 进阶 | 传送到卡卡利科墓地 |
| 12 | 光之前奏曲 | 6 | 进阶 | 传送到时之神殿 |

合计 74 张指法图。这些数据没进仓库（游戏曲目属于任天堂），需要的话自己按 `templates/songs.demo.json` 的格式写一份。

---

## 常见问题

**孔里为什么要写字？**
因为读图的人不一定记得 L1 是哪根手指。直接写「食/中/名/小」，手指跟着字走。

**深色到底是按住还是松开？**
深色按住，白色松开。全篇一致，图例也标了。

**副孔要不要按？**
这 12 首里都不用，一直开着。只有最低三个音和 C♯、D♯ 才按。

**笛身为什么是描出来的，不用现成图标？**
通用陶笛图标孔位不对，也不分正反面。描照片至少孔位和外形跟真乐器对得上。

**能改调吗？**
简谱按 1=C 输出。要别的调，得自己换算音名再喂进去。

**支持 6 孔陶笛吗？**
不支持。6 孔的指法体系完全不同，这份表不能用。

**图能打印吗？**
能。HTML 里带 `@media print`，每首不会跨页断开。

**一定要装 Agent 才能用吗？**
不用。`scripts/build_sheet.py` 是独立脚本，命令行也能跑。

---

## 更新记录

- **2026-12-08** README 重写：加徽章、5 张配图、Agent 用法、图解标注、示例曲目表、FAQ
- **2026-12-07** 指法表扩到 21 个音；加几何与指法双向校验（`VERIFY`）
- **2026-12-06** 首个版本：笛身轮廓描边、两列指孔、单文件 HTML

---

## 反馈

用出问题、或者想要某个曲子，开个 issue 就行。
改代码更欢迎：跑一遍 `--check`，`VERIFY` 全绿再提 PR。

---

## 文件结构

```
SKILL.md                           给 AI agent 用的技能说明（工作流、验收标准、踩过的坑）
scripts/build_sheet.py             转换器：JSON → HTML，自带几何与指法校验
assets/body_path.txt               笛身轮廓：307 点闭合多边形
references/fingering-12hole-ac.md  21 个音的指法表
references/diagram-layout.md       孔位坐标、颜色、校验规则
templates/songs.demo.json          输入样例：小星星 / 欢乐颂 / 高音测试 / 两只老虎
docs/images/                       README 配图
```

---

## 它是怎么画出来的

**笛身不是手画的。** 从正规指法图的陶笛照片里取 alpha 通道，做逐点边界跟踪，降采样成 307 个点的闭合多边形，缩放后当 SVG path 用。多边形面积与原图掩膜面积吻合 99.4%。

**孔位用同一张图的原坐标**，八个指孔等径 31，两个副孔 12；两个拇指孔画在吹嘴两侧的笛身之外（左 186,470 / 右 430,470），与指孔同径，不参与「必须在笛身内」的校验，只查是否与别的孔重叠。

**每个孔都要验一遍**：孔心 + 每 45° 边缘点做点在多边形内判断；任一孔越界就报 `outside > 0`。

**指法不是数个数，是查孔名**：把图上深色的孔按坐标反查成 L1…RT，再和指法表比对。个数对但按错孔，一样算错。

---

## 二次开发

- **换曲目**：只改 JSON，不动代码
- **改笛身**：换掉 `assets/body_path.txt` 里那条路径，再跑一次 `--check`，`outside` 必须是 0
- **改孔位**：改 `scripts/build_sheet.py` 顶部的 `FRONT` / `SUBS` / `THUMBS`，同样要过校验
- **换乐器**：孔位和指法都要重做，但流程一样——把「怎么看算对」写成数字，让脚本自己报

---

## 已知限制

- 这是示意图，不是乐器实拍；外形按参考照片描的，细节（吹口槽、釉面）没有
- 只支持 12 孔 AC；6 孔陶笛指法完全不同，不能用这份表
- 简谱按 1=C 输出，转调需要自己换算
- 导出 PNG 依赖浏览器（CDP 截图），CLI 本身不需要

---

## 数据来源与声明

- 指法：Ocarina Quest《十二孔陶笛指法表》，逐条抄录并互校
- 轮廓与孔位：同站指法图的陶笛照片
- 本项目只整理旋律与指法，不含任何乐谱出版物的排版内容
- 《塞尔达传说》相关名称为任天堂商标，示例曲目仅用于个人练习

## License

[MIT](LICENSE)

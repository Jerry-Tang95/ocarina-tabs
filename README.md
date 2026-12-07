# ocarina-tabs

把一段曲谱转成**逐音陶笛指法图解**：每个音一张完整的 12 孔 AC 陶笛图，孔里标着该用哪根手指、按住还是松开。

Turn any melody (note names / 简谱 / game button sequence) into a per-note ocarina fingering sheet (12-hole alto C), as a single self-contained HTML, with optional per-song PNG export.

## 长什么样

- 每个音一张图：深棕色的孔＝按住，白色的孔＝松开
- 孔内直接写手指名：食 / 中 / 名 / 小 / 拇，副孔标「副」
- 吹嘴朝下，拇指孔在吹嘴两侧
- 图下给音名 + 简谱（1=C，数字上方的点表示高八度）
- 15 个音以内一行排完，更长的曲子自动换行

## 用法

```bash
python scripts/build_sheet.py songs.json -o 图解.html
```

`songs.json`：

```json
{
  "title": "陶笛练习曲",
  "reference": ["C", "D", "E", "F", "G"],
  "songs": [
    {
      "cn": "小星星",
      "en": "Twinkle Twinkle",
      "notes": ["C","C","G","G","A","A","G"],
      "use": "认音阶",
      "level": "入门",
      "tip": "每句结尾收气"
    }
  ]
}
```

音符写法任选一种，同时给多种会互校（对不上直接报错）：

| 写法 | 例子 |
|---|---|
| 音名 `notes` | `C D E F G A B`、高八度 `C′ D′ E′`、升号 `C♯ D♯ F♯ G♯ A♯`、低音 `A₀ B₀` |
| 简谱 `jianpu` | `"1 1 5 5 6 6 5"`，高八度 `1'`，低音 `6,` |
| 游戏按键 `keys` | `"C左 C上 C右"`（塞尔达：A=D、C下=F、C右=A、C左=B、C上=D′） |

跑完会打印一行自检：

```
VERIFY {"ok": true, "tabs": 63, "outside": 0, "mismatch": [], "overlap": []}
```

- `outside`：露到笛身外的孔（每个孔取中心 + 每 45° 边缘点做点在多边形内判断），必须 0
- `mismatch`：指法和指法表对不上的音，必须为空
- `overlap`：相互重叠的孔，必须为空

## 目录

```
SKILL.md                         给 AI agent 用的技能说明（中文）
scripts/build_sheet.py           转换器：JSON → HTML，自带几何与指法校验
assets/body_path.txt             笛身轮廓（307 点闭合多边形）
references/fingering-12hole-ac.md  21 个音的指法表
references/diagram-layout.md     孔位坐标、颜色、校验规则
templates/songs.demo.json        输入样例（小星星 / 欢乐颂 / 高音测试 / 两只老虎）
```

## 数据来源

- 指法：**Ocarina Quest**《十二孔陶笛指法表》，21 个音逐条抄录，并用实吹顺序互校
- 笛身轮廓与孔位：同一张指法图的陶笛照片，取 alpha 通道逐点边界跟踪、降到 307 点（与掩膜面积吻合 99.4%）
- 主音阶：低音 A → 高音 E；C♯/D♯/F♯/G♯/A♯ 与最低三个音也在表里

## 说明

- 这是示意图，不是乐器实拍；孔位与指法逻辑按上面那张表来。
- 只整理旋律与指法，不含任何乐谱出版物的排版内容。

## License

MIT

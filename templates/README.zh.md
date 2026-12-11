# <skill-name>

<!-- 徽章：替换 owner/repo 与参数；全部用 shields.io 静态徽章，不依赖 CI -->
![License](https://img.shields.io/badge/license-MIT-C8A063)
![Python](https://img.shields.io/badge/python-3.9%2B-3776AB)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-6B6357)
![Stars](https://img.shields.io/github/stars/<owner>/<repo>?style=social)

![banner](docs/images/banner.png)

一句话说清这个 skill 做什么、产出什么。末尾接一句：**装进 AI Agent 之后，一句「…」就够了，不用自己记命令。**

## 它解决什么问题

写「没有这个 tool 之前，人是怎么手工干这件事的」，三两句。配一张 `docs/images/flow.png`（输入 → 脚本 → 输出）。

## 效果

- `docs/images/sheet.png`：真实产物截图，一段小字说明看什么
- `docs/images/zoom.png`：局部放大，证明细节可读

## 装进 Agent，直接跟它说就行

这个仓库不只是一个脚本，还是一个 **skill**。`SKILL.md` 里写清了什么时候用它、输入怎么写、跑哪个命令、验收标准是什么。

```bash
cp -r <skill-name> ~/.claude/skills/<skill-name>
cp -r <skill-name> ~/.dsh/skills/<skill-name>
cp -r <skill-name> ~/.workbuddy/skills/<skill-name>
cp -r <skill-name> "<hermes>/skills/<category>/<skill-name>"
```

装好之后不用记命令，直接把需求发过去（给 2–3 条不同输入形态的例子，包括用户最容易随手发的那种）。

Agent 会自己走完：读 SKILL.md → 写输入文件 → 跑脚本 → 读校验输出、不通过就回去改 → 交成品。收尾一句：**验收标准写在 skill 里，不用你盯着。**

## 也可以自己跑（CLI）

命令、依赖、以及跑完打印的校验行（含字段含义表）。

> 这一节的标题不能叫「快速开始」——会让人以为必须先敲命令，盖掉上面的 Agent 用法。

## 输入/输出/结构/限制

字段表、输出形态、目录树、已知限制。

## 数据来源与声明

来源、许可、商标与版权声明。

# 07 可交互报告规范（HTML）

> 一句话：**报告的第一个动作应该是「点得动」，不是「读得下去」。**
> 交付给店主的 HTML 必须能在 `file://` 下离线打开、点击目录直达章节、滚到哪一段目录亮哪一段。

## 为什么单独立一条

v1.0.9 交付过一份报告，目录做成了 `<a href="#s6">`，但脚本里先 `e.preventDefault()`
再 `scrollIntoView()`。在 `file://` 或内嵌浏览器里脚本滚动被拦时，默认跳转已经被掐掉，
用户看到的是「点了没反应」——功能写了，等于没写。

所以规范把「跳转」和「高亮」拆开：**跳转交给浏览器原生锚点，脚本只负责高亮和兜底。**

## 必须项（缺一即不合格）

| # | 必须做 | 判定标准 |
|---|---|---|
| 1 | 吸顶目录 | `<nav class="toc">` 固定在顶部，覆盖全部一级章节，横向可滚 |
| 2 | 章节锚点 | 每个一级章节 `<section id="sN">`，目录 `<a href="#sN">` 一一对应，**数量必须相等** |
| 3 | 滚动高亮 | 滚到某节时目录对应项加 `.on`（颜色加深），用 IntersectionObserver 实现 |
| 4 | KPI 可点 | 首屏数字卡是 `<a href="#章节">`，点数字直达对应段落（交付数→08、成本线→05、类目→03） |
| 5 | 回到顶部 | 右下悬浮按钮，滚过 620px 才出现，点击平滑回顶 |
| 6 | 打印态隐藏 | `@media print` 里目录与回顶按钮 `display:none`，不影响 PDF 排版 |

## 技术红线

1. **不要 `preventDefault()` 阻拦锚点。** 需要平滑用 CSS `html{scroll-behavior:smooth}`。
2. **兜底链路固定**：700ms 内页面没动 → `location.hash` → 再 450ms 没动 → `scrollIntoView(true)`。
3. **零外部依赖**：不引外链 CSS/JS/字体/图片，`file://` 直开、离线可打印。
4. **`scroll-margin-top` 必设**（≥56px），否则吸顶目录会盖住章节标题。
5. **打印宽度按 A4 校**：可打印宽度约 742px（`@page margin 10mm`），表格不许横向溢出。

## 参考实现

`scripts/report_shell.py` 提供三个函数，直接 import 即可：

```python
from scripts.report_shell import CSS as SHELL_CSS, TAIL, kpi, toc

style = f"<style>{CSS}{SHELL_CSS}</style>"
nav = toc([("s0", "结论先行"), ("s1", "01 店情"), ("s2", "02–03 扫描")])
card = kpi("可上架", 7, "条", href="#s6", hl=True)
page = f"<html>…{nav}…{card}…{TAIL}"   # TAIL 自带 </body></html>
```

样例报告 `examples/report-v109-sample.html` 已接入：吸顶目录 8 项、6 张 KPI 卡可点、滚动高亮、回顶按钮。

## 验收（交付前必须自己点一次）

1. 浏览器打开本地文件，点目录**第 3 项**，页面停在该章节标题下方 56px 处；
2. 点首屏**「可上架」数字卡**，跳到 08 交付；
3. 手动滚两屏，右侧回顶按钮出现，点击回顶；
4. 打印预览：目录与回顶按钮消失，表格不出页。

四条全过才算交付；任何一条不过，回 `scripts/report_shell.py` 查，不要在原文件里打补丁。

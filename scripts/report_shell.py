"""可交互单文件报告的公共外壳（v1.0.10）。

给任意自包含 HTML 报告补三样东西：

1. **吸顶目录 + 滚动高亮**：``toc()`` 生成目录，``TAIL`` 里的脚本用 IntersectionObserver
   标出当前章节；浏览器不支持就直接跳过，不影响跳转。
2. **KPI 卡可点**：``kpi()`` 把数字卡渲染成 ``<a href="#章节">``，点数字直达对应段落。
3. **回到顶部**：右下角悬浮按钮，滚过 620px 才出现。

三条踩过的坑，写进实现里，别再犯：

* **跳转只用原生锚点。** ``<a href="#sN">`` + ``<section id="sN">`` + ``html{scroll-behavior:smooth}``。
  不要 ``e.preventDefault()`` 之后再手动 ``scrollIntoView()``——在 ``file://``
  或某些内嵌浏览器里，脚本滚动一旦被拦，用户看到的就是「点了没反应」，
  而且默认行为已经被自己掐掉了，连兜底都没有。
* **JS 只补高亮与兜底。** 点击后 700ms 内页面没动，才依次退到
  ``location.hash`` → ``scrollIntoView``；正常浏览器永远走原生那条路。
* **打印态隐藏目录和回顶按钮。** 导出 PDF 时它们不该占版面。

零外部依赖：不引外链 CSS/JS/字体/图片，``file://`` 直接打开、离线可打印。
"""

from __future__ import annotations

import html
from typing import Iterable, Sequence

__all__ = ["CSS", "kpi", "toc", "TAIL"]


def _esc(text: object) -> str:
    return html.escape(str(text), quote=True)


CSS = """
/* ---------- 可交互外壳（report_shell） ---------- */
nav.toc{align-items:center}
nav.toc .toc-lab{
  flex:0 0 auto; font-size:11px; letter-spacing:.16em; color:var(--muted,#5d6b80);
  padding:12px 10px 10px 2px;
}
nav.toc a.on{color:#b8420f; border-bottom-color:#ff7a59; font-weight:600}
a.kpi{display:block; color:inherit; text-decoration:none; transition:border-color .15s, box-shadow .15s}
a.kpi .k,a.kpi .v{display:block}
a.kpi:hover{border-color:#ffd9cd; box-shadow:0 12px 30px rgba(16,26,43,.10)}
a.kpi:focus-visible{outline:2px solid #ff7a59; outline-offset:2px}
.totop{
  position:fixed; right:22px; bottom:26px; z-index:40; width:40px; height:40px;
  border-radius:50%; border:1px solid #e2e7ef; background:#fff; color:#2b3a52;
  font-size:16px; line-height:1; cursor:pointer; opacity:0; pointer-events:none;
  box-shadow:0 8px 22px rgba(16,26,43,.14); transition:opacity .18s;
  font-family:inherit;
}
.totop.show{opacity:1; pointer-events:auto}
.totop:hover{border-color:#ffd9cd; color:#b8420f}
@media print{
  nav.toc,.totop{display:none !important}
}
"""


def toc(items: Sequence[tuple[str, str]], label: str | None = "目录") -> str:
    """吸顶目录。``items`` 是 ``[(锚点 id, 显示文字), ...]``，顺序即展示顺序。"""
    links = "".join(f'<a href="#{_esc(anchor)}">{_esc(text)}</a>' for anchor, text in items)
    head = f'<span class="toc-lab">{_esc(label)}</span>' if label else ""
    return (
        '<nav class="toc" id="toc" aria-label="章节导航"><div class="wrap">'
        f"{head}{links}</div></nav>"
    )


def kpi(
    label: str,
    value: object,
    unit: str = "",
    href: str | None = None,
    hl: bool = False,
    cls: str = "kpi",
) -> str:
    """一张 KPI 卡；给 ``href``（如 ``#s6``）就变成可点的锚点卡。"""
    classes = cls + (" hl" if hl else "")
    inner = (
        f'<span class="k">{_esc(label)}</span>'
        f'<span class="v num">{_esc(value)}<small>{_esc(unit)}</small></span>'
    )
    if href:
        return f'<a class="{classes}" href="{_esc(href)}">{inner}</a>'
    return f'<div class="{classes}">{inner}</div>'


TAIL = """<button id="toTop" class="totop" type="button" aria-label="回到顶部">↑</button>
<script>
(function () {
  var secs = Array.prototype.slice.call(document.querySelectorAll('main section[id]'));
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.toc a'));
  var anchors = Array.prototype.slice.call(document.querySelectorAll('a[href^="#"]'));
  function setOn(id) {
    navLinks.forEach(function (a) {
      a.classList.toggle('on', a.getAttribute('href') === '#' + id);
    });
  }
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      var vis = entries.filter(function (e) { return e.isIntersecting; })
        .sort(function (a, b) { return a.boundingClientRect.top - b.boundingClientRect.top; });
      if (vis.length) setOn(vis[0].target.id);
    }, { rootMargin: '-56px 0px -66% 0px', threshold: 0 });
    secs.forEach(function (s) { io.observe(s); });
  }
  // 原生锚点负责滚动；这里只补高亮，并在页面没动时兜底
  anchors.forEach(function (a) {
    a.addEventListener('click', function () {
      var id = (a.getAttribute('href') || '').slice(1);
      if (!id) return;
      var el = document.getElementById(id);
      if (!el) return;
      setOn(id);
      var before = window.pageYOffset;
      setTimeout(function () {
        if (Math.abs(window.pageYOffset - before) < 4) {
          try { location.hash = '#' + id; } catch (err) {}
          setTimeout(function () {
            if (Math.abs(window.pageYOffset - before) < 4 && el.scrollIntoView) {
              el.scrollIntoView(true);
            }
          }, 450);
        }
      }, 700);
    });
  });
  var btn = document.getElementById('toTop');
  window.addEventListener('scroll', function () {
    btn.classList.toggle('show', window.scrollY > 620);
  }, { passive: true });
  btn.addEventListener('click', function () {
    try { window.scrollTo({ top: 0, behavior: 'smooth' }); }
    catch (err) { window.scrollTo(0, 0); }
  });
})();
</script>
</body></html>"""


def nav_items(sections: Iterable[tuple[str, str, str]]) -> list[tuple[str, str]]:
    """把 ``[(id, 编号, 标题), ...]`` 简化成 ``toc()`` 需要的二元组。"""
    out = []
    for sid, no, title in sections:
        out.append((sid, f"{no} {title}".strip() if no else title))
    return out

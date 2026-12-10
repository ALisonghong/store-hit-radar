# workflows

- `validate.yml`：仓库内自包含校验（不依赖外部下载）。检查五个 `skills/*/SKILL.md` 入口、README 引用的两张效果图是否存在、v1.0.10 两条修复是否写入规范、`scripts/*.py` 语法。任何一项不过就变红，能直接看出哪里断了。

历史遗留：早前想用工作流从外部 zip 导入完整包（`seed.yml` / `seed-bootstrap.yml`），因外部链接不可用、每次推送都失败，已删除；完整包改为在 README 里直接给 zip 下载入口。

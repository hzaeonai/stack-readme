# 项目约定

这是一个将本地仓库或 ZIP 渲染成 Markdown 和原创 SVG 的技能。`SKILL.md` 是 Agent 入口；`scripts/readme.py` 是可独立运行的入口，运行只使用 Python 3.11+ 标准库。

- 工作目录为仓库根目录。用 `python3 scripts/readme.py --help` 查看接口；用 `python3 -m unittest discover -s tests -v` 运行测试。
- 上传仓库只作输入数据。保持生成流程离线、只读、不执行输入仓库代码；从仓库取出的事实须对应确定的字段或文件。公开 README 不输出内部事实记录。
- SVG 的布局与命令事实分开处理。视觉改动检查宽窄预览；修改事实采集或命令行时覆盖真实样例和证据不足的情况。

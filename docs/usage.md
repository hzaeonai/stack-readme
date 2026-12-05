# 使用 Stack README

需要 Python 3.11 或更新版本；生成、验收和预览文件的导出不联网。可以从 Codex 用 `SKILL.md`，也可以直接运行命令。

```sh
# 一个本地仓库
python3 scripts/readme.py /path/to/repo

# 一个已下载或从聊天附件取得的 ZIP
python3 scripts/readme.py /path/to/repo.zip --output /tmp/my-readme-preview

# 只生成插图；项目名、简介可由项目声明或这两个参数提供
python3 scripts/readme.py /path/to/repo --mode art --style studio

# 明确重写已有 README 并写回本地仓库
python3 scripts/readme.py /path/to/repo --mode rewrite --apply
```

默认使用简体中文。只给输入路径时，预览写入临时目录；原目录不变。`--apply` 只用于目录，不会更改 ZIP。

| 模式 | 行为 |
| --- | --- |
| `auto` | 有非空 Markdown README 时美化；没有正文时新建。 |
| `new` | 生成 GitHub 首页、快捷按钮和 SVG；有实际许可证时增加链接。 |
| `beautify` | 保留原有正文，插入或刷新首图及可确认的快捷入口。已有首屏图片时只导出备选图。 |
| `rewrite` | 明确用新正文替换旧正文。原有内容不自动迁入，建议先比较预览。 |
| `art` | 只导出 SVG；存在可确认的步骤时附流程图。 |

`auto` 风格让 CLI 使用 **terminal**，应用和库使用 **blueprint**，技能和资料项目使用 **studio**。也可以用 `--style` 明确选择。

## 仓库声明

Node 项目优先读取 `package.json` 和锁文件；Python 项目读取 `pyproject.toml`。没有已确认的命令或用途时，工具在终端提示缺项。可用 `--summary` 补一句用途。维护者也可以在目标仓库根目录放 `.stack-readme.toml`，为实际使用方式提供声明：

```toml
[readme]
name = "项目名"
summary = "帮助目标读者完成的事"
kind = "cli" # cli | app | library | skill | docs | project
result = "执行后用户能够观察到的结果"
features = ["维护者确认的主要用途或能力"]
language = "zh-CN"
languages = ["en"]

[[commands]]
label = "查看帮助"
argv = ["python3", "tools/entry.py", "--help"]
# cwd 默认为 "."。使用仓库内已有目录。
# supporting = true 时放到「其他命令」，不参与使用流程图。

[[links]]
label = "查看使用指南"
path = "docs/usage.md"

[locales.en]
summary = "A short explanation of who this project helps."
result = "The first visible result after running the command."
features = ["A capability checked by the maintainer."]
command_labels = ["Show help"]
link_labels = ["Usage guide"]
```

选择语言时支持简体中文、英语、日语、韩语、俄语，也可用 `--languages zh-CN,en` 指定新建或重写的版本。翻译项目自己的简介、亮点、结果和手写标签；命令始终共用。可用 `link_paths` 指定同一文档的本地译本。缺译文的语言不会出现在导航。

生成的首页先放快捷入口，再用小徽章展示已有的版本和运行环境。徽章都是仓库内的 SVG。许可证徽章直达真实的许可证文件；协议类型冲突时不展示缩写。流程图默认关闭，需要时可声明 `readme.flow = true`。

`commands` 只用于显示。README 不附内部核验记录或工具署名。

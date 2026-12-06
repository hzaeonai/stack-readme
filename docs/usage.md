# 使用 Stack README

日常使用请看 [安装与调用](../README.md#quick-start)。各客户端的安装方式见 [Agent 兼容列表](agents.md)。下面是无需打开 Agent、直接批量生成的方式。需要 Python 3.11+；生成不联网。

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
| `beautify` | 保留原有正文，插入或刷新首图及可确认的快捷入口。已有首图（有管理标记且文件存在）时沿用，不重绘、不新增 SVG；版本变化只原地改写徽章文件。 |
| `rewrite` | 明确用新正文替换旧正文。原有内容不自动迁入，建议先比较预览。 |
| `art` | 只导出 SVG；存在可确认的步骤时附流程图。 |

### 增量更新

README 已存在且只是内容或版本变了，用默认的 `beautify`：它复用现有首图路径与 SVG 文件，只重写改动的文字块，`--apply` 时也只写有变化的文件。首图构图不再成立（例如项目换了形态），或你就是要换一版插图时，加 `--redraw` 才会重新生成 `hero.svg` / `hero-dark.svg` 并替换图片引用。

`auto` 风格让 CLI 使用 **terminal**，应用和库使用 **blueprint**，技能和资料项目使用 **studio**。也可以用 `--style` 明确选择。

## 仓库声明

Node 项目优先读取 `package.json` 和锁文件；Python 项目读取 `pyproject.toml`。其它项目可由技能阅读仓库证据并整理用途、首次使用步骤和结果。维护者也可以把信息写到目标根目录的 `.stack-readme.toml`；处理 ZIP 或不想改动目标时，可用 `--metadata /path/to/readme.toml` 指定外部声明文件。该文件会替代仓库内声明，链接和命令的相对路径仍从目标仓库根目录查找。

```toml
[readme]
name = "项目名"
summary = "帮助目标读者完成的事"
kind = "cli" # cli | app | library | skill | plugin | docs | project
visual = "report" # readme | search | report | service | automation | transform
visual_labels = ["月度 CSV", "支出报告"]
visual_alt = "月度 CSV 表格变成支出报告和柱状图。"
result = "执行后用户能够观察到的结果"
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
visual_labels = ["Monthly CSV", "Expense report"]
visual_alt = "A monthly CSV table becomes an expense report and bar chart."
result = "The first visible result after running the command."
command_labels = ["Show help"]
link_labels = ["Usage guide"]
```

选择语言时支持简体中文、英语、日语、韩语、俄语，也可用 `--languages zh-CN,en` 指定新建或重写的版本。翻译项目自己的简介、亮点、结果和手写标签；命令始终共用。可用 `link_paths` 指定同一文档的本地译本。缺译文的语言不会出现在导航。

新建或重写时，如果读者需要先看一次用法才知道是否安装，可设置 `readme.usage_example`（Markdown 正文，不含章节标题；翻译用 `locales.<语言>.usage_example`）。它显示在主图和快速开始之间；页首按钮仍直接跳过示例。省略此项就沿用原顺序。`beautify` 保留现有正文，不会插入该段。

若快速开始包含配置、调用示例或非终端操作，使用 `readme.quick_start` 写完整的 Markdown。这会替代自动生成的命令段；附加命令仍可标记 `supporting = true`。多语言用 `locales.<语言>.quick_start` 提供完整译文。

按真实用途选图，例如搜索用 `search`、表格到报告用 `report`、请求到响应用 `service`。`visual_labels` 是图上显示的「输入」和「结果」两个短标签，`visual_alt` 是图片的替代说明。两者都应提供对应译文。仓库已有更有说服力的截图时，声明 `[proof]` 让它替代 SVG 主图：

```toml
[proof]
path = "docs/images/report.png" # 仓库内的 PNG、JPEG 或 WebP，最多 4 MiB
alt = "报告显示各月份的支出总额。"
caption = "用样例流水生成的月度报告。"

[locales.en.proof]
alt = "The report shows total expenses for each month."
caption = "A monthly report generated from the sample transactions."
```

这些字段用于新建与重写。截图按原相对路径复制到预览，写回时引用原图。更多场景见[写作与配图](editorial.md)。

技能和可安装的 Agent 扩展可用 `[agent_install]` 在快速开始顶部加入可复制的安装请求。`host` 仅在安装请求应指定单一宿主时填写，多宿主项目省略，`source` 写真实 HTTPS 项目地址。两项都可省略；没有地址时，引导读者打开项目目录或附 ZIP。识别到根目录 `SKILL.md` 或已声明且存在的 DeepSeek Harness bundle 入口时会自动加入，也可用顶层 `agent_install = false` 关闭。手动步骤继续放在 `readme.quick_start`。

生成的首页先放快捷入口，再用小徽章展示已有的版本和运行环境。徽章都是仓库内的 SVG。许可证优先链接真实文件；只有清单声明时，徽章跳到许可证小节并说明来源。协议类型冲突时不展示缩写。流程图默认关闭，需要时可声明 `readme.flow = true`。

`commands` 只用于显示。README 不附内部核验记录或工具署名。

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

默认使用简体中文和原生 Markdown，不生成徽章或首图。只给输入路径时，预览写入临时目录；原目录不变。`--apply` 只用于目录，不会更改 ZIP。

| 模式 | 行为 |
| --- | --- |
| `auto` | 有非空 Markdown README 时美化；没有正文时新建。 |
| `new` | 生成 Markdown 首页，配图须显式指定。 |
| `beautify` | 保留原正文和图片。工具管理的版本文字可从清单更新；旧版本徽章遇到版本变更时会换成文字。 |
| `rewrite` | 用新正文替换旧正文；配图须显式指定。原有内容不自动迁入，建议先比较预览。 |
| `art` | 只导出 SVG，启用 `readme.flow` 且有可确认的步骤时可加流程图。 |

复杂产品先由 Agent 确定正文结构，写清适用人群、能力、架构、技术栈、仓库构成和试用或接入路径。命令行生成器适合按已确认事实排版或生成初稿。需要自定义章节、Logo 与图文安排时，可以直接编排 Markdown 并引用仓库内资源。改版时对照原文保留仍有效的功能深度、命令和使用边界。成组的界面截图集中成章，品牌首图和架构图放在各自对应的位置。产品首图优先表现一条真实任务场景；模块依赖与分层调用用双主题图表达，不用等宽字符画或长宽表，交付前放大检查容器内边距与走线。布局示例见[写作与配图](editorial.md)。

写公开 SDK 时，先讲一条有结果的业务接入路径，交代宿主、服务依赖及许可，再用源码和部署配置核对请求分支、调用方以及运行边界。已有合适的官方宣传图时优先用它。需要替换宣传图时，先按实际投放尺寸判断是否涉及品牌标志。

### 增量更新

`beautify` 不会删除或改写已有图片文件。想加一张 SVG 首图时用 `--illustrate`；只有想替换工具管理的旧首图时，才用 `--redraw`。手写首图继续保留，可先在预览里看替换候选图。

`--style` 只决定已启用的 SVG 用什么风格，本身不会生成图。`auto` 风格让 CLI 使用 **terminal**，应用和库使用 **blueprint**，技能和资料项目使用 **studio**。

## 仓库声明

Node 项目优先读取 `package.json` 和锁文件；Python 项目读取 `pyproject.toml`；Antigravity 插件会自动读取 `plugin.json`（或 `plugin/plugin.json`）中的展示名、简介、版本、仓库地址，并在本机仓库时只读解析 `.git/config` 中的 `origin` 远端 HTTPS 地址作为 `[agent_install].source` 候选（含凭据、查询串或占位符的远端会自动忽略）。其它项目可由技能阅读仓库证据并整理用途、首次使用步骤和结果。维护者也可以把信息写到目标根目录的 `.stack-readme.toml`；处理 ZIP 或不想改动目标时，可用 `--metadata /path/to/readme.toml` 指定外部声明文件。该文件会替代仓库内声明，链接和命令的相对路径仍从目标仓库根目录查找。

```toml
[readme]
name = "项目名"
summary = "帮助目标读者完成的事"
kind = "cli" # cli | app | library | skill | plugin | docs | project
result = "执行后用户能够观察到的结果"
runtime = "Python 3.11+" # 可选：显式声明语言/运行环境标签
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
command_labels = ["Show help"]
link_labels = ["Usage guide"]
```

选择语言时支持简体中文、英语、日语、韩语、俄语，也可用 `--languages zh-CN,en` 指定新建或重写的版本。翻译项目自己的简介、亮点、结果和手写标签；命令始终共用。可用 `link_paths` 指定同一文档的本地译本。缺译文的语言不会出现在导航。

新建或重写时，如果读者需要先看一次用法才知道是否安装，可设置 `readme.usage_example`（Markdown 正文，不含章节标题；翻译用 `locales.<语言>.usage_example`）。它显示在快速开始前；页首链接仍可直接跳过示例。`beautify` 保留现有正文，不会插入该段。

若快速开始包含配置、调用示例或非终端操作，使用 `readme.quick_start` 写完整的 Markdown。这会替代自动生成的命令段；附加命令仍可标记 `supporting = true`。多语言用 `locales.<语言>.quick_start` 提供完整译文。

宣传首图可直接引用仓库内的摄影、定制插画、成果截图或排版成图。新建或重写时，可用 `[proof]` 声明已准备好的 PNG、JPEG 或 WebP 图片（不超过 4 MiB）。多语言版用 `[locales.<语言>.proof]` 配置该语言的替代文本和图注，可用 `path` 指定独立图片，省略时沿用主语言资产。只换已有首页的图时，在原位置更换相对路径与替代文本即可。渲染器只负责引用本地图片。

**产品型项目先提炼专属场景，再创作首图。** 从源码入口、测试断言、真实示例或界面文案找出一条能代表产品的任务（原始输入 → 关键处理 → 可见结果），同时提炼差异化卖点（如默认零额外调用、离线、本地存储等有证据的事实）。首图只讲这一条任务，把项目名称/主张、真实样例和产品特点组织成一眼能懂的视觉叙事；不要用通用图标、抽象渐变块或换字续填固定分栏。Agent 可调用宿主提供的设计能力创作原创 SVG，或复用真实截图；画面里的消息、标题、文件名、命令与标签必须能在仓库中找到依据，演示数值标注为示意。

创作完成后，用 `[hero_art]` 把浅色/深色两版 SVG 装配进 README（`--illustrate`、`--redraw` 或 `--mode art` 生效）：

```toml
[hero_art]
light = "design/hero-light.svg"   # 仓库内的原创 SVG，带 viewBox，建议 viewBox="0 0 960 460"
dark = "design/hero-dark.svg"    # 与浅色版同构图、同信息，切换深色语义色
alt = "首图：原始消息「…」被命名为「🔍 …｜…」，并标出图标、对象、目标三段式结构。"
```

- 生成器校验 SVG（拒绝脚本、外链与 DOCTYPE），复制到 `assets/stack-readme/hero.svg` 与 `hero-dark.svg`；README 的 `<picture>` 按系统主题切换，`alt` 写入图片替代文本。设计源文件留在仓库，便于下次 `--redraw` 重现。
- 浅色与深色不是简单反色：分别检查 960px 正文宽度与 390px 手机宽度的渲染，确认关键标题、真实样例、内边距、裁切和对比度；暗色画面可保留深色产品窗口，但背景、文字、描边都要适配主题。
- 原创 SVG 要有可记忆的专属构图与视觉风格（例如围绕产品核心动词设计主视觉、用产品语义配色和字标、把真实界面切片放进画面），并给文字留出呼吸空间；不要把下面的 `[hero_scene]` 分栏直接当成最终设计交付。

没有条件绘图时，可用 `[hero_scene]` 把真实输入输出填进内置场景生成浅/深两版 SVG 草稿（`--illustrate`/`--redraw` 或 `--mode art`）；它仍属于内置排版，适合首轮结构验证或无绘图能力的兜底，不应作为产品型项目的最终首图：

```toml
[hero_scene]
eyebrow = "OPENCODE V2 PLUGIN"            # 项目类别或短标识
title = "会话自动命名"                    # 一句话说明产品做什么
subtitle = "本地零额外调用 / 自定义大模型，桌面与终端统一"
input_label = "用户消息"                  # 真实输入标签
input_text = "排查登录接口 500 错误，重点看鉴权中间件"
output_label = "会话标题"                 # 真实结果标签
output_text = "🔍 登录接口 500｜鉴权中间件排查"
chips = ["本地：0 次额外调用", "自定义模型：URL / 模型 ID / 思考强度", "桌面 + 终端"]
```

- 所有字段必须能在仓库源码、README 示例、测试或已确认说明中找到依据：`input_text` / `output_text` 用真实样例，`chips` 只放已核实的能力，不写想象指标。
- `title` 建议 ≤ 18 字、`subtitle` 一行能读完；`input_text` 与 `output_text` 用实际会出现的命令、文件名、标题或结果；`chips` 2–4 条短语。
- 未配置 `[hero_art]` 时生成器输出 960px 宽的浅色/深色 SVG 结构化草稿（左侧主张 + 右侧「输入 → 结果」窗口），并替换通用模板；两者都未配置才回退到固定抽象模板并告警。配置 `[hero_scene]` 后普通 `rewrite --illustrate` 即会使用它，无需额外开关。新增截图或创作宣传图的工具由宿主按需求选择。

内置 SVG 可用 `--illustrate` 启用。新建与重写时可选 `readme.visual` 场景（`accelerate`、`readme`、`search`、`report`、`service`、`automation`、`transform`、`compare`）；用 `visual_before` / `visual_after` 可补充前后对照信息。快速开始确实需要交代顺序时，可用 `readme.flow_steps`（支持 `"步骤标题 | 具体动作或可观察结果"`）或 `readme.flow = true` 生成正文流程图。

```toml
[proof]
path = "docs/images/report.png" # 仓库内的 PNG、JPEG 或 WebP，最多 4 MiB
alt = "报告显示各月份的支出总额。"
caption = "用样例流水生成的月度报告。"

[locales.en.proof]
alt = "The report shows total expenses for each month."
caption = "A monthly report generated from the sample transactions."
```

这些字段用于新建与重写。图片按原相对路径复制到预览，写回时引用原图。图注只在有助于理解时添加。更多场景见[写作与配图](editorial.md)。

技能和可安装的 Agent 扩展可用 `[agent_install]` 在快速开始顶部加入可复制的安装请求。`host` 仅在安装请求应指定单一宿主时填写，多宿主项目省略，`source` 写真实 HTTPS 项目地址（未填时会自动回退到插件清单的 `repository` 或只读探测到的本地 `.git/config` `origin` 地址）。两项都可省略；没有地址时，引导读者打开项目目录或附 ZIP。识别到根目录 `SKILL.md`、Antigravity `plugin.json` 或已声明且存在的 DeepSeek Harness bundle 入口时会自动加入，也可用顶层 `agent_install = false` 关闭。手动步骤继续放在 `readme.quick_start`。

页眉默认居中展示标题、简介、导航、语言切换，以及版本、运行环境（`readme.runtime` 或自动识别的 `Node.js`/`Python`）和许可证的 Shields.io 标签徽章（不生成本地小 SVG 徽章文件）。许可证优先链接真实文件；只有清单声明时，链接到许可证小节并说明来源。协议类型冲突时不展示缩写。

`commands` 只用于显示。README 不附内部核验记录或工具署名。

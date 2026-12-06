<!-- stack-readme:masthead -->
<div align="center">

<h1>Stack README</h1>

<p><strong>把仓库或 ZIP 写成读者能照着上手的 README。适用于 Claude Code、Codex、Cursor、GitHub Copilot、Gemini CLI、OpenCode、Qwen Code、Qoder、TRAE 等支持 Agent Skills 的开发环境。</strong></p>

<p><a href="#quick-start"><strong>快速开始</strong></a> &nbsp;·&nbsp; <a href="docs/agents.md"><strong>Agent 兼容列表</strong></a></p>

<!-- stack-readme:metadata -->
<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/%E8%AE%B8%E5%8F%AF%E8%AF%81-MIT-eab308?style=flat-square" alt="许可证 · MIT"></a>
  <img src="https://img.shields.io/badge/Python-%3E%3D3.11-3776ab?style=flat-square" alt="Python &gt;=3.11">
  <img src="https://img.shields.io/badge/%E7%89%88%E6%9C%AC-0.7.1-16a34a?style=flat-square" alt="版本 · 0.7.1">
</p>

<p><strong>简体中文</strong> &nbsp;·&nbsp; <a href="README.en.md" hreflang="en">English</a></p>

</div>
<!-- stack-readme:masthead:end -->

<!-- stack-readme:hero:start -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/stack-readme/hero-dark.svg">
    <img width="960" src="assets/stack-readme/hero.svg" alt="仓库中的文件整理成带插图和快速开始的 GitHub README。">
  </picture>
</p>
<!-- stack-readme:hero:end -->

## 使用示例

例如，你要分享一个本地图片转换工具。把仓库交给技能，并指出项目里的样例图。读者在首页就能看到：拿哪张图作输入、运行哪条命令、转换结果在哪里。如果仓库没给出输出位置，README 不会替它编一个。

<a name="quick-start"></a>

## 快速开始

### 让 Agent 安装（推荐）

把下面这段话发给你的 Agent。

```text
请帮我安装这个项目：Stack README。
https://github.com/hzaeonai/stack-readme
先核对安装说明和我当前的环境，保留已有配置。安装后验证是否可用，告诉我在哪里打开或怎么调用。
```

### 手动安装与使用

运行生成器需要本地 Python 3.11+。安装完整技能目录，保留 `scripts/`。请按自己使用的客户端查看[完整 Agent 名单与安装目录](docs/agents.md)，其中包含 Qoder CN、TRAE CN 及本机 DeepSeek Harness 配置。若已安装，直接在业务仓库发送：

```text
请使用 stack-readme 给这个项目写 GitHub README。先给预览：说清它解决什么问题，用一个例子教我上手。
```

已有 README？可以保留正文与图片，按需要更新版本或另做配图。生成不需要额外的模型 API 或网络服务。

**你会得到** · 拿到可检查的 Markdown 预览。确认后，让当前 Agent 写回目标仓库。

## 使用指南

[Agent 兼容列表](docs/agents.md) · [使用指南](docs/usage.md)

<a name="license"></a>

## 许可证

[MIT](LICENSE)

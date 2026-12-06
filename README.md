<!-- stack-readme:masthead -->
<div align="center">
<h1>Stack README</h1>
<p><strong>把仓库或 ZIP 变成一份读者看得懂、能照着上手的 GitHub README。</strong></p>
<p>
  <a href="#quick-start"><img height="32" width="95" src="assets/stack-readme/zh-CN-start.svg" alt="快速开始"></a>
  <a href="docs/usage.md"><img height="32" width="95" src="assets/stack-readme/zh-CN-docs.svg" alt="使用指南"></a>
</p>
<p>
  <a href="LICENSE"><img height="20" width="85" src="assets/stack-readme/zh-CN-license.svg" alt="许可证 · MIT"></a>
  <img height="20" width="110" src="assets/stack-readme/zh-CN-runtime.svg" alt="Python · &gt;=3.11">
  <img height="20" width="79" src="assets/stack-readme/zh-CN-version.svg" alt="版本 · 0.5.0">
</p>
<p><strong>简体中文</strong> &nbsp;·&nbsp; <a href="README.en.md" hreflang="en">English</a></p>
</div>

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
请帮我安装这个项目到 Codex：Stack README。
https://github.com/hzaeonai/stack-readme
先核对安装说明和我当前的环境，保留已有配置。安装后验证是否可用，告诉我在哪里打开或怎么调用。
```

### 手动安装与使用

需要 Git 和 Python 3.11+。也可以手动把技能装到 Codex：

```sh
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/hzaeonai/stack-readme.git "$HOME/.agents/skills/stack-readme"
```

### 生成第一份 README

在 Codex 打开目标仓库，或附上仓库 ZIP，发送：

```text
$stack-readme 给这个项目写一份 GitHub README。
说明它解决什么问题，用一个真实例子教我上手，配一张能看懂用途的图。
先给我预览。
```

已有 README？也可以只刷新首图和导航，保留正文。生成不需要额外的模型 API 或网络服务。

**你会得到** · 拿到可检查的 README 和配图。满意后，让 Codex 把它们写回目标仓库。

<a name="license"></a>

## 许可证

[MIT](LICENSE)

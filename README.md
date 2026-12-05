<!-- stack-readme:masthead -->
<div align="center">
<h1>Stack README</h1>
<p><strong>给你的仓库写一份好看、好上手的 GitHub README。</strong></p>
<p>
  <a href="#quick-start"><img height="28" width="72" src="assets/stack-readme/zh-CN-start.svg" alt="快速开始"></a>
  <a href="docs/usage.md"><img height="28" width="72" src="assets/stack-readme/zh-CN-docs.svg" alt="使用指南"></a>
  <a href="LICENSE"><img height="28" width="111" src="assets/stack-readme/zh-CN-license.svg" alt="许可证 · MIT"></a>
</p>
<p>
  <img height="20" width="110" src="assets/stack-readme/zh-CN-runtime.svg" alt="Python · &gt;=3.11">
  <img height="20" width="79" src="assets/stack-readme/zh-CN-version.svg" alt="版本 · 0.2.0">
</p>
<p><strong>简体中文</strong> &nbsp;·&nbsp; <a href="README.en.md" hreflang="en">English</a></p>
</div>

<!-- stack-readme:hero:start -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/stack-readme/hero-dark.svg">
    <img width="960" src="assets/stack-readme/hero.svg" alt="项目插图">
  </picture>
</p>
<!-- stack-readme:hero:end -->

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

**1. 安装到 Codex** · 需要 Git 和 Python 3.11+。当前仓库为私有，克隆前请登录有访问权限的 GitHub 账号。

```sh
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/hzaeonai/stack-readme.git "$HOME/.agents/skills/stack-readme"
```

**2. 打开目标仓库** · 在 Codex 中打开要处理的仓库，或在聊天中附上仓库 ZIP。发送：

```text
$stack-readme 为这个仓库起草一份新的 GitHub README。讲清楚它做什么、怎么开始，配一张符合用途的 SVG，只给预览。
```

**你会得到** · README 和配套 SVG 的预览。确认后，可以让 Codex 写回本地仓库。

## 亮点

- 让读者先看懂仓库做什么，再按实际入口启动应用、调用库或安装技能。
- 用贴合项目用途的 SVG 解释输入和结果，支持明暗主题。
- 支持语言切换、快捷入口和真实的许可证链接。生成无需接入额外模型或在线服务。

<a name="license"></a>

## 许可证

[MIT](LICENSE)

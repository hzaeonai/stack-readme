<!-- stack-readme:masthead -->
<div align="center">
<h1>Stack README</h1>
<p><strong>从仓库或 ZIP 生成 GitHub README。</strong></p>
<p>
  <a href="#quick-start"><img height="28" width="72" src="assets/stack-readme/zh-CN-start.svg" alt="快速开始"></a>
  <a href="docs/usage.md"><img height="28" width="72" src="assets/stack-readme/zh-CN-docs.svg" alt="使用指南"></a>
</p>
<p>
  <img height="20" width="110" src="assets/stack-readme/zh-CN-runtime.svg" alt="Python · &gt;=3.11">
  <img height="20" width="79" src="assets/stack-readme/zh-CN-version.svg" alt="版本 · 0.1.0">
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

## 亮点

- 从头生成 README，也能保留旧正文，只更新首页。
- 让读者快速找到启动命令、切换语言、查看许可证。
- 配轻量 SVG，适配明暗主题，生成全程离线。

<a name="quick-start"></a>

## 快速开始

在仓库根目录运行。

```sh
python3 scripts/readme.py /path/to/your-repo.zip
```

**你会得到** · 打开终端显示的预览目录，里面有 README 和配套 SVG。

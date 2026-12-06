<!-- stack-readme:masthead -->
<div align="center">

<h1>Stack README</h1>

<p><strong>Turn a repository or ZIP into a README readers can follow. For Agent Skills clients including Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI, OpenCode, Qwen Code, Qoder and TRAE.</strong></p>

<p><a href="#quick-start"><strong>Quick start</strong></a> &nbsp;·&nbsp; <a href="docs/agents.en.md"><strong>Agent compatibility</strong></a></p>

<!-- stack-readme:metadata -->
<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-eab308?style=flat-square" alt="License · MIT"></a>
  <img src="https://img.shields.io/badge/Python-%3E%3D3.11-3776ab?style=flat-square" alt="Python &gt;=3.11">
  <img src="https://img.shields.io/badge/Version-0.7.1-16a34a?style=flat-square" alt="Version · 0.7.1">
</p>

<p><a href="README.md" hreflang="zh-CN">简体中文</a> &nbsp;·&nbsp; <strong>English</strong></p>

</div>
<!-- stack-readme:masthead:end -->

<!-- stack-readme:hero:start -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/stack-readme/en-hero-dark.svg">
    <img width="960" src="assets/stack-readme/en-hero.svg" alt="Repository files become a GitHub README with an illustration and a quick start.">
  </picture>
</p>
<!-- stack-readme:hero:end -->

## Usage example

Suppose you want to share a local image converter. Give the skill the repository and point it to a sample image. A reader can then see which image to start with, which command to run, and where to find the converted file. If the repository does not establish the output location, the README should not invent one.

<a name="quick-start"></a>

## Quick start

### Ask your agent to install it (recommended)

Send this to your agent:

```text
Please install this project: Stack README.
https://github.com/hzaeonai/stack-readme
Check the installation instructions against my setup and preserve my existing settings. Verify it works and show me how to open or invoke it.
```

### Manual installation and usage

The renderer needs local Python 3.11+. Install the whole skill directory, including `scripts/`. See the [full agent list and installation paths](docs/agents.en.md), including Qoder CN, TRAE CN and the local DeepSeek Harness setup. Once installed, open your project in your agent and ask:

```text
Use stack-readme to write a GitHub README for this project. Show me a preview explaining what it solves and one example I can try.
```

Already have a README? You can keep its text and images, update the version, or request new artwork. Generation needs no extra model API or online service.

**What you get** · You'll get a Markdown preview to review. When you're happy with it, ask your agent to apply it to the target repository.

## Documentation

[Agent compatibility](docs/agents.en.md) · [Usage guide](docs/usage.en.md)

<a name="license"></a>

## License

[MIT](LICENSE)

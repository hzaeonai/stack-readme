<!-- stack-readme:masthead -->
<div align="center">
<h1>Stack README</h1>
<p><strong>Give your project a GitHub README that looks good and gets readers started.</strong></p>
<p>
  <a href="#quick-start"><img height="28" width="110" src="assets/stack-readme/en-start.svg" alt="Quick start"></a>
  <a href="docs/usage.en.md"><img height="28" width="132" src="assets/stack-readme/en-docs.svg" alt="Documentation"></a>
  <a href="LICENSE"><img height="28" width="132" src="assets/stack-readme/en-license.svg" alt="License · MIT"></a>
</p>
<p>
  <img height="20" width="110" src="assets/stack-readme/en-runtime.svg" alt="Python · &gt;=3.11">
  <img height="20" width="104" src="assets/stack-readme/en-version.svg" alt="Version · 0.2.0">
</p>
<p><a href="README.md" hreflang="zh-CN">简体中文</a> &nbsp;·&nbsp; <strong>English</strong></p>
</div>

<!-- stack-readme:hero:start -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/stack-readme/hero-dark.svg">
    <img width="960" src="assets/stack-readme/hero.svg" alt="Project illustration">
  </picture>
</p>
<!-- stack-readme:hero:end -->

<a name="quick-start"></a>

## Quick start

### Ask your agent to install it (recommended)

Send this to your agent:

```text
Please install this project in Codex: Stack README.
https://github.com/hzaeonai/stack-readme
Check the installation instructions against my setup and preserve my existing settings. Verify it works and show me how to open or invoke it.
```

### Manual installation and usage

**1. Install in Codex** · Requires Git and Python 3.11+. This is a private repository; authenticate with a GitHub account that has access before cloning.

```sh
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/hzaeonai/stack-readme.git "$HOME/.agents/skills/stack-readme"
```

**2. Open your project** · Open the target repository in Codex, or attach its ZIP to the chat. Then ask:

```text
$stack-readme Draft a new GitHub README for this repository. Explain what it does and how to get started, add a relevant SVG, and show me a preview only.
```

**What you get** · A preview of the README and its SVGs. Ask Codex to apply it when you're happy with the result.

## Highlights

- Explain what the project does and show how to launch the app, call the library, or install the skill.
- Illustrate the project's input and result with SVGs for light and dark themes.
- Add language links, shortcuts, and the project's actual license. Generation needs no extra model or online service.

<a name="license"></a>

## License

[MIT](LICENSE)

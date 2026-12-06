<!-- stack-readme:masthead -->
<div align="center">
<h1>Stack README</h1>
<p><strong>Turn a repository or ZIP into a GitHub README that helps readers understand the project and get started.</strong></p>
<p>
  <a href="#quick-start"><img height="32" width="128" src="assets/stack-readme/en-start.svg" alt="Quick start"></a>
  <a href="docs/usage.en.md"><img height="32" width="128" src="assets/stack-readme/en-docs.svg" alt="Usage guide"></a>
</p>
<p>
  <a href="LICENSE"><img height="20" width="99" src="assets/stack-readme/en-license.svg" alt="License · MIT"></a>
  <img height="20" width="110" src="assets/stack-readme/en-runtime.svg" alt="Python · &gt;=3.11">
  <img height="20" width="104" src="assets/stack-readme/en-version.svg" alt="Version · 0.5.0">
</p>
<p><a href="README.md" hreflang="zh-CN">简体中文</a> &nbsp;·&nbsp; <strong>English</strong></p>
</div>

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
Please install this project in Codex: Stack README.
https://github.com/hzaeonai/stack-readme
Check the installation instructions against my setup and preserve my existing settings. Verify it works and show me how to open or invoke it.
```

### Manual installation and usage

You can also install the skill yourself. You'll need Git and Python 3.11+:

```sh
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/hzaeonai/stack-readme.git "$HOME/.agents/skills/stack-readme"
```

### Write your first README

Open the target repository in Codex or attach a ZIP, then ask:

```text
$stack-readme Write a GitHub README for this project.
Explain what problem it solves, show me one real example, and illustrate what I get.
Show me a preview first.
```

Already have a README? You can update the cover and navigation while keeping the existing text. Generation needs no extra model API or online service.

**What you get** · You'll get a README and its artwork to review. When you're happy with the preview, ask Codex to apply it to the target repository.

<a name="license"></a>

## License

[MIT](LICENSE)

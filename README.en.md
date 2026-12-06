<!-- stack-readme:masthead -->
# Stack README

Turn a repository or ZIP into a README readers can follow. For Agent Skills clients including Claude Code, Codex, Cursor, GitHub Copilot, Gemini CLI, OpenCode, Qwen Code, Qoder and TRAE.

[Quick start](#quick-start) · [Agent compatibility](docs/agents.en.md)

<!-- stack-readme:metadata -->
Version · 0.7.0 · [License MIT](LICENSE) · Python &gt;=3.11

[简体中文](README.md) · **English**

<!-- stack-readme:masthead:end -->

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

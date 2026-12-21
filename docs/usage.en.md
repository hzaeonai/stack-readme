# Using Stack README

For client directories see [agent compatibility](agents.en.md). For everyday use, see [Install and use the skill](../README.en.md#quick-start). For scripting or batch work, run the generator directly with Python 3.11+. It works offline and does not run the target repository's code.

```sh
python3 scripts/readme.py /path/to/repo.zip
```

Open the preview directory printed in your terminal. A local repository folder works too. New pages and rewrites use Markdown by default, without badges or illustrations. `beautify` preserves existing text and images, and can refresh the version in a generated header. Use `--illustrate` for a new SVG cover, `--redraw` to replace a managed cover, `--mode rewrite` for a fresh page, or `--mode art` for SVGs only. Add `--apply` to write to a local folder when you're ready.

For a multi-component product, have your agent plan and write the main page around the audience, capabilities, architecture, stack, repository layout, and first complete task. Use the CLI for structured drafts and reference repository artwork directly when laying out the page in Markdown. When revising an existing README, carry forward useful product details, commands, and operating limits after checking them against the repository. Group multiple interface screenshots in a dedicated section. Keep the brand artwork in the opening and the architecture diagram with the system explanation. Product banners should show one real task scene; express module dependencies and layered calls as light/dark diagrams instead of ASCII art or wide tables, and inspect rendered container padding and connector routes at zoom before delivery. See the [editorial guide](editorial.md) for examples.

For a public SDK, open with a complete integration scenario and its outcome. Name the host, service dependencies and license boundaries. Check branches, request ownership and process boundaries against source and deployment configuration. Use suitable official campaign art when available. Review artwork and the logo at their intended sizes before changing either.

Set a short project description with `--summary`. The optional `.stack-readme.toml` file can also declare features, verified commands, docs links, and translations. Editions can use `zh-CN`, `en`, `ja`, `ko`, or `ru`; the generator only makes editions for which the project provides the required copy.

Use `--metadata /path/to/readme.toml` to supply those facts without editing the target repository. Set `readme.quick_start` to Markdown for a walkthrough with configuration or examples, and `locales.<language>.quick_start` for its translations. To opt into a specific SVG cover for a new page or rewrite, set `readme.visual` to `readme`, `search`, `report`, `service`, `automation`, or `transform`. Set `readme.flow_steps` to 2–3 concise step strings (translated via `locales.<language>.flow_steps`) to render light/dark flow diagrams alongside `readme.quick_start`, or enable `readme.flow = true` for a light/dark diagram of confirmed quick-start commands. `--style` selects the appearance of requested artwork and does not enable it.

Use `readme.visual_labels` when input and result labels help an SVG illustration, and `readme.visual_alt` for accessible image text. For a product banner or other artwork, reference the finished repository asset directly. When creating or rewriting a page, `[proof]` accepts the repository-relative `path` to a PNG, JPEG, or WebP (up to 4 MiB), `alt`, and an optional `caption`. Use `[locales.<language>.proof]` to translate the alt text and caption. Its optional `path` selects artwork for that edition. Built-in SVG scenes and body flow diagrams are available when they suit the project.

For new or rewritten pages, set `readme.usage_example` to a Markdown example (without a section heading) when readers need to see a result before deciding to install. Translate it in `locales.<language>.usage_example`. It appears before Quick start; the header shortcut still jumps straight to the instructions. Omit it to keep the usual order. `beautify` preserves the existing body.

For installable agent extensions, add an `[agent_install]` table with an optional `host` (omit it for multi-agent projects) and a real HTTPS `source` (or omit `source` to fall back to `plugin.json`'s `repository` or a read-only `origin` remote in `.git/config`, ignoring URLs with credentials or placeholders). Without a URL, readers are asked to open the project folder or attach a ZIP. Root skills, Antigravity `plugin.json` / `plugin/plugin.json` plugins, and confirmed DeepSeek Harness bundles get an install prompt automatically. Keep manual steps in `readme.quick_start`.

The generated header centers the title, summary, navigation links, language switchers, and native-style Shields.io badges for license, runtime (`readme.runtime` or detected `Node.js`/`Python`), and version (without writing local badge SVG files). The license link points to the license file, or to a section identifying the manifest declaration when no separate file exists.

[README](../README.en.md) · [中文使用指南](usage.md)

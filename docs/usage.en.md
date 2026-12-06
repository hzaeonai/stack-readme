# Using Stack README

For client directories see [agent compatibility](agents.en.md). For everyday use, see [Install and use the skill](../README.en.md#quick-start). For scripting or batch work, run the generator directly with Python 3.11+. It works offline and does not run the target repository's code.

```sh
python3 scripts/readme.py /path/to/repo.zip
```

Open the preview directory printed in your terminal. A local repository folder works too. Existing README text is preserved by default, and an existing hero image is reused as-is: `beautify` only rewrites the text it must change (a version bump rewrites the badge file in place) and writes nothing when the page is already current. Add `--redraw` when the illustration no longer fits the project, or choose `--mode rewrite` for a fresh front page or `--mode art` for SVGs only. Add `--apply` to write to a local folder when you're ready.

Set a short project description with `--summary`. The optional `.stack-readme.toml` file can also declare features, verified commands, docs links, and translations. Editions can use `zh-CN`, `en`, `ja`, `ko`, or `ru`; the generator only makes editions for which the project provides the required copy.

Use `--metadata /path/to/readme.toml` to supply those facts without editing the target repository. Set `readme.quick_start` to Markdown for a walkthrough with configuration or examples, and `locales.<language>.quick_start` for its translations. Set `readme.visual` when a scene fits the project's purpose: `readme`, `search`, `report`, `service`, `automation`, or `transform`. Otherwise keep the illustration based on the project type.

Use `readme.visual_labels` for two short labels naming the input and result, and `readme.visual_alt` for accessible image text. Translate both fields for each edition. To use an existing screenshot as the main image instead, add `[proof]` with the repository-relative `path` to a PNG, JPEG, or WebP (up to 4 MiB), `alt`, and an optional `caption`. Use `[locales.<language>.proof]` to translate the alt text and caption. The preview includes the original screenshot.

For new or rewritten pages, set `readme.usage_example` to a Markdown example (without a section heading) when readers need to see a result before deciding to install. Translate it in `locales.<language>.usage_example`. It appears before Quick start; the header shortcut still jumps straight to the instructions. Omit it to keep the usual order. `beautify` preserves the existing body.

For installable agent extensions, add an `[agent_install]` table with an optional `host` (omit it for multi-agent projects) and a real HTTPS `source`. Without a URL, readers are asked to open the project folder or attach a ZIP. Root skills and confirmed DeepSeek Harness bundles get an install prompt automatically. Keep manual steps in `readme.quick_start`.

The generated header uses local SVG badges for shortcuts, version, and runtime. A license badge links directly to the license file, or to a section identifying the manifest declaration when no separate file exists.

[README](../README.en.md) · [中文使用指南](usage.md)

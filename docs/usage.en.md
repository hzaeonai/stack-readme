# Using Stack README

For everyday use, see [Install and use the skill](../README.en.md#quick-start). For scripting or batch work, run the generator directly with Python 3.11+. It works offline and does not run the target repository's code.

```sh
python3 scripts/readme.py /path/to/repo.zip
```

Open the preview directory printed in your terminal. A local repository folder works too. Existing README text is preserved by default; choose `--mode rewrite` for a fresh front page or `--mode art` for SVGs only. Add `--apply` to write to a local folder when you're ready.

Set a short project description with `--summary`. The optional `.stack-readme.toml` file can also declare features, verified commands, docs links, and translations. Editions can use `zh-CN`, `en`, `ja`, `ko`, or `ru`; the generator only makes editions for which the project provides the required copy.

Use `--metadata /path/to/readme.toml` to supply those facts without editing the target repository. Set `readme.quick_start` to Markdown for a walkthrough with configuration or examples, and `locales.<language>.quick_start` for its translations. Set `readme.visual` when a scene fits the project's purpose: `readme`, `search`, `report`, `service`, `automation`, or `transform`. Otherwise keep the illustration based on the project type.

The generated header uses local SVG badges for shortcuts, version, and runtime. A license badge links directly to the repository's license file when one exists.

[README](../README.en.md) · [中文使用指南](usage.md)

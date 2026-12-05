# Using Stack README

Run with Python 3.11 or newer. The generator works offline and does not run the repository's code.

```sh
python3 scripts/readme.py /path/to/repo.zip
```

Open the preview directory printed in your terminal. A local repository folder works too. Existing README text is preserved by default; choose `--mode rewrite` for a fresh front page or `--mode art` for SVGs only. Add `--apply` to write to a local folder when you're ready.

Set a short project description with `--summary`. The optional `.stack-readme.toml` file can also declare features, verified commands, docs links, and translations. Editions can use `zh-CN`, `en`, `ja`, `ko`, or `ru`; the generator only makes editions for which the project provides the required copy.

The generated header uses local SVG badges for shortcuts, version, and runtime. A license badge links directly to the repository's license file when one exists.

[README](../README.en.md) · [中文使用指南](usage.md)

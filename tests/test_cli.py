from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "readme.py"
HERO = Path("assets/stack-readme/hero.svg")
FLOW = Path("assets/stack-readme/quick-start.svg")


class ReadmeWorkflow(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.workspace = Path(directory.name)
        self.source = self.workspace / "repo"
        self.source.mkdir()

    def run_cli(self, *args, source=None, succeeds=True):
        call = subprocess.run(
            [sys.executable, str(CLI), str(source or self.source), *args],
            text=True, capture_output=True, check=False, cwd=self.workspace,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, timeout=8,
        )
        self.assertEqual(call.returncode, 0 if succeeds else 2, call.stdout + call.stderr)
        return call

    def put(self, name, value=""):
        path = self.source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8")

    def node_project(self):
        self.put("package.json", json.dumps({
            "name": "sample & search",
            "description": "在本地筛选文档。",
            "engines": {"node": ">=20"},
            "packageManager": "pnpm@9.0.0",
            "scripts": {"dev": "node never-run.js", "test": "echo 'no test specified' && exit 1"},
        }))
        self.put("pnpm-lock.yaml")
        self.put("never-run.js", "throw new Error('README generation must not execute project code');")

    def test_default_new_readme_has_verified_commands_and_no_svg(self):
        self.node_project()
        out = self.workspace / "preview"
        result = self.run_cli("--output", str(out))
        readme = (out / "README.md").read_text()
        self.assertIn("pnpm install --frozen-lockfile", readme)
        self.assertIn("pnpm run dev", readme)
        self.assertNotIn("## 使用示例", readme)
        self.assertNotIn("让 Agent 安装", readme)
        self.assertIn("Node.js &gt;=20", readme)
        self.assertNotIn("pnpm run test", readme)
        self.assertNotIn("package.json#scripts", readme)
        self.assertNotIn("localhost", readme)
        self.assertFalse((self.source / "README.md").exists())
        self.assertIn("未运行目标项目", result.stdout)
        self.assertIn("<h1>sample &amp; search</h1>", readme)
        self.assertIn('<div align="center">', readme)
        self.assertIn("https://img.shields.io/badge/Node.js-", readme)
        self.assertEqual({p.name for p in out.iterdir()}, {"README.md"})

    def test_cover_and_flow_are_independent_opt_ins(self):
        self.node_project()
        out = self.workspace / "cover"
        self.run_cli("--illustrate", "--output", str(out))
        svg = ET.parse(out / HERO).getroot()
        self.assertEqual(svg.get("viewBox"), "0 0 960 234")
        self.assertTrue((out / HERO.with_name("hero-dark.svg")).exists())
        self.assertEqual({p.name for p in (out / HERO.parent).iterdir()}, {"hero.svg", "hero-dark.svg"})
        self.put(".stack-readme.toml", "[readme]\nflow = true\n")
        out = self.workspace / "flow"
        self.run_cli("--output", str(out))
        self.assertEqual({p.name for p in (out / HERO.parent).iterdir()}, {"quick-start.svg", "quick-start-dark.svg"})
        self.assertEqual(ET.parse(out / FLOW).getroot().find("{*}desc").text, "安装依赖 → 运行项目")
        self.assertEqual(ET.parse(out / FLOW.with_name("quick-start-dark.svg")).getroot().find("{*}desc").text, "安装依赖 → 运行项目")

    def test_conflicting_package_managers_do_not_invent_quick_start(self):
        self.node_project()
        self.put("package-lock.json")
        out = self.workspace / "preview"
        result = self.run_cli("--output", str(out))
        readme = (out / "README.md").read_text()
        self.assertIn("锁文件有冲突", result.stdout)
        self.assertNotIn("快速开始", readme)
        self.assertNotIn("pnpm run", readme)
        self.assertFalse((out / FLOW).exists())

    def test_declared_node_script_with_deleted_entry_is_not_published(self):
        self.node_project()
        (self.source / "never-run.js").unlink()
        out = self.workspace / "preview"
        result = self.run_cli("--output", str(out))
        self.assertIn("直接引用的入口文件不存在", result.stdout)
        self.assertNotIn("pnpm run dev", (out / "README.md").read_text())

    def test_python_install_does_not_invent_application_invocation(self):
        self.put("pyproject.toml", """
[project]
name = "small-lib"
description = "读取索引。"
requires-python = ">=3.11"
[project.scripts]
scan = "small_lib:main"
[build-system]
build-backend = "setuptools.build_meta"
""")
        out = self.workspace / "preview"
        result = self.run_cli("--output", str(out))
        readme = (out / "README.md").read_text()
        self.assertIn("python -m pip install .", readme)
        self.assertNotIn("\nscan", readme)
        self.assertIn("只确认了 Python 安装入口", result.stdout)
        self.assertFalse((out / FLOW).exists())

    def test_external_evidence_documents_a_non_node_application_and_illustrates_its_purpose(self):
        self.put("go.mod", "module example.com/csv-report\n\ngo 1.23\n")
        self.put("main.go", "package main\nfunc main() { panic(\"must not be executed\") }\n")
        self.put("examples/sample.csv", "month,total\nJanuary,42\n")
        self.put("docs/example.md", "# Report example\n")
        metadata = self.workspace / "facts.toml"
        metadata.write_text("""
[readme]
name = "CSV Report"
summary = "把 CSV 流水变成图表报告。"
kind = "app"
visual = "report"
result = "output.html 包含月度总额。"
quick_start = '''
从仓库根目录运行：

```sh
go run . examples/sample.csv > output.html
```

[查看示例](docs/example.md)
'''
""")
        out = self.workspace / "preview"
        call = self.run_cli("--metadata", str(metadata), "--output", str(out))
        document = (out / "README.md").read_text()
        self.assertIn('href="#quick-start"', document)
        self.assertIn("go run . examples/sample.csv > output.html", document)
        self.assertIn("[查看示例](docs/example.md)", document)
        self.assertIn("output.html 包含月度总额。", document)
        self.assertNotIn("$stack-readme", document)
        self.assertNotIn("链接不存在", call.stdout)
        self.assertFalse((self.source / "output.html").exists())
        self.assertFalse((self.source / ".stack-readme.toml").exists())
        light = (out / HERO).read_bytes()
        dark = (out / HERO.with_name("hero-dark.svg")).read_bytes()
        for data in (light, dark):
            self.assertEqual(ET.fromstring(data).find("{*}title").text, "Data to report")
        generic = self.workspace / "generic"
        self.run_cli("--output", str(generic))
        self.assertNotIn("go run", (generic / "README.md").read_text())
        self.assertFalse((generic / HERO).exists())

    def test_library_example_can_include_code_without_inventing_a_start_command(self):
        self.put("pyproject.toml", '[project]\nname = "small-lib"\nrequires-python = ">=3.11"\n')
        self.put("small_lib.py", 'def normalize(value):\n    return value.strip()\n')
        self.put(".stack-readme.toml", """
[readme]
summary = "清理字段首尾空白。"
quick_start = '''
```python
from small_lib import normalize
assert normalize(" input ") == "input"
```
'''
languages = ["en"]
[locales.en]
summary = "Trim whitespace around fields."
""")
        out = self.workspace / "preview"
        self.run_cli("--output", str(out))
        document = (out / "README.md").read_text()
        self.assertIn("from small_lib import normalize", document)
        self.assertNotIn("运行项目", document)
        self.assertFalse((out / "README.en.md").exists())

    def test_custom_commands_use_validated_working_directory_and_entrypoint(self):
        self.put("tools/hello.py", "raise RuntimeError('never execute on upload')\n")
        self.put("docs/main.md", "# Docs")
        self.put(".stack-readme.toml", """
[readme]
name = "Offline"
summary = "生成本地报告。"
result = "命令执行后显示结果。"
[[commands]]
label = "查看帮助"
argv = ["python3", "hello.py", "--help"]
cwd = "tools"
[[links]]
label = "文档"
path = "docs/main.md"
""")
        out = self.workspace / "preview"
        self.run_cli("--output", str(out))
        readme = (out / "README.md").read_text()
        self.assertIn("cd tools && python3 hello.py --help", readme)
        self.assertIn("命令执行后显示结果。", readme)
        self.assertIn('href="docs/main.md"', readme)
        self.assertNotIn(".stack-readme.toml", readme)
        (self.source / "tools/hello.py").unlink()
        call = self.run_cli("--output", str(self.workspace / "broken"), succeeds=False)
        self.assertIn("入口文件不存在", call.stderr)

    def test_wrapped_zip_reads_metadata_without_extracting_or_editing(self):
        archive = self.workspace / "upload.zip"
        with zipfile.ZipFile(archive, "w") as file:
            file.writestr("some-branch/package.json", '{"name":"packaged","description":"只读样例","scripts":{"start":"node app"}}')
            file.writestr("some-branch/package-lock.json", "{}")
            file.writestr("some-branch/.env", "TEST_MARKER=keep-private")
        original = archive.read_bytes()
        out = self.workspace / "preview"
        self.run_cli("--output", str(out), source=archive)
        readme = (out / "README.md").read_text()
        self.assertIn("npm run start", readme)
        self.assertNotIn("keep-private", readme)
        self.assertFalse((self.workspace / "some-branch").exists())
        self.run_cli("--apply", source=archive, succeeds=False)
        self.assertEqual(original, archive.read_bytes())

    def test_screenshot_is_the_cover_for_directory_and_zip_and_is_not_rewritten(self):
        screenshot = "docs/Demo result.png"
        metadata = """
[readme]
summary = "预览报告。"
quick_start = "打开示例报告。"
languages = ["en", "ru"]
[proof]
path = "docs/Demo result.png"
alt = "示例报告包含月度总计"
caption = "生成后打开报告。"
[locales.en]
summary = "Preview a report."
quick_start = "Open the example report."
[locales.en.proof]
alt = "The example report shows monthly totals"
caption = "Open the report after generation."
[locales.ru]
summary = "Просмотр отчёта."
quick_start = "Откройте пример отчёта."
"""
        image = base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+kv3cAAAAASUVORK5CYII="
        )
        self.put(screenshot)
        (self.source / screenshot).write_bytes(image)
        self.put(".stack-readme.toml", metadata)
        archive = self.workspace / "upload.zip"
        with zipfile.ZipFile(archive, "w") as wrapped:
            for path in (screenshot, ".stack-readme.toml"):
                wrapped.write(self.source / path, f"snapshot/{path}")
        for i, target in enumerate((self.source, archive)):
            out = self.workspace / f"preview-{i}"
            self.run_cli("--illustrate", "--output", str(out), source=target)
            self.assertEqual((out / screenshot).read_bytes(), image)
            self.assertFalse((out / HERO).exists())
            self.assertFalse((out / "README.ru.md").exists())
            for name, alt in (("README.md", "示例报告包含月度总计"),
                              ("README.en.md", "The example report shows monthly totals")):
                readme = (out / name).read_text()
                self.assertIn(f"![{alt}](docs/Demo%20result.png)", readme)
                self.assertLess(readme.index(alt), readme.index('name="quick-start"'))
        self.assertFalse((self.source / "README.md").exists())
        self.run_cli("--apply")
        self.run_cli("--mode", "rewrite", "--apply")
        self.assertEqual((self.source / screenshot).read_bytes(), image)
        (self.source / screenshot).write_bytes(b"RIFFxxxxWAVE")
        self.run_cli("--mode", "rewrite", "--output", str(self.workspace / "invalid"), succeeds=False)
        self.assertFalse((self.workspace / "invalid").exists())

    def test_localized_cover_can_use_its_own_image(self):
        self.put(".stack-readme.toml", """
[readme]
summary = "查看报告。"
languages = ["en"]
[proof]
path = "docs/report.png"
alt = "中文版报告"
[locales.en]
summary = "View the report."
[locales.en.proof]
path = "docs/English report.png"
alt = "English report"
""")
        image = base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+kv3cAAAAASUVORK5CYII="
        )
        for path in ("docs/report.png", "docs/English report.png"):
            self.put(path)
            (self.source / path).write_bytes(image)
        out = self.workspace / "localized"
        self.run_cli("--output", str(out))
        self.assertIn("![中文版报告](docs/report.png)", (out / "README.md").read_text())
        self.assertIn("![English report](docs/English%20report.png)", (out / "README.en.md").read_text())
        self.assertEqual((out / "docs/English report.png").read_bytes(), image)
        (self.source / "docs/English report.png").unlink()
        self.run_cli("--output", str(self.workspace / "missing"), succeeds=False)

    def test_translated_visual_labels_use_different_sanitized_art(self):
        self.put(".stack-readme.toml", """
[readme]
summary = "生成页面。"
visual = "readme"
visual_labels = ["仓库文件", "GitHub 首页"]
visual_alt = "一份仓库生成一张首页"
languages = ["en", "ja"]
[locales.en]
summary = "Generate a page."
visual_labels = ["Files & folders", "GitHub front page"]
visual_alt = "A repository becomes a front page"
[locales.ja]
summary = "ページを生成する。"
visual_alt = "リポジトリからページへ"
""")
        out = self.workspace / "preview"
        self.run_cli("--output", str(out))
        self.assertFalse((out / "README.ja.md").exists())
        for name, asset, label in (("README.md", "hero.svg", "仓库文件"),
                                   ("README.en.md", "en-hero.svg", "Files & folders")):
            readme = (out / name).read_text()
            for variant in (asset, asset.replace(".svg", "-dark.svg")):
                self.assertIn(f'assets/stack-readme/{variant}', readme)
                svg = ET.parse(out / HERO.with_name(variant)).getroot()
                self.assertIn(label, svg.find("{*}desc").text)
                self.assertIn(label, [text.text for text in svg.iterfind(".//{*}text")])

    def test_invalid_zip_paths_do_not_create_output(self):
        archive = self.workspace / "dirty.zip"
        with zipfile.ZipFile(archive, "w") as file:
            file.writestr("../package.json", "{}")
        out = self.workspace / "preview"
        self.run_cli("--output", str(out), source=archive, succeeds=False)
        self.assertFalse(out.exists())

    def test_beautify_preserves_manual_bytes_and_is_idempotent(self):
        path = self.source / "README.md"
        original = b"---\r\nkey: value\r\n---\r\n# Manual\r\n\r\nKeep these spaces.  \r\n\r\n## Details\r\n"
        path.write_bytes(original)
        self.run_cli("--apply")
        self.assertEqual(path.read_bytes(), original)
        self.assertFalse((self.source / HERO).exists())
        self.run_cli("--illustrate", "--apply")
        applied = path.read_bytes()
        self.assertTrue(applied.startswith(b"---\r\nkey: value\r\n---\r\n"))
        stripped = re.sub(
            rb"<!-- stack-readme:hero:start -->\r\n.*?<!-- stack-readme:hero:end -->\r\n\r\n",
            b"", applied, flags=re.S,
        )
        self.assertEqual(stripped, original)
        self.assertEqual(applied.count(b"<!-- stack-readme:hero:start -->"), 1)
        result = self.run_cli("--apply")
        self.assertIn("无文件变动", result.stdout)
        self.assertEqual(applied, path.read_bytes())

    def test_empty_readme_uses_new_mode_and_keeps_existing_filename(self):
        self.node_project()
        self.put("Readme.md", "\n")
        out = self.workspace / "preview"
        self.run_cli("--output", str(out))
        self.assertIn("pnpm run dev", (out / "Readme.md").read_text())
        self.assertEqual({p.name for p in out.glob("*")}, {"Readme.md"})

    def test_existing_hero_and_unmanaged_assets_are_not_overwritten(self):
        original = "# Manual\n\n![Existing](photo.png)\n"
        self.put("README.md", original)
        self.put("photo.png")
        self.run_cli("--apply")
        self.assertEqual(original, (self.source / "README.md").read_text())
        self.assertFalse((self.source / HERO).exists())
        self.run_cli("--redraw", "--apply")
        self.assertEqual(original, (self.source / "README.md").read_text())
        self.assertFalse((self.source / HERO).exists())
        self.put(HERO, "This asset is owned by the maintainer.")
        self.run_cli("--mode", "rewrite", "--illustrate", "--apply", succeeds=False)
        self.assertEqual(original, (self.source / "README.md").read_text())
        self.assertIn("maintainer", (self.source / HERO).read_text())

    def test_art_does_not_edit_readme_and_reports_existing_bad_link(self):
        original = "# Manual\n\n[Broken](missing.md)\n\n```sh\n[Literal](do-not-audit.md)\n```\n"
        self.put("README.md", original)
        existing = self.source / "README.md"
        out = self.workspace / "art"
        self.run_cli("--mode", "art", "--output", str(out))
        self.assertTrue((out / HERO).exists())
        self.assertFalse((out / "README.md").exists())
        self.assertEqual(existing.read_text(), original)
        call = self.run_cli("--output", str(self.workspace / "preview"))
        self.assertEqual(call.stdout.count("仓库内链接不存在"), 1)

    def test_no_summary_preserves_missing_fact_and_style_never_changes_commands(self):
        self.node_project()
        spec = json.loads((self.source / "package.json").read_text())
        spec.pop("description")
        self.put("package.json", json.dumps(spec))
        a, b = self.workspace / "a", self.workspace / "b"
        call = self.run_cli("--output", str(a), "--style", "studio")
        self.run_cli("--output", str(b), "--style", "terminal")
        self.assertIn("未确认项目用途", call.stdout)
        self.assertEqual((a / "README.md").read_bytes(), (b / "README.md").read_bytes())
        self.assertFalse((a / HERO).exists())
        self.assertFalse((b / HERO).exists())

    def test_example_before_install_and_translated_only_when_available(self):
        self.put("SKILL.md", "# Compare settings")
        self.put(".stack-readme.toml", """
[readme]
usage_example = "两份配置里只有回调地址不同。"
languages = ["en", "ja"]
[locales.en]
usage_example = "Only the callback URL differs."
""")
        out = self.workspace / "preview"
        self.run_cli("--output", str(out))
        for file, heading, body, install in (
            ("README.md", "使用示例", "只有回调地址不同", "让 Agent 安装"),
            ("README.en.md", "Usage example", "Only the callback URL differs", "Ask your agent to install"),
        ):
            page = (out / file).read_text()
            positions = [page.index(part) for part in ('href="#quick-start"', f"## {heading}", body,
                                                       'name="quick-start"', install)]
            self.assertEqual(positions, sorted(positions))
        self.assertFalse((out / "README.ja.md").exists())
        self.assertNotIn('hreflang="ja"', (out / "README.md").read_text())
        self.put("README.md", "# Existing page\n\nMy original first step.\n")
        out = self.workspace / "beautified"
        self.run_cli("--mode", "beautify", "--output", str(out))
        page = (out / "README.md").read_text()
        self.assertIn("My original first step", page)
        self.assertNotIn("只有回调地址不同", page)

    def test_languages_share_real_actions_and_skip_untranslated_edition(self):
        self.node_project()
        spec = json.loads((self.source / "package.json").read_text())
        self.put("package.json", json.dumps({**spec, "version": "1.2.3"}))
        self.put("LICENSE", "SPDX-License-Identifier: MIT\n")
        self.put("docs/usage.md", "中文指南\n")
        self.put("docs/usage.en.md", "English guide\n")
        self.put(".stack-readme.toml", """
[readme]
summary = "筛选文件。"
features = ["在本地搜索"]
languages = ["en", "ru"]
[[links]]
label = "使用指南"
path = "docs/usage.md"
[locales.en]
summary = "Filter local files."
features = ["Search locally"]
link_labels = ["Usage guide"]
link_paths = ["docs/usage.en.md"]
""")
        out = self.workspace / "preview"
        result = self.run_cli("--output", str(out))
        zh = (out / "README.md").read_text()
        en = (out / "README.en.md").read_text()
        for document in (zh, en):
            self.assertIn('href="#quick-start"', document)
            self.assertIn('name="quick-start"', document)
            self.assertIn('href="LICENSE"', document)
            self.assertIn("1.2.3", document)
            self.assertIn("Node.js &gt;=20", document)
        self.assertIn('href="docs/usage.md"', zh)
        self.assertIn('href="docs/usage.en.md"', en)
        self.assertIn('href="README.en.md"', zh)
        self.assertIn('href="README.md"', en)
        self.assertIn("Filter local files.", en)
        self.assertNotIn("README.ru.md", zh)
        self.assertFalse((out / "README.ru.md").exists())
        self.assertIn("Русский 缺少完整译文", result.stdout)
        self.assertEqual(re.findall(r"```sh\n(.*?)\n```", zh), re.findall(r"```sh\n(.*?)\n```", en))
        self.assertFalse((out / "assets").exists())
        self.run_cli("--apply")
        self.run_cli("--mode", "rewrite", "--apply")

    def test_beautify_does_not_repeat_generated_actions(self):
        self.node_project()
        self.put("LICENSE", "SPDX-License-Identifier: MIT\n")
        self.run_cli("--apply")
        result = self.run_cli("--mode", "beautify", "--apply")
        self.assertIn("无文件变动", result.stdout)
        self.assertEqual((self.source / "README.md").read_text().count('href="#quick-start"'), 1)

    def test_beautify_reuses_existing_hero_and_writes_no_asset(self):
        self.node_project()
        self.run_cli("--illustrate", "--apply")
        hero = self.source / HERO
        original = hero.read_bytes()
        out = self.workspace / "preview"
        result = self.run_cli("--mode", "beautify", "--output", str(out))
        self.assertIn("沿用现有首图", result.stdout)
        self.assertFalse((out / HERO).exists())
        self.assertEqual(original, hero.read_bytes())
        self.assertIn('src="assets/stack-readme/hero.svg"', (out / "README.md").read_text())

    def test_beautify_updates_native_and_legacy_versions_without_writing_svg(self):
        self.node_project()
        self.put("package.json", json.dumps({"name": "demo", "version": "1.0.0", "description": "演示。"}))
        self.run_cli("--apply")
        page = self.source / "README.md"
        original = page.read_text()
        self.assertIn("版本 · 1.0.0", original)
        self.assertIn("https://img.shields.io/badge/", original)
        self.put("package.json", json.dumps({"name": "demo", "version": "2.0.0", "description": "演示。"}))
        self.run_cli("--mode", "beautify", "--apply")
        updated = page.read_text()
        self.assertIn("版本 · 2.0.0", updated)
        self.assertIn("-2.0.0-16a34a?style=flat-square", updated)
        self.assertNotIn("1.0.0", updated)
        self.assertFalse((self.source / "assets").exists())
        badge = "assets/stack-readme/zh-CN-version.svg"
        self.put(badge, "<svg>1.0.0</svg>")
        old_tag = f'<img src="{badge}" alt="版本 · 1.0.0">'
        legacy = f'<!-- stack-readme:masthead -->\n<div align="center">\n<p>\n  {old_tag}\n</p>\n</div>\n\n## Body\n'
        self.put("README.md", legacy)
        self.run_cli("--apply")
        self.assertEqual(page.read_text(), legacy.replace(old_tag, "版本 · 2.0.0"))
        self.assertEqual((self.source / badge).read_text(), "<svg>1.0.0</svg>")
        self.put("package.json", '{"name":"demo","version":"3.0.0"}')
        self.run_cli("--apply")
        self.assertIn("版本 · 3.0.0", page.read_text())

    def test_license_prefers_file_but_renders_manifest_declaration_without_inventing_file(self):
        self.put("package.json", '{"name":"demo","license":"Apache-2.0"}')
        self.put("LICENSE", "")
        empty = self.workspace / "empty"
        call = self.run_cli("--output", str(empty))
        document = (empty / "README.md").read_text()
        self.assertNotIn('href="LICENSE"', document)
        self.assertIn('href="#license"', document)
        self.assertIn('alt="许可证 · Apache-2.0"', document)
        self.assertIn("Apache--2.0", document)
        self.assertIn('[`package.json`](package.json)', document)
        self.assertIn("**Apache-2.0**", document)
        self.assertIn("未附独立许可证文件", document)
        self.assertIn("仅来自 package.json", call.stdout)
        self.assertFalse((empty / "LICENSE").exists())
        self.put("LICENSE", "SPDX-License-Identifier: MIT\n")
        conflict = self.workspace / "conflict"
        result = self.run_cli("--output", str(conflict))
        cover = (conflict / "README.md").read_text()
        self.assertIn('href="LICENSE"', cover)
        self.assertIn('alt="许可证"', cover)
        self.assertIn("[LICENSE](LICENSE)", cover)
        self.assertIn("不一致", result.stdout)

    def test_missing_or_closed_license_is_not_presented_as_open_source(self):
        for index, value in enumerate((None, "UNLICENSED", "SEE LICENSE IN LICENSE", "NOASSERTION")):
            with self.subTest(value=value):
                self.put("package.json", json.dumps({"name": "demo", "license": value}))
                out = self.workspace / str(index)
                self.run_cli("--output", str(out))
                self.assertNotIn("## 许可证", (out / "README.md").read_text())

    def test_agent_plugin_gets_copyable_request_before_manual_steps(self):
        self.put("package.json", json.dumps({
            "name": "@local/polish", "license": "MIT",
            "dsh": {"bundle": {"patch": "./cordis.patch.yml"}},
        }))
        self.put("cordis.patch.yml", "- insert: []\n")
        self.put(".stack-readme.toml", '''
[readme]
summary = "润色草稿。"
quick_start = "从配置文件加入插件。"
languages = ["en"]
[locales.en]
summary = "Polish drafts."
quick_start = "Enable the plugin in your profile."
''')
        out = self.workspace / "preview"
        self.run_cli("--output", str(out))
        zh = (out / "README.md").read_text()
        en = (out / "README.en.md").read_text()
        self.assertLess(zh.index("让 Agent 安装"), zh.index("从配置文件加入插件"))
        self.assertLess(en.index("Ask your agent"), en.index("Enable the plugin"))
        self.assertIn("```text\n请帮我安装这个项目到 DeepSeek Harness", zh)
        self.assertIn("或附上项目 ZIP", zh)
        self.assertIn("已有配置", zh)
        self.assertIn('href="#license"', zh)
        self.assertNotIn("git clone", zh)

    def test_explicit_agent_source_is_included_and_placeholders_are_rejected(self):
        self.put("SKILL.md", "# Skill\n")
        template = '[agent_install]\nhost = "Example Host"\nsource = "{}"\n'
        url = "https://github.com/example/extension"
        self.put(".stack-readme.toml", template.format(url))
        out = self.workspace / "preview"
        self.run_cli("--output", str(out))
        self.assertIn(f"\n{url}\n", (out / "README.md").read_text())
        self.put(".stack-readme.toml", template.format("https://github.com/<your-name>/plugin"))
        self.assertIn("真实的 HTTPS", self.run_cli(succeeds=False).stderr)

    def test_rewrite_does_not_overwrite_manually_written_secondary_readme(self):
        self.put("README.md", "# Base project\n")
        self.put("README.en.md", "# A manually written edition\n")
        self.put(".stack-readme.toml", """
[readme]
languages = ["en"]
summary = "用途"
[locales.en]
summary = "Purpose"
""")
        result = self.run_cli("--mode", "rewrite", "--apply", succeeds=False)
        self.assertIn("手写语言版本", result.stderr)
        self.assertEqual((self.source / "README.md").read_text(), "# Base project\n")
        self.assertFalse((self.source / HERO).exists())

    def test_flow_steps_works_with_quick_start_and_translations(self):
        self.put("SKILL.md", "# Title helper\n")
        self.put(".stack-readme.toml", """
[readme]
summary = "自动整理会话标题。"
flow_steps = ["安装插件", "配置接口", "自动整理"]
quick_start = "运行 install.sh 后在对话中测试。"
languages = ["en", "ja"]
[locales.en]
summary = "Auto-organize conversation titles."
flow_steps = ["Install plugin", "Configure API", "Auto rename"]
quick_start = "Run install.sh and test inside chat."
[locales.ja]
summary = "タイトル整理。"
quick_start = "install.sh を実行します。"
""")
        out = self.workspace / "preview"
        result = self.run_cli("--output", str(out))
        zh = (out / "README.md").read_text()
        en = (out / "README.en.md").read_text()
        self.assertFalse((out / "README.ja.md").exists())
        self.assertIn("日本語 缺少完整译文", result.stdout)
        self.assertIn("运行 install.sh 后在对话中测试。", zh)
        self.assertIn("assets/stack-readme/zh-CN-quick-start.svg", zh)
        self.assertIn("assets/stack-readme/zh-CN-quick-start-dark.svg", zh)
        self.assertIn("assets/stack-readme/en-quick-start.svg", en)
        self.assertIn("assets/stack-readme/en-quick-start-dark.svg", en)
        for svg_name, expected in (
            ("zh-CN-quick-start.svg", "安装插件 → 配置接口 → 自动整理"),
            ("zh-CN-quick-start-dark.svg", "安装插件 → 配置接口 → 自动整理"),
            ("en-quick-start.svg", "Install plugin → Configure API → Auto rename"),
            ("en-quick-start-dark.svg", "Install plugin → Configure API → Auto rename"),
        ):
            svg = ET.parse(out / HERO.with_name(svg_name)).getroot()
            self.assertEqual(svg.find("{*}desc").text, expected)

    def test_plugin_json_autodiscovery_sets_antigravity_host_version_and_source(self):
        self.put("plugin/plugin.json", json.dumps({
            "name": "demo-agy-plugin",
            "displayName": "demo-agy-plugin",
            "version": "0.2.5",
            "description": "整理对话标题的个人插件。",
            "repository": "https://github.com/example/demo-agy-plugin.git",
        }))
        out = self.workspace / "preview"
        self.run_cli("--output", str(out))
        readme = (out / "README.md").read_text()
        self.assertIn("<h1>demo-agy-plugin</h1>", readme)
        self.assertIn("整理对话标题的个人插件。", readme)
        self.assertIn('alt="版本 · 0.2.5"', readme)
        self.assertIn("请帮我安装这个项目到 Antigravity：demo-agy-plugin。", readme)
        self.assertIn("\nhttps://github.com/example/demo-agy-plugin\n", readme)

    def test_git_origin_url_readonly_detection_and_credential_filtering(self):
        self.put("SKILL.md", "# Skill\n")
        self.put(".git/config", '[core]\n\tbare = false\n[remote "origin"]\n\turl = git@github.com:example/my-skill.git\n')
        out_ssh = self.workspace / "ssh-preview"
        self.run_cli("--output", str(out_ssh))
        self.assertIn("\nhttps://github.com/example/my-skill\n", (out_ssh / "README.md").read_text())

        self.put(".git/config", '[remote "origin"]\n\turl = https://user:secret-token@github.com/example/private.git\n')
        out_cred = self.workspace / "cred-preview"
        self.run_cli("--output", str(out_cred))
        cred_readme = (out_cred / "README.md").read_text()
        self.assertNotIn("secret-token", cred_readme)
        self.assertNotIn("https://github.com/example/private", cred_readme)

    def test_explicit_runtime_and_shields_escaping(self):
        self.put("plugin/plugin.json", json.dumps({
            "name": "my-plugin",
            "version": "0.7.1-rc.1",
            "description": "支持运行时徽章与转义。",
        }))
        self.put(".stack-readme.toml", '[readme]\nruntime = "Python 3.9+"\n')
        out = self.workspace / "preview"
        self.run_cli("--output", str(out))
        readme = (out / "README.md").read_text()
        self.assertIn('alt="Python 3.9+"', readme)
        self.assertIn("https://img.shields.io/badge/Python-3.9%2B-3776ab?style=flat-square", readme)
        self.assertIn("0.7.1--rc.1-16a34a?style=flat-square", readme)
        self.assertFalse((out / "assets").exists())


    def test_compare_visual_and_subtitle_flow_steps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "fastlane"
            root.mkdir()
            (root / "install.sh").write_text("#!/bin/sh\necho ok\n", encoding="utf-8")
            meta = Path(tmp) / "meta.toml"
            meta.write_text(
                '[readme]\n'
                'name = "demo-fastlane"\n'
                'summary = "Compare before and after."\n'
                'kind = "plugin"\n'
                'visual = "compare"\n'
                'visual_labels = ["Before", "After"]\n'
                'visual_before = ["Serial grep", "Repeated reads"]\n'
                'visual_after = ["Parallel git grep", "Single-pass read"]\n'
                'flow_steps = ["Install | Run ./install.sh", "Reload | Auto hot-reload"]\n',
                encoding="utf-8",
            )
            out = Path(tmp) / "out"
            self.run_cli("--mode", "new", "--metadata", str(meta), "--output", str(out), source=root)
            hero_svg = (out / "assets/stack-readme/hero.svg").read_text(encoding="utf-8")
            self.assertIn("BEFORE", hero_svg)
            self.assertIn("AFTER", hero_svg)
            self.assertIn("Serial grep", hero_svg)
            self.assertIn("Parallel git grep", hero_svg)
            flow_svg = (out / "assets/stack-readme/quick-start.svg").read_text(encoding="utf-8")
            self.assertIn("Install", flow_svg)
            self.assertIn("Run ./install.sh", flow_svg)

    def test_accelerate_minimal_hero_scene(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "fastlane"
            root.mkdir()
            meta = Path(tmp) / "meta.toml"
            meta.write_text(
                '[readme]\n'
                'name = "demo-accelerate"\n'
                'summary = "Minimal fastlane hero."\n'
                'kind = "plugin"\n'
                'visual = "accelerate"\n',
                encoding="utf-8",
            )
            out = Path(tmp) / "out"
            self.run_cli("--mode", "new", "--metadata", str(meta), "--output", str(out), source=root)
            light = (out / "assets/stack-readme/hero.svg").read_text(encoding="utf-8")
            dark = (out / "assets/stack-readme/hero-dark.svg").read_text(encoding="utf-8")
            self.assertIn("acc-beam", light)
            self.assertIn("acc-beam", dark)
            self.assertIn("gradientUnits=\"userSpaceOnUse\"", light)
            self.assertFalse((out / "assets/stack-readme/quick-start.svg").exists())

    def test_hero_scene_renders_evidence_based_product_scene(self) -> None:
        self.node_project()
        self.put(".stack-readme.toml", '''
[readme]
name = "Title Demo"
summary = "Generate titles from real messages."
kind = "plugin"

[hero_scene]
eyebrow = "OPENCODE V2 PLUGIN"
title = "会话自动命名"
subtitle = "本地零额外调用 / 自定义模型，桌面与终端统一"
input_label = "用户消息"
input_text = "排查登录接口 500 错误，重点看鉴权中间件"
output_label = "会话标题"
output_text = "🔍 登录接口 500｜鉴权中间件排查"
chips = ["本地：0 次额外调用", "桌面 + 终端"]
''')
        out = self.workspace / "scene"
        result = self.run_cli("--mode", "new", "--illustrate", "--style", "blueprint", "--output", str(out))
        self.assertNotIn("内置通用模板", result.stdout)
        light = (out / HERO).read_text(encoding="utf-8")
        dark = (out / HERO.with_name("hero-dark.svg")).read_text(encoding="utf-8")
        svg = ET.parse(out / HERO).getroot()
        self.assertTrue(svg.get("viewBox").startswith("0 0 960 "))
        for text in ("会话自动命名", "排查登录接口 500 错误，重点看鉴权中间件", "🔍 登录接口 500｜鉴权中间件排查",
                     "本地：0 次额外调用", "桌面 + 终端", "用户消息", "会话标题"):
            self.assertIn(text, light)
        self.assertIn("🔍 登录接口 500｜鉴权中间件排查", dark)
        self.assertNotIn("Project illustration", light)
        self.assertIn('src="assets/stack-readme/hero.svg"', (out / "README.md").read_text())

    def test_generic_cover_warns_and_invalid_hero_scene_is_rejected(self) -> None:
        self.node_project()
        out = self.workspace / "generic"
        result = self.run_cli("--illustrate", "--output", str(out))
        self.assertIn("内置通用模板", result.stdout)
        self.assertTrue((out / HERO).exists())
        self.put(".stack-readme.toml", '''
[readme]
kind = "plugin"

[hero_scene]
eyebrow = "PLUGIN"
title = "Only a title"
subtitle = "Missing input and output"
''')
        bad = self.workspace / "bad"
        failed = self.run_cli("--illustrate", "--output", str(bad), succeeds=False)
        self.assertIn("hero_scene.input_text", failed.stderr)

    def test_custom_hero_art_is_installed_with_alt_and_no_generic_warning(self) -> None:
        self.node_project()
        light = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 460">'
            '<title>专属首图</title><rect width="960" height="460" fill="#FF7A3D"/></svg>'
        )
        dark = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 460">'
            '<title>专属首图</title><rect width="960" height="460" fill="#4C6FFF"/></svg>'
        )
        self.put("design/hero-light.svg", light)
        self.put("design/hero-dark.svg", dark)
        self.put(".stack-readme.toml", '''
[readme]
name = "Hero Demo"
summary = "Ships project-authored artwork."
kind = "plugin"

[hero_art]
light = "design/hero-light.svg"
dark = "design/hero-dark.svg"
alt = "首图：原始消息被命名为三段式会话标题。"
''')
        out = self.workspace / "custom"
        result = self.run_cli("--mode", "new", "--illustrate", "--output", str(out))
        self.assertNotIn("内置通用模板", result.stdout)
        self.assertIn("项目专属首图", result.stdout)
        self.assertEqual((out / HERO).read_text(encoding="utf-8"), "<!-- stack-readme:generated -->\n" + light)
        self.assertEqual((out / HERO.with_name("hero-dark.svg")).read_text(encoding="utf-8"),
                         "<!-- stack-readme:generated -->\n" + dark)
        readme = (out / "README.md").read_text(encoding="utf-8")
        self.assertIn('alt="首图：原始消息被命名为三段式会话标题。"', readme)
        self.assertIn('src="assets/stack-readme/hero.svg"', readme)
        self.assertIn('srcset="assets/stack-readme/hero-dark.svg"', readme)
        self.assertNotEqual((out / HERO).read_text(encoding="utf-8"),
                            (out / HERO.with_name("hero-dark.svg")).read_text(encoding="utf-8"))

    def test_custom_hero_art_rejects_script_and_missing_variant(self) -> None:
        self.node_project()
        self.put("design/unsafe.svg",
                 '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 460"><script>x</script></svg>')
        self.put(".stack-readme.toml", '''
[readme]
kind = "plugin"

[hero_art]
light = "design/unsafe.svg"
dark = "design/unsafe.svg"
alt = "Unsafe"
''')
        failed = self.run_cli("--mode", "new", "--illustrate", "--output", str(self.workspace / "unsafe"), succeeds=False)
        self.assertIn("hero_art.light", failed.stderr)
        self.put("design/hero-light.svg",
                 '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 460"><rect width="10" height="10"/></svg>')
        self.put(".stack-readme.toml", '''
[readme]
kind = "plugin"

[hero_art]
light = "design/hero-light.svg"
dark = "design/missing.svg"
alt = "Missing dark"
''')
        missing = self.run_cli("--mode", "new", "--illustrate", "--output", str(self.workspace / "missing"), succeeds=False)
        self.assertIn("hero_art.dark", missing.stderr)


if __name__ == "__main__":
    unittest.main()

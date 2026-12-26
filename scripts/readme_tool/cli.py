from __future__ import annotations

import argparse
import os
import sys
import tempfile
import tomllib
import zipfile
from pathlib import Path

from .facts import READMES, collect
from .render import END, MASTHEAD, MASTHEAD_END, PROOF, START, Bundle, compose
from .source import InputError, Repo
from .visuals import GENERATED, STYLES, look


def args_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="为本地仓库生成 Markdown README，按需配图。只用本地文件。")
    p.add_argument("source", nargs="?", default=".", type=Path, help="本地仓库目录或 ZIP")
    p.add_argument("--mode", choices=("auto", "new", "beautify", "rewrite", "art"), default="auto",
                   help="默认有 README 则美化，无 README 则新建")
    p.add_argument("--style", choices=("auto", *STYLES), default="auto", help="SVG 风格")
    p.add_argument("--illustrate", action="store_true", help="生成 SVG 首图；美化时保留已有首图")
    p.add_argument("--redraw", action="store_true",
                   help="生成 SVG 首图并替换工具管理的旧首图")
    p.add_argument("--name", default="", help="显式指定项目展示名称")
    p.add_argument("--summary", default="", help="说明项目给谁、解决什么问题")
    p.add_argument("--metadata", type=Path, help="用指定的本地 TOML 声明替代仓库内 .stack-readme.toml")
    p.add_argument("--languages", default="", help="逗号分隔的语言；第一个可生成的版本使用主 README 文件名")
    output = p.add_mutually_exclusive_group()
    output.add_argument("--output", type=Path, help="仓库之外的新目录或空目录，用于生成预览")
    output.add_argument("--apply", action="store_true", help="将结果写回本地目录；ZIP 不支持")
    return p


def preview_root(repo: Repo, requested: Path | None) -> Path:
    if requested is None:
        return Path(tempfile.mkdtemp(prefix="stack-readme-")).resolve()
    root = requested.expanduser().resolve()
    if repo.archive is None and root.is_relative_to(repo.path):
        raise InputError("预览目录应在输入仓库以外；要直接写回时使用 --apply。")
    if root.exists() and (not root.is_dir() or any(root.iterdir())):
        raise InputError("预览目录必须是新目录或空目录。")
    root.mkdir(parents=True, exist_ok=True)
    return root


def atomic(path: Path, text: str | bytes) -> None:
    with tempfile.NamedTemporaryFile(mode="wb", prefix=f".{path.name}-", dir=path.parent,
                                     delete=False) as stream:
        pending = Path(stream.name)
        try:
            stream.write(text.encode("utf-8") if isinstance(text, str) else text)
            stream.close()
            os.chmod(pending, path.stat().st_mode & 0o777 if path.exists() else 0o644)
            pending.replace(path)
        finally:
            pending.unlink(missing_ok=True)


def plan_apply(repo: Repo, bundle: Bundle, old: str) -> list[tuple[Path, str]]:
    writes = []
    for name, text in bundle.files.items():
        path = repo.local_path(name)
        if path is None or any(p.exists() and not p.is_dir() for p in path.parents if p != repo.path
                               and p.is_relative_to(repo.path)):
            raise InputError(f"写入路径冲突：{name}。")
        existing = repo.read(name)
        if existing == text:
            continue
        if name == bundle.readme_name:
            if (existing or "") != old:
                raise InputError("README 已变化，重新生成后再写回。")
        elif name in bundle.editions:
            if existing is not None and not (existing.startswith(MASTHEAD + "\n") and
                                             (MASTHEAD_END in existing or
                                              (START in existing and END in existing) or PROOF in existing)):
                raise InputError(f"已存在手写语言版本 {name}；请先预览并人工合并。")
        elif existing is not None and not existing.startswith(GENERATED + "\n"):
            raise InputError(f"已存在手写资产 {name}，未覆盖。")
        if path.exists() and not path.is_file():
            raise InputError(f"输出路径不是文件：{name}。")
        writes.append((path, text))
    return writes


def run(opt: argparse.Namespace) -> int:
    with Repo(opt.source) as repo:
        readme = repo.root_file(READMES)
        if opt.apply and repo.archive is not None:
            raise InputError("ZIP 只导出预览，不会改写归档。")
        old = (repo.read(readme) or "") if readme else ""
        has_body = bool(old.lstrip("\ufeff").strip())
        mode = ("beautify" if has_body else "new") if opt.mode == "auto" else opt.mode
        if mode in {"beautify", "rewrite"} and not readme:
            raise InputError("没有 Markdown README，请用 --mode new 或 auto。")
        if mode == "new" and has_body:
            raise InputError("已存在 Markdown README，请用 beautify 或显式 rewrite。")
        if opt.languages and mode not in {"new", "rewrite"}:
            raise InputError("--languages 只用于新建或重写；保留正文的美化模式不改语言版本。")
        alternative = repo.root_file(("README", "README.rst", "readme.rst", "README.txt"))
        if mode == "new" and alternative:
            raise InputError(f"已有 {alternative}。请先确定迁移方式，或用 art 单独生成插图。")
        if readme is None and repo.archive is None and (repo.path / "README.md").is_symlink() and opt.apply:
            raise InputError("README.md 是符号链接，已保留。")
        metadata = None
        if opt.metadata:
            try:
                with opt.metadata.expanduser().open("rb") as stream:
                    content = stream.read(524289)
                if len(content) > 524288:
                    raise InputError("--metadata 文件超过 512 KiB。")
                metadata = tomllib.loads(content.decode("utf-8"))
            except InputError:
                raise
            except (ValueError, RecursionError) as error:
                raise InputError("--metadata 文件不是有效的 TOML。") from error
        facts = collect(repo, old, readme, opt.name, opt.summary,
                        purpose_only=mode == "beautify" and not (opt.illustrate or opt.redraw),
                        requested_languages=opt.languages, metadata=metadata)
        style = look(facts.kind, opt.style)
        bundle = compose(repo, facts, style, mode, old, illustrate=opt.illustrate, redraw=opt.redraw)
        if (
            mode in {"new", "rewrite"}
            and facts.kind in {"plugin", "app", "cli"}
            and facts.hero_scene is None
            and facts.hero_art is None
            and (opt.illustrate or opt.redraw or facts.visual)
        ):
            bundle.notices.append(
                "当前首图只是内置通用模板/草稿；请阅读源码，用 [hero_art] 装配项目专属 SVG 首图，或用 [hero_scene] 生成真实场景。"
            )
        if facts.hero_art and (opt.illustrate or opt.redraw or mode == "art"):
            bundle.notices.append(
                f"已装配项目专属首图（[hero_art]）：{facts.hero_art.light} + {facts.hero_art.dark}。"
            )
        if opt.apply:
            writes = plan_apply(repo, bundle, old)
            destination = repo.path
        else:
            destination = preview_root(repo, opt.output)
            writes = [(destination / name, text) for name, text in bundle.files.items()]
            writes.extend((destination / name, data) for name, data in bundle.preview_assets.items())
        for path, text in writes:
            path.parent.mkdir(parents=True, exist_ok=True)
            atomic(path, text)
        print(f"{'仓库' if opt.apply else '预览'}：{destination}")
        artwork = f" · 插图：{style}" if any(name.endswith(".svg") for name in
                                              (*bundle.files, *bundle.preview_assets)) else ""
        print(f"模式：{mode}{artwork}")
        if writes:
            for path, _ in writes:
                print(f"  {path.relative_to(destination)}")
        else:
            print("  无文件变动")
        if mode in {"new", "rewrite"} and (facts.commands or facts.quick_start):
            bundle.notices.append("命令只做静态核对，未运行目标项目。")
        for message in bundle.notices:
            print(f"提示：{message}")
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return run(args_parser().parse_args(argv))
    except (InputError, OSError, zipfile.BadZipFile, NotImplementedError, RuntimeError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2

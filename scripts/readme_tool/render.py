from __future__ import annotations

import html
import posixpath
import re
import shlex
from dataclasses import dataclass, field
from urllib.parse import quote, unquote, urlsplit

from .facts import Command, Facts, localize
from .locales import COPY, INSTALL_COPY, Copy
from .source import InputError, Repo
from .visuals import badge, cover, flow, hero, width


HERO = "assets/stack-readme/hero.svg"
HERO_DARK = "assets/stack-readme/hero-dark.svg"
FLOW = "assets/stack-readme/quick-start.svg"
MASTHEAD = "<!-- stack-readme:masthead -->"
START = "<!-- stack-readme:hero:start -->"
END = "<!-- stack-readme:hero:end -->"
PROOF = "<!-- stack-readme:proof -->"


@dataclass
class Bundle:
    files: dict[str, str] = field(default_factory=dict)
    preview_assets: dict[str, bytes] = field(default_factory=dict)
    notices: list[str] = field(default_factory=list)
    readme_name: str | None = None
    editions: set[str] = field(default_factory=set)


def md(text: str) -> str:
    return re.sub(r"([\\`*_\[\]#~|])", r"\\\1", html.escape(text, quote=False))


def h(text: str) -> str:
    return html.escape(text, quote=True)


def picture(facts: Facts, *, paths: tuple[str, str] = (HERO, HERO_DARK)) -> str:
    alt = facts.visual_alt or COPY[facts.language].artwork
    light, dark = paths
    return (
        '<p align="center">\n'
        '  <picture>\n'
        f'    <source media="(prefers-color-scheme: dark)" srcset="{dark}">\n'
        f'    <img width="960" src="{light}" alt="{h(alt)}">\n'
        '  </picture>\n</p>'
    )


def badge_img(out: Bundle, label: str, role: str, style: str, code: str, *,
              value: str = "", destination: str = "") -> str:
    path = f"assets/stack-readme/{code}-{role}.svg"
    svg, w, height = badge(label, role, style, value)
    out.files[path] = svg
    alt = f"{label} · {value}" if value else label
    img = f'<img height="{height}" width="{w}" src="{path}" alt="{h(alt)}">'
    return f'<a href="{h(destination)}">{img}</a>' if destination else img


def badge_row(items: list[str], *, center: bool = False) -> str:
    tag = '<p align="center">' if center else "<p>"
    return tag + "\n  " + "\n  ".join(items) + "\n</p>"


def hero_paths(text: str) -> tuple[str, str] | None:
    """Return the light and dark source paths of the managed hero block."""
    block = re.search(re.escape(START) + r"([\s\S]*?)" + re.escape(END), text)
    if block is None:
        return None
    light = re.search(r'<img\b[^>]*\bsrc="([^"]+)"', block.group(1))
    if light is None:
        return None
    dark = re.search(r'srcset="([^"]+)"', block.group(1))
    return light.group(1), (dark.group(1) if dark else light.group(1))


def first_screen_image(text: str) -> bool:
    """Whether the opening screen already shows a picture of its own."""
    head = text[:1600]
    return bool(re.search(r"<picture\b|<img\b|!\[[^\]]*\]\(", head, re.I))


def masthead_version(text: str) -> str | None:
    """Version announced by the masthead badge, if the masthead has one."""
    head = text.split(MASTHEAD, 1)[-1].split("</div>", 1)[0]
    found = re.search(r"(?:版本|Version|버전|バージョン|Версия)\s*·\s*([0-9][0-9A-Za-z.+-]*)", head)
    return found.group(1) if found else None


def refresh_version_badge(text: str, facts: Facts, style: str, out: Bundle, copy: Copy) -> tuple[str, bool]:
    """Rewrite the existing version badge in place, so no new asset name appears."""
    tag = re.search(r'<img\b[^>]*\bsrc="([^"]*version[^"]*\.svg)"[^>]*>', text)
    if tag is None or not facts.version:
        return text, False
    path = tag.group(1)
    svg, width, height = badge(copy.version, "version", style, facts.version)
    out.files[path] = svg
    alt = f"{copy.version} · {facts.version}"
    replacement = f'<img height="{height}" width="{width}" src="{path}" alt="{h(alt)}">'
    return text.replace(tag.group(0), replacement, 1), True


def replace_masthead(text: str, block: str) -> str:
    """Swap the managed masthead block; everything below it stays byte-identical."""
    start = text.find(MASTHEAD)
    end = text.find("</div>", start)
    if start < 0 or end < 0:
        return text
    nl = "\r\n" if text.count("\r\n") > text.count("\n") / 2 else "\n"
    return text[:start] + block.replace("\n", nl) + text[end + len("</div>"):]



def masthead(facts: Facts, style: str, out: Bundle, editions: dict[str, str],
             has_quick_start: bool) -> str:
    copy = COPY[facts.language]
    code = facts.language
    lines = [f'{MASTHEAD}\n<div align="center">', f"<h1>{h(facts.name.value)}</h1>"]
    if facts.summary:
        lines.append(f"<p><strong>{h(facts.summary.value)}</strong></p>")
    actions = []
    if has_quick_start:
        actions.append(badge_img(out, copy.quick, "start", style, code, destination="#quick-start"))
    if facts.links:
        _, path = facts.links[0]
        actions.append(badge_img(out, facts.links[0][0], "docs", style, code, destination=quote(path, safe="/")))
    if actions:
        lines.append(badge_row(actions))
    statuses = []
    if facts.license_file or facts.license_manifest:
        statuses.append(license_badge(out, facts, style, quote(facts.license_file, safe="/") if facts.license_file else "#license"))
    if facts.runtime:
        label, _, value = facts.runtime.value.partition(" ")
        statuses.append(badge_img(out, label, "runtime", style, code, value=value)
                        if width(facts.runtime.value) <= 25 else h(facts.runtime.value))
    if facts.version:
        statuses.append(badge_img(out, copy.version, "version", style, code, value=facts.version))
    if statuses:
        lines.append(badge_row(statuses))
    if len(editions) > 1:
        links = [
            f"<strong>{h(COPY[code].native)}</strong>" if code == facts.language else
            f'<a href="{quote(path, safe="/")}" hreflang="{code}">{h(COPY[code].native)}</a>'
            for code, path in editions.items()
        ]
        lines.append("<p>" + " &nbsp;·&nbsp; ".join(links) + "</p>")
    lines.append("</div>")
    return "\n".join(lines)


def license_badge(out: Bundle, facts: Facts, style: str, destination: str) -> str:
    identifier = facts.license_id or ""
    return badge_img(out, COPY[facts.language].license, "license", style, facts.language,
                     value=identifier if width(identifier) <= 18 else "", destination=destination)


def command_section(commands: list[Command], copy: Copy, minimal: bool = False) -> str:
    groups = []
    for n, command in enumerate(commands):
        line = shlex.join(command.argv)
        if command.cwd != ".":
            line = f"cd {shlex.quote(command.cwd)} && {line}"
        where = copy.root if command.cwd == "." else f"`{md(command.cwd)}`"
        if command.cwd == "." and all(c.cwd == "." for c in commands):
            where = ""
        point = f"{n+1}. " if len(commands) > 1 else ""
        caption = "" if minimal else f"**{point}{md(command.label)}**" + (f" · {where}" if where else "") + "\n\n"
        groups.append(caption + f"```sh\n{line}\n```")
    return "\n\n".join(groups)


def agent_install_section(facts: Facts) -> str:
    install = facts.agent_install
    if install is None:
        return ""
    title, remote, local, request, host, checks, _, _ = INSTALL_COPY[facts.language]
    drafts = [request + (host.format(host=install.host) if install.host else "")]
    drafts[0] += f"：{facts.name.value}。" if facts.language == "zh-CN" else f": {facts.name.value}."
    if install.source:
        drafts.append(install.source)
    drafts.append(checks)
    return "\n\n".join((f"### {title}", remote if install.source else local, "```text\n" + "\n".join(drafts) + "\n```"))


def new_text(facts: Facts, style: str, out: Bundle, editions: dict[str, str],
             artwork: tuple[str, str]) -> str:
    copy = COPY[facts.language]
    quick = [c for c in facts.commands if not c.supporting]
    extra = [c for c in facts.commands if c.supporting]
    has_quick_start = bool(facts.agent_install or facts.quick_start or quick)
    parts = [masthead(facts, style, out, editions, has_quick_start)]
    if facts.proof:
        proof = facts.proof
        image = (f'{PROOF}\n<p align="center"><img src="{quote(proof.path, safe="/")}" '
                 f'alt="{h(proof.alt)}"></p>')
        if proof.caption:
            image += f'\n\n<p align="center"><em>{h(proof.caption)}</em></p>'
        parts.append(image)
    else:
        parts.append(f"{START}\n{picture(facts, paths=artwork)}\n{END}")
    if facts.usage_example:
        parts.append(f"## {copy.example}\n\n{facts.usage_example}")
    if has_quick_start:
        intro = [f'<a name="quick-start"></a>\n\n## {copy.quick}']
        if facts.agent_install:
            intro.append(agent_install_section(facts))
            if facts.quick_start or quick:
                intro.append(f"### {INSTALL_COPY[facts.language][6]}")
        if facts.quick_start:
            intro.append(facts.quick_start)
        elif quick:
            flow_file = FLOW if len(editions) == 1 else f"assets/stack-readme/{facts.language}-quick-start.svg"
            if facts.flow and (artwork := flow(quick, style, copy.quick)):
                out.files[flow_file] = artwork
                caption = " → ".join(md(c.label) for c in quick)
                intro.append(f"![{caption}]({flow_file})")
            intro.append(copy.root + ("。" if facts.language in {"zh-CN", "ja"} else "."))
            intro.append(command_section(quick, copy, minimal=len(quick) == 1))
        if facts.result:
            intro.append(f"**{copy.result}** · {md(facts.result.value)}")
        parts.append("\n\n".join(intro))
    if facts.features:
        bullets = "\n".join(f"- {md(fact.value)}" for fact in facts.features)
        parts.append(f"## {copy.highlights}\n\n{bullets}")
    if extra:
        parts.append(f"## {copy.commands}\n\n{command_section(extra, copy)}")
    if len(facts.links) > 1 or (facts.links and not has_quick_start):
        items = " · ".join(f"[{md(label)}]({quote(path, safe='/')})" for label, path in facts.links)
        parts.append(f"## {copy.docs}\n\n{items}")
    if facts.license_file:
        parts.append(f'<a name="license"></a>\n\n## {copy.license}\n\n'
                     f'[{facts.license_id or facts.license_file}]({quote(facts.license_file, safe="/")})')
    elif facts.license_manifest:
        manifest = facts.license_manifest
        declaration = INSTALL_COPY[facts.language][7].format(
            manifest=f"[`{manifest}`]({manifest})", identifier=md(facts.license_id or "")
        )
        parts.append(f'<a name="license"></a>\n\n## {copy.license}\n\n{declaration}')
    return "\n\n".join(parts) + "\n"


def decorate(original: str, block: str) -> tuple[str, bool]:
    nl = "\r\n" if original.count("\r\n") > original.count("\n") / 2 else "\n"
    block = f"{START}\n{block}\n{END}".replace("\n", nl)
    starts, ends = original.count(START), original.count(END)
    if starts or ends:
        if starts != 1 or ends != 1 or original.index(START) > original.index(END):
            raise InputError("README 的插图管理标记不成对，已保留原文件。")
        before, rest = original.split(START)
        _, after = rest.split(END)
        return before + block + after, True
    bom, text = ("\ufeff", original[1:]) if original.startswith("\ufeff") else ("", original)
    if text.startswith(f"---{nl}"):
        delim = re.search(r"(?m)^(?:---|\.\.\.)\r?\n", text[len(f"---{nl}"):])
        if delim is not None:
            cut = len(f"---{nl}") + delim.end()
            bom += text[:cut]
            text = text[cut:]
    section = re.search(r"(?m)^#{2,6}\s", text)
    first = (text[:section.start()] if section else text)[:1600]
    # Preserve an existing repository's visual identity in the first screen.
    if re.search(r"<picture\b|<img\b|!\[[^\]]*\]\(", first, re.I):
        return original, False
    if section and text.startswith("# ") and not re.search(r"(?m)^\s{0,3}(?:`{3,}|~{3,})", first):
        i = section.start()
        return bom + text[:i] + block + nl + nl + text[i:], True
    return bom + block + nl + nl + text, True


LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)]+))")
HTML_LINK = re.compile(r'<(?:img|source|a)\b[^>]*?\b(?:srcset|src|href)\s*=\s*["\']([^"\']+)["\']', re.I)
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")


def check_inline_links(text: str, repo: Repo, new_assets: set[str]) -> list[str]:
    warnings = []
    fence = ""
    for n, line in enumerate(text.splitlines(), 1):
        delim = FENCE.match(line)
        if delim:
            marks, rest = delim.groups()
            if not fence:
                fence = marks
                continue
            if marks[0] == fence[0] and len(marks) >= len(fence) and not rest.strip():
                fence = ""
                continue
        if fence or line.startswith(("    ", "\t")):
            continue
        targets = [entry[1] or entry[2] for entry in LINK.finditer(line)]
        targets.extend(HTML_LINK.findall(line))
        for raw in targets:
            try:
                dest = urlsplit(raw)
            except ValueError:
                continue
            if dest.scheme or dest.netloc or not dest.path or dest.path.startswith("/"):
                continue
            path = posixpath.normpath(unquote(dest.path))
            if path == ".":
                continue
            if path not in new_assets and not repo.exists(path):
                warnings.append(f"第 {n} 行的仓库内链接不存在或不在输入范围内。")
    return list(dict.fromkeys(warnings))


def compose(repo: Repo, facts: Facts, style: str, mode: str, original: str, redraw: bool = False) -> Bundle:
    output = Bundle(notices=list(facts.hints))
    quick = [command for command in facts.commands if not command.supporting]
    if mode == "art":
        output.files[HERO] = (cover(style, kind=facts.kind, concept=facts.visual, labels=facts.visual_labels)
                              if facts.visual else hero(facts, style))
        if facts.visual:
            output.files[HERO_DARK] = cover(style, dark=True, kind=facts.kind, concept=facts.visual,
                                            labels=facts.visual_labels)
        if not facts.quick_start and (artwork := flow(quick, style)) is not None:
            output.files[FLOW] = artwork
        return output
    def add_cover(paths: tuple[str, str], presentation: Facts) -> None:
        for path, dark in zip(paths, (False, True)):
            output.files[path] = cover(style, dark, kind=presentation.kind, concept=presentation.visual,
                                       labels=presentation.visual_labels)

    readme = facts.readme or "README.md"
    output.readme_name = readme
    if mode == "beautify":
        copy = COPY[facts.language]
        existing = hero_paths(original)
        keep_art = (existing is not None and not redraw
                    and all(repo.read(name) is not None for name in existing))
        existing_quick = re.search(r"(?im)^## (Quick Start|快速开始|クイックスタート|빠른 시작|Быстрый старт)\s*$", original)
        actions = []
        if not original.startswith(MASTHEAD + "\n"):
            if existing_quick:
                anchor = quote(existing_quick[1].lower().replace(" ", "-"), safe="-")
                actions.append(badge_img(output, copy.quick, "start", style, facts.language, destination=f"#{anchor}"))
            if facts.license_file:
                actions.append(license_badge(output, facts, style, quote(facts.license_file, safe="/")))
            elif facts.license_manifest:
                actions.append(license_badge(output, facts, style, facts.license_manifest))
        if keep_art:
            # Artwork already says what the project does: keep both files, only
            # refresh the sample markup around them.
            document, embedded = decorate(original, picture(facts, paths=existing))
            if embedded:
                output.notices.append("沿用现有首图，只更新文字；需要重绘时加 --redraw。")
        elif existing is not None or redraw or not first_screen_image(original):
            paths = (HERO, HERO_DARK)
            add_cover(paths, facts)
            block = picture(facts, paths=paths)
            if actions:
                block = badge_row(actions, center=True) + "\n\n" + block
            document, embedded = decorate(original, block)
            if not embedded:
                output.notices.append("保留现有首屏图片，替换候选 SVG 已导出，原 README 未改动。")
            elif existing is not None or redraw:
                output.notices.append("已按 --redraw 重绘首图并替换图片引用。")
        else:
            document, embedded = original, False
            output.notices.append("首屏已有图片但没有 stack-readme 标记，已原样保留，也未生成新 SVG。")
        stated = masthead_version(document) if document.startswith(MASTHEAD) else None
        if facts.version and stated is not None and stated != facts.version:
            refreshed, changed = refresh_version_badge(document, facts, style, output, copy)
            if changed:
                document = refreshed
                output.notices.append(f"版本徽章从 {stated} 更新为 {facts.version}，未新增资源文件。")
            else:
                has_quick = bool(facts.agent_install or facts.quick_start or existing_quick)
                document = replace_masthead(document, masthead(facts, style, output, {}, has_quick))
                output.notices.append(f"版本从 {stated} 更新为 {facts.version}，已刷新首屏徽章。")
        output.files[readme] = document
        output.editions.add(readme)
    else:
        if facts.proof:
            path = facts.proof.path
            image = repo.read_bytes(path, 4 * 1024 * 1024)
            if not image or not image.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"RIFF")) or (
                image.startswith(b"RIFF") and image[8:12] != b"WEBP"
            ):
                raise InputError("截图文件不是可识别的 PNG、JPEG 或 WebP。")
            output.preview_assets[path] = image
        versions = {}
        for code in facts.languages:
            localized = localize(facts, code, repo)
            if localized is None:
                output.notices.append(f"{COPY[code].native} 缺少完整译文，没有生成该语言版本。")
            else:
                versions[code] = localized
        if not versions:
            versions[facts.language] = localize(facts, facts.language, repo)
        editions = {
            code: readme if i == 0 else f"README.{code}.md" for i, code in enumerate(versions)
        }
        for i, (code, presentation) in enumerate(versions.items()):
            filename = editions[code]
            paths = (HERO, HERO_DARK)
            if not presentation.proof:
                if presentation.visual_labels and i:
                    paths = (f"assets/stack-readme/{code}-hero.svg", f"assets/stack-readme/{code}-hero-dark.svg")
                add_cover(paths, presentation)
            output.files[filename] = new_text(presentation, style, output, editions, paths)
        output.editions.update(editions.values())
    for name in sorted(output.editions):
        for warning in check_inline_links(output.files[name], repo, set(output.files)):
            output.notices.append(f"{name}：{warning}")
    return output

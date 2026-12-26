from __future__ import annotations

import html
import posixpath
import re
import shlex
from dataclasses import dataclass, field
from urllib.parse import quote, unquote, urlsplit

from .facts import Command, Facts, HeroArt, localize
from .locales import COPY, INSTALL_COPY, Copy
from .source import InputError, Repo
from .visuals import GENERATED, cover, flow, hero, scene_cover


HERO = "assets/stack-readme/hero.svg"
HERO_DARK = "assets/stack-readme/hero-dark.svg"
FLOW = "assets/stack-readme/quick-start.svg"
FLOW_DARK = "assets/stack-readme/quick-start-dark.svg"
MASTHEAD = "<!-- stack-readme:masthead -->"
MASTHEAD_END = "<!-- stack-readme:masthead:end -->"
METADATA_LINE = "<!-- stack-readme:metadata -->"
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
    return picture_html(alt, paths, width=960)


def picture_html(alt: str, paths: tuple[str, str], *, width: int) -> str:
    light, dark = paths
    return (
        '<p align="center">\n'
        '  <picture>\n'
        f'    <source media="(prefers-color-scheme: dark)" srcset="{dark}">\n'
        f'    <img width="{width}" src="{light}" alt="{h(alt)}">\n'
        '  </picture>\n</p>'
    )


def resolve_flow_items(facts: Facts, quick: list[Command]) -> list[Command] | tuple[str, ...] | None:
    if facts.flow_steps:
        return facts.flow_steps
    if facts.flow and not facts.quick_start and 2 <= len(quick) <= 3:
        return quick
    return None


def add_flow_pair(out: Bundle, items: list[Command] | tuple[str, ...], style: str,
                  caption: str, paths: tuple[str, str]) -> str | None:
    light = flow(items, style, caption, dark=False)
    dark = flow(items, style, caption, dark=True)
    if light is None or dark is None:
        return None
    out.files[paths[0]] = light
    out.files[paths[1]] = dark
    labels = [item.label if isinstance(item, Command) else item for item in items]
    return picture_html(" → ".join(labels), paths, width=916)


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


VERSION_LINE = r"(?P<label>版本|Version|버전|バージョン|Версия) · (?P<value>[0-9](?:[0-9A-Za-z._+-]|\\_)*)"
LEGACY_VERSION = re.compile(r'<img\b[^>\n]*\bsrc="assets/stack-readme/[^"/]+-version\.svg"[^>\n]*>')
SHIELDS_VERSION = re.compile(
    r'<img\b[^>\n]*\bsrc="https://img\.shields\.io/badge/[^"\n]*"[^>\n]*\balt="(?P<label>版本|Version|버전|バージョン|Версия) · (?P<value>[0-9][0-9A-Za-z._+-]*)"[^>\n]*>'
)


def shields_part(text: str) -> str:
    return quote(text.replace("-", "--").replace("_", "__"), safe="")


def shields_badge(label: str, value: str, color: str, *, alt: str, destination: str = "") -> str:
    if value:
        spec = f"{shields_part(label)}-{shields_part(value)}-{color}"
    else:
        spec = f"{shields_part(label)}-{color}"
    url = f"https://img.shields.io/badge/{spec}?style=flat-square"
    img = f'<img src="{url}" alt="{h(alt)}">'
    return f'<a href="{h(destination)}">{img}</a>' if destination else img


def refresh_version(text: str, version: str) -> str:
    """Change only the version in a generated header; never write a badge."""
    if not version or not text.startswith((MASTHEAD + "\n", MASTHEAD + "\r\n")):
        return text
    end = text.find(MASTHEAD_END)
    legacy = end < 0
    if legacy:
        end = text.find("</div>")
    if end < 0:
        return text
    head = text[:end]
    shields = SHIELDS_VERSION.search(head)
    if shields:
        if shields["value"] != version:
            label = shields["label"]
            replacement = shields_badge(label, version, "16a34a", alt=f"{label} · {version}")
            head = head[:shields.start()] + replacement + head[shields.end():]
        return head + text[end:]
    if legacy:
        tag = LEGACY_VERSION.search(head)
        match = re.search(VERSION_LINE, tag.group(0)) if tag else None
        if match and match["value"] != version:
            head = head[:tag.start()] + f"{match['label']} · {h(version)}" + head[tag.end():]
        elif not tag:
            head = re.sub(r"(?m)^([ \t]+)" + VERSION_LINE + r"(?=\r?$)",
                          lambda m: m[1] + f"{m['label']} · {h(version)}", head, count=1)
    else:
        head = re.sub(r"(?m)^(" + re.escape(METADATA_LINE) + r"\r?\n)" + VERSION_LINE + r"(?= · |[ \t]*\r?$)",
                      lambda m: m[1] + f"{m['label']} · {md(version)}", head, count=1)
    return head + text[end:]


def masthead(facts: Facts, editions: dict[str, str], has_quick_start: bool) -> str:
    copy = COPY[facts.language]
    lines = [f'{MASTHEAD}\n<div align="center">', f"<h1>{h(facts.name.value)}</h1>"]
    if facts.summary:
        lines.append(f"<p><strong>{h(facts.summary.value)}</strong></p>")
    actions = []
    if has_quick_start:
        actions.append(f'<a href="#quick-start"><strong>{h(copy.quick)}</strong></a>')
    if facts.links:
        label, path = facts.links[0]
        actions.append(f'<a href="{h(quote(path, safe="/"))}"><strong>{h(label)}</strong></a>')
    if actions:
        lines.append("<p>" + " &nbsp;·&nbsp; ".join(actions) + "</p>")
    statuses = []
    if facts.license_file or facts.license_manifest:
        destination = quote(facts.license_file, safe="/") if facts.license_file else "#license"
        if facts.license_id:
            alt = f"{copy.license} · {facts.license_id}"
            statuses.append(shields_badge(copy.license, facts.license_id, "eab308", alt=alt, destination=destination))
        else:
            statuses.append(shields_badge(copy.license, "", "64748b", alt=copy.license, destination=destination))
    if facts.runtime:
        rt_label, _, rt_value = facts.runtime.value.partition(" ")
        statuses.append(shields_badge(rt_label, rt_value, "3776ab", alt=facts.runtime.value))
    if facts.version:
        alt = f"{copy.version} · {facts.version}"
        statuses.append(shields_badge(copy.version, facts.version, "16a34a", alt=alt))
    if statuses:
        lines.append(METADATA_LINE + "\n<p>\n  " + "\n  ".join(statuses) + "\n</p>")
    if len(editions) > 1:
        links = [
            f"<strong>{h(COPY[code].native)}</strong>" if code == facts.language else
            f'<a href="{h(quote(path, safe="/"))}" hreflang="{code}">{h(COPY[code].native)}</a>'
            for code, path in editions.items()
        ]
        lines.append("<p>" + " &nbsp;·&nbsp; ".join(links) + "</p>")
    lines.append(f"</div>\n{MASTHEAD_END}")
    return "\n\n".join(lines)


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
             artwork: tuple[str, str] | None) -> str:
    copy = COPY[facts.language]
    quick = [c for c in facts.commands if not c.supporting]
    extra = [c for c in facts.commands if c.supporting]
    flow_items = resolve_flow_items(facts, quick)
    has_quick_start = bool(facts.agent_install or facts.quick_start or quick or flow_items)
    parts = [masthead(facts, editions, has_quick_start)]
    if facts.proof:
        proof = facts.proof
        image = f'{PROOF}\n\n![{md(proof.alt)}]({quote(proof.path, safe="/")})'
        if proof.caption:
            image += f"\n\n*{md(proof.caption)}*"
        parts.append(image)
    elif artwork:
        parts.append(f"{START}\n{picture(facts, paths=artwork)}\n{END}")
    if facts.usage_example:
        parts.append(f"## {copy.example}\n\n{facts.usage_example}")
    if has_quick_start:
        intro = [f'<a name="quick-start"></a>\n\n## {copy.quick}']
        if flow_items:
            flow_paths = (
                (FLOW, FLOW_DARK) if len(editions) == 1
                else (f"assets/stack-readme/{facts.language}-quick-start.svg",
                      f"assets/stack-readme/{facts.language}-quick-start-dark.svg")
            )
            if (flow_block := add_flow_pair(out, flow_items, style, copy.quick, flow_paths)) is not None:
                intro.append(flow_block)
        if facts.agent_install:
            intro.append(agent_install_section(facts))
            if facts.quick_start or quick:
                intro.append(f"### {INSTALL_COPY[facts.language][6]}")
        if facts.quick_start:
            intro.append(facts.quick_start)
        elif quick:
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


def custom_hero(repo: Repo, art: HeroArt, dark: bool) -> str:
    """Read project-authored SVG art and mark the deployed copy as generated."""
    source = art.dark if dark else art.light
    content = repo.read_bytes(source, 512 * 1024)
    if content is None:
        raise InputError(f"缺少 [hero_art] 声明的 SVG 插画：{source}。")
    try:
        text = content.decode("utf-8-sig").lstrip()
    except UnicodeError as error:
        raise InputError(f"{source} 不是 UTF-8 文本的 SVG。") from error
    return text if text.startswith(GENERATED) else f"{GENERATED}\n{text}"


def compose(repo: Repo, facts: Facts, style: str, mode: str, original: str, *,
            illustrate: bool = False, redraw: bool = False) -> Bundle:
    output = Bundle(notices=list(facts.hints))
    quick = [command for command in facts.commands if not command.supporting]
    if mode == "art":
        if facts.hero_art:
            output.files[HERO] = custom_hero(repo, facts.hero_art, False)
            output.files[HERO_DARK] = custom_hero(repo, facts.hero_art, True)
        elif facts.hero_scene:
            output.files[HERO] = scene_cover(facts.hero_scene, style, False)
            output.files[HERO_DARK] = scene_cover(facts.hero_scene, style, True)
        elif facts.visual:
            output.files[HERO] = cover(style, kind=facts.kind, concept=facts.visual, labels=facts.visual_labels,
                                       before=facts.visual_before, after=facts.visual_after)
            output.files[HERO_DARK] = cover(style, dark=True, kind=facts.kind, concept=facts.visual,
                                            labels=facts.visual_labels,
                                            before=facts.visual_before, after=facts.visual_after)
        else:
            output.files[HERO] = hero(facts, style)
        flow_items = resolve_flow_items(facts, quick)
        if flow_items:
            add_flow_pair(output, flow_items, style, COPY[facts.language].quick, (FLOW, FLOW_DARK))
        return output
    def add_cover(paths: tuple[str, str], presentation: Facts) -> None:
        for path, dark in zip(paths, (False, True)):
            if presentation.hero_art:
                output.files[path] = custom_hero(repo, presentation.hero_art, dark)
            elif presentation.hero_scene:
                output.files[path] = scene_cover(presentation.hero_scene, style, dark)
            else:
                output.files[path] = cover(style, dark, kind=presentation.kind, concept=presentation.visual,
                                           labels=presentation.visual_labels,
                                           before=presentation.visual_before, after=presentation.visual_after)

    readme = facts.readme or "README.md"
    output.readme_name = readme
    if mode == "beautify":
        document = original
        existing = hero_paths(original)
        if redraw or (illustrate and not existing and not first_screen_image(original)):
            paths = (HERO, HERO_DARK)
            add_cover(paths, facts)
            document, embedded = decorate(original, picture(facts, paths=paths))
            if not embedded:
                for path in paths:
                    output.preview_assets[path] = output.files.pop(path).encode("utf-8")
                output.notices.append("保留现有首屏图片；替换候选 SVG 只输出到预览目录。")
        elif existing:
            output.notices.append("沿用现有首图；需要重绘时加 --redraw。")
        output.files[readme] = refresh_version(document, facts.version)
        output.editions.add(readme)
    else:
        versions = {}
        for code in facts.languages:
            localized = localize(facts, code, repo)
            if localized is None:
                output.notices.append(f"{COPY[code].native} 缺少完整译文，没有生成该语言版本。")
            else:
                versions[code] = localized
        if not versions:
            versions[facts.language] = localize(facts, facts.language, repo)
        for presentation in (facts, *versions.values()):
            if presentation.proof is None or presentation.proof.path in output.preview_assets:
                continue
            path = presentation.proof.path
            image = repo.read_bytes(path, 4 * 1024 * 1024)
            if not image or not image.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"RIFF")) or (
                image.startswith(b"RIFF") and image[8:12] != b"WEBP"
            ):
                raise InputError(f"{path} 不是可识别的 PNG、JPEG 或 WebP 图片。")
            output.preview_assets[path] = image
        editions = {
            code: readme if i == 0 else f"README.{code}.md" for i, code in enumerate(versions)
        }
        for i, (code, presentation) in enumerate(versions.items()):
            filename = editions[code]
            paths = None
            if not presentation.proof and (illustrate or redraw or presentation.visual):
                paths = (HERO, HERO_DARK)
                if (presentation.visual_labels or presentation.visual_before) and i:
                    paths = (f"assets/stack-readme/{code}-hero.svg", f"assets/stack-readme/{code}-hero-dark.svg")
                add_cover(paths, presentation)
            output.files[filename] = new_text(presentation, style, output, editions, paths)
        output.editions.update(editions.values())
    for name in sorted(output.editions):
        for warning in check_inline_links(output.files[name], repo, set(output.files)):
            output.notices.append(f"{name}：{warning}")
    return output

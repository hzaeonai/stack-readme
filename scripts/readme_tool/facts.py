from __future__ import annotations

import json
import re
import tomllib
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field, replace
from pathlib import PurePosixPath
from urllib.parse import urlsplit

from .source import InputError, Repo
from .locales import COPY, language


METADATA = ".stack-readme.toml"
READMES = ("README.md", "readme.md", "Readme.md", "README.markdown", "readme.markdown")
KINDS = {"cli", "app", "library", "skill", "plugin", "docs", "project"}
CONCEPTS = {"readme", "search", "report", "service", "automation", "transform", "compare", "accelerate"}
LOCKS = {
    "npm": ("package-lock.json", "npm-shrinkwrap.json"),
    "pnpm": ("pnpm-lock.yaml",),
    "yarn": ("yarn.lock",),
    "bun": ("bun.lock", "bun.lockb"),
}


def plain(value: object, limit: int) -> str:
    if not isinstance(value, str):
        return ""
    return " ".join(value.split())[:limit].strip()


@dataclass(frozen=True)
class Fact:
    value: str
    ref: str


@dataclass(frozen=True)
class Command:
    label: str
    argv: tuple[str, ...]
    ref: str
    cwd: str = "."
    supporting: bool = False
    role: str = ""


@dataclass(frozen=True)
class AgentInstall:
    host: str = ""
    source: str = ""


@dataclass(frozen=True)
class Proof:
    path: str
    alt: str
    caption: str = ""


@dataclass(frozen=True)
class HeroScene:
    eyebrow: str
    title: str
    subtitle: str
    input_label: str
    input_text: str
    output_label: str
    output_text: str
    chips: tuple[str, ...] = ()


@dataclass(frozen=True)
class HeroArt:
    light: str
    dark: str
    alt: str


HERO_ART_LIMIT = 512 * 1024
HERO_ART_FORBIDDEN = {"script", "foreignobject", "iframe", "embed", "object", "audio", "video"}


def parse_hero_art(custom: dict, repo: Repo) -> HeroArt | None:
    """Parse [hero_art]: project-authored SVG artwork (light + dark) copied into the README."""
    if "hero_art" not in custom:
        return None
    raw = custom["hero_art"]
    if not isinstance(raw, dict):
        raise InputError(f"{METADATA} 的 [hero_art] 应为表格。")
    unknown = sorted(set(raw) - {"light", "dark", "alt"})
    if unknown:
        raise InputError(f"{METADATA} 的 hero_art 含未知字段：{', '.join(unknown)}。")
    alt = plain(raw.get("alt"), 240)
    if not alt:
        raise InputError(f"{METADATA} 的 [hero_art] 需要 alt，说明首图画了什么。")
    paths: list[str] = []
    for field_name in ("light", "dark"):
        value = raw.get(field_name)
        if (
            not isinstance(value, str)
            or PurePosixPath(value).suffix.lower() != ".svg"
            or not repo.exists(value)
            or not repo.readable_file(value)
        ):
            raise InputError(f"{METADATA} 的 hero_art.{field_name} 需要仓库内已有的 SVG 插画。")
        try:
            content = repo.read_bytes(value, HERO_ART_LIMIT)
        except InputError as error:
            raise InputError(f"{METADATA} 的 hero_art.{field_name} 无法读取：{error}") from error
        if content is None or len(content) == 0:
            raise InputError(f"{METADATA} 的 hero_art.{field_name} 不能为空。")
        try:
            text = content.decode("utf-8-sig").strip()
            if "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
                raise ValueError("DOCTYPE/ENTITY not allowed")
            root = ET.fromstring(text)
        except (UnicodeError, ValueError, ET.ParseError) as error:
            raise InputError(f"{METADATA} 的 hero_art.{field_name} 不是安全的独立 SVG。") from error
        if root.tag.rsplit("}", 1)[-1] != "svg" or not root.get("viewBox"):
            raise InputError(f"{METADATA} 的 hero_art.{field_name} 需要是带 viewBox 的 <svg> 插画。")
        lowered = text.lower()
        if "@import" in lowered or "javascript:" in lowered or "url(http" in lowered:
            raise InputError(f"{METADATA} 的 hero_art.{field_name} 不能引用外部脚本、样式或资源。")
        for element in root.iter():
            name = element.tag.rsplit("}", 1)[-1].lower()
            if name in HERO_ART_FORBIDDEN:
                raise InputError(f"{METADATA} 的 hero_art.{field_name} 含不允许的 <{name}> 元素。")
            for attribute, attr_value in element.attrib.items():
                local = attribute.rsplit("}", 1)[-1].lower()
                if local.startswith("on"):
                    raise InputError(f"{METADATA} 的 hero_art.{field_name} 不能绑定事件属性。")
                if local in {"href", "src"} and attr_value and not attr_value.startswith("#"):
                    raise InputError(f"{METADATA} 的 hero_art.{field_name} 只能引用插画内部资源。")
        paths.append(value)
    return HeroArt(light=paths[0], dark=paths[1], alt=alt)


@dataclass
class Facts:
    name: Fact
    kind: str = "project"
    summary: Fact | None = None
    runtime: Fact | None = None
    result: Fact | None = None
    usage_example: str = ""
    quick_start: str = ""
    license_file: str | None = None
    license_id: str | None = None
    license_manifest: str | None = None
    agent_install: AgentInstall | None = None
    version: str | None = None
    readme: str | None = None
    commands: list[Command] = field(default_factory=list)
    features: list[Fact] = field(default_factory=list)
    links: list[tuple[str, str]] = field(default_factory=list)
    hints: list[str] = field(default_factory=list)
    language: str = "zh-CN"
    translations: dict = field(default_factory=dict)
    languages: tuple[str, ...] = ("zh-CN",)
    flow: bool = False
    flow_steps: tuple[str, ...] = ()
    visual: str = ""
    visual_alt: str = ""
    visual_labels: tuple[str, str] | None = None
    visual_before: tuple[str, ...] = ()
    visual_after: tuple[str, ...] = ()
    proof: Proof | None = None
    hero_scene: HeroScene | None = None
    hero_art: HeroArt | None = None


HERO_SCENE_KEYS = {"eyebrow", "title", "subtitle", "input_label", "input_text", "output_label", "output_text", "chips"}


def parse_hero_scene(config: dict) -> HeroScene | None:
    """Parse [hero_scene]: an evidence-based product scene rendered into the README hero."""
    if "hero_scene" not in config:
        return None
    raw = config["hero_scene"]
    if not isinstance(raw, dict):
        raise InputError(f"{METADATA} 的 [hero_scene] 应为表格。")
    unknown = sorted(set(raw) - HERO_SCENE_KEYS)
    if unknown:
        raise InputError(f"{METADATA} 的 [hero_scene] 含未知字段：{', '.join(unknown)}。")

    def value(key: str, limit: int, *, required: bool = True, fallback: str = "") -> str:
        item = raw.get(key)
        if item is None:
            if required:
                raise InputError(f"{METADATA} 的 hero_scene.{key} 不能为空。")
            return fallback
        if not isinstance(item, str) or not item.strip() or "\x00" in item:
            raise InputError(f"{METADATA} 的 hero_scene.{key} 应为非空字符串。")
        text = " ".join(item.split())
        if len(text) > limit:
            raise InputError(f"{METADATA} 的 hero_scene.{key} 不能超过 {limit} 个字符。")
        return text

    chips_raw = raw.get("chips", [])
    if not isinstance(chips_raw, list) or len(chips_raw) > 4:
        raise InputError(f"{METADATA} 的 hero_scene.chips 应为不超过 4 条的事实标签数组。")
    chips: list[str] = []
    for chip in chips_raw:
        if not isinstance(chip, str) or not chip.strip() or "\x00" in chip:
            raise InputError(f"{METADATA} 的 hero_scene.chips 每条应为非空字符串。")
        text = " ".join(chip.split())
        if len(text) > 28:
            raise InputError(f"{METADATA} 的 hero_scene.chips 每条不能超过 28 个字符。")
        chips.append(text)
    return HeroScene(
        eyebrow=value("eyebrow", 40),
        title=value("title", 36),
        subtitle=value("subtitle", 100),
        input_label=value("input_label", 20, required=False, fallback="实际输入"),
        input_text=value("input_text", 140),
        output_label=value("output_label", 20, required=False, fallback="实际结果"),
        output_text=value("output_text", 140),
        chips=tuple(chips),
    )


def obj(value: object) -> dict:
    return value if isinstance(value, dict) else {}


def proof_path(value: object, repo: Repo, field_name: str) -> str:
    if (not isinstance(value, str) or PurePosixPath(value).suffix.lower() not in {".png", ".webp", ".jpg", ".jpeg"}
            or not repo.exists(value) or not repo.readable_file(value)):
        raise InputError(f"{METADATA} 的 {field_name} 需要已有的仓库内图片（PNG、WebP 或 JPEG）。")
    return value


def scene_labels(value: object) -> tuple[str, str] | None:
    if not isinstance(value, list) or len(value) != 2:
        return None
    label, result = (plain(item, 28) for item in value)
    return (label, result) if label and result else None


def parse_flow_steps(value: object) -> tuple[str, ...]:
    if not isinstance(value, list) or not 2 <= len(value) <= 3:
        raise InputError(f"{METADATA} 的 flow_steps 应包含 2～3 条非空步骤文本。")
    steps = [plain(item, 68) for item in value]
    if any(not step for step in steps):
        raise InputError(f"{METADATA} 的 flow_steps 每条步骤均不能为空。")
    return tuple(steps)


def parse_visual_points(value: object, field_name: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not 2 <= len(value) <= 4:
        raise InputError(f"{METADATA} 的 {field_name} 应包含 2～4 条非空对比要点。")
    points = [plain(item, 36) for item in value]
    if any(not item for item in points):
        raise InputError(f"{METADATA} 的 {field_name} 每条要点均不能为空。")
    return tuple(points)


def normalize_https_repo_url(raw: str) -> str:
    candidate = raw.strip()
    if not candidate:
        return ""
    if candidate.startswith("git+https://"):
        candidate = candidate[4:]
    elif candidate.startswith("ssh://"):
        parsed = urlsplit(candidate)
        if parsed.hostname and parsed.path.strip("/"):
            candidate = f"https://{parsed.hostname}/{parsed.path.lstrip('/')}"
        else:
            return ""
    elif not candidate.startswith(("https://", "http://")) and re.fullmatch(
        r"(?:[A-Za-z0-9_.-]+@)?[A-Za-z0-9.-]+:(?!//)[A-Za-z0-9._/-]+", candidate
    ):
        host_part, path_part = candidate.split(":", 1)
        host = host_part.split("@", 1)[-1]
        candidate = f"https://{host}/{path_part.lstrip('/')}"
    if candidate.endswith(".git"):
        candidate = candidate[:-4]
    candidate = candidate.rstrip("/")
    url = urlsplit(candidate)
    if (
        url.scheme != "https" or not url.hostname or not url.path.strip("/")
        or url.username is not None or url.password is not None or url.query or url.fragment
        or len(candidate) > 300 or not re.fullmatch(r"https://[A-Za-z0-9._:/~%+-]+", candidate)
    ):
        return ""
    return candidate


def git_origin_url(repo: Repo) -> str:
    if repo.archive is not None:
        return ""
    cfg = repo.path / ".git" / "config"
    try:
        if cfg.is_symlink() or not cfg.is_file() or cfg.stat().st_size > 65536:
            return ""
        text = cfg.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    in_origin = False
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            in_origin = line.lower() == '[remote "origin"]'
            continue
        if in_origin:
            match = re.match(r"url\s*=\s*(.+)$", line, re.IGNORECASE)
            if match:
                return normalize_https_repo_url(match.group(1))
    return ""


def manifest(repo: Repo, name: str) -> dict:
    text = repo.read(name)
    if text is None:
        return {}
    try:
        data = json.loads(text) if name.endswith(".json") else tomllib.loads(text)
    except (ValueError, RecursionError) as e:
        raise InputError(f"{name} 的语法无效，请先修正。") from e
    if not isinstance(data, dict):
        raise InputError(f"{name} 应包含对象。")
    return data


def heading(text: str) -> str:
    # Existing headings are a project name candidate, not evidence for any feature.
    top = text.lstrip("\ufeff")
    if top.startswith(("---\n", "---\r\n")):
        end = re.search(r"(?m)^---\r?$", top[4:]) if top.startswith("---\n") else re.search(
            r"(?m)^---\r?$", top[5:]
        )
        if end is None:
            return ""
        first = top.find("\n") + 1
        top = top[first + end.end():]
    for line in top.splitlines()[:20]:
        if line.lstrip().startswith(("```", "~~~")):
            return ""
        if line.startswith("# "):
            name = line[2:].strip(" #")
            if name and not any(c in name for c in "<>[]`"):
                return plain(name, 90)
    return ""


def obvious_node_entry(script: str) -> str | None:
    # Only recognize the simple forms we can check without interpreting shell.
    match = re.fullmatch(r"(?:node|tsx|ts-node) +(['\"]?)([\w./@-]+\.(?:mjs|cjs|js|ts|mts|cts))\1"
                         r"(?: +[\w./@=-]+)*", script.strip())
    return match[2].removeprefix("./") if match else None


def node_commands(repo: Repo, package: dict, facts: Facts) -> list[Command]:
    locks = {key: next((p for p in paths if repo.readable_file(p)), "")
             for key, paths in LOCKS.items()}
    detected = [key for key, path in locks.items() if path]
    raw = plain(package.get("packageManager"), 60)
    match = re.fullmatch(r"(npm|pnpm|yarn|bun)@[^\s@]+", raw)
    selected = match[1] if match else (detected[0] if not raw and len(detected) == 1 else "")
    scripts = obj(package.get("scripts"))
    if (
        len(detected) > 1 or (raw and not match)
        or (selected and detected and selected not in detected)
    ):
        facts.hints.append("包管理器或锁文件有冲突，未生成 Node.js 命令。")
        return []
    if not selected:
        if scripts:
            facts.hints.append("包管理器未声明且没有唯一锁文件，未生成 Node.js 命令。")
        return []
    def has_script(name: str) -> bool:
        script = scripts.get(name)
        if not isinstance(script, str) or not script.strip():
            return False
        entry = obvious_node_entry(script)
        if entry is None:
            return True
        try:
            exists = repo.readable_file(entry)
        except InputError:
            exists = False
        if not exists:
            facts.hints.append(f"检测到 {name} 脚本，但它直接引用的入口文件不存在或不在仓库内。")
        return exists

    start = next((name for name in ("dev", "start") if has_script(name)), None)
    commands = []
    if start and locks[selected]:
        installs = {"npm": ("npm", "ci"), "pnpm": ("pnpm", "install", "--frozen-lockfile")}
        if selected in installs:
            commands.append(Command("安装项目依赖", installs[selected], locks[selected], role="install"))
    if start:
        commands.append(Command("运行项目", (selected, "run", start), f"package.json#scripts.{start}", role="run"))
    test = scripts.get("test")
    if isinstance(test, str) and "no test specified" not in test.lower() and has_script("test"):
        commands.append(Command("运行项目声明的测试", (selected, "run", "test"),
                                "package.json#scripts.test", supporting=True, role="test"))
    return commands


def declared_commands(repo: Repo, values: object) -> list[Command]:
    if not isinstance(values, list):
        raise InputError(f"{METADATA} 中 commands 应为数组。")
    commands = []
    for i, value in enumerate(values[:10]):
        item = obj(value)
        raw_label = item.get("label")
        label = plain(raw_label, 64)
        argv = item.get("argv")
        cwd = item.get("cwd", ".")
        supporting = item.get("supporting", False)
        if (
            not label or not isinstance(argv, list) or not argv
            or len(argv) > 24 or not isinstance(cwd, str) or not isinstance(supporting, bool)
            or not all(isinstance(a, str) and len(a) <= 240 and
                       not any(ord(c) < 32 or ord(c) == 127 for c in a) for a in argv)
            or re.search(r"\s", argv[0]) or not argv[0]
        ):
            raise InputError(f"{METADATA} 中第 {i+1} 条命令格式无效。")
        if cwd != "." and not repo.exists(cwd):
            raise InputError(f"{METADATA} 中第 {i+1} 条命令的目录找不到。")
        if cwd != ".":
            is_folder = cwd in repo.dirs if repo.archive is not None else repo.local_path(cwd).is_dir()
            if not is_folder:
                raise InputError(f"{METADATA} 中第 {i+1} 条命令的工作目录不是文件夹。")
        local = argv[0] if argv[0].startswith("./") else None
        if argv[0] in {"python", "python3", "node", "bash", "sh"} and len(argv) > 1:
            if argv[1].endswith((".py", ".mjs", ".cjs", ".js", ".sh")) and not argv[1].startswith("-"):
                local = argv[1]
        if local:
            path = (PurePosixPath(cwd) / local).as_posix()
            if not repo.readable_file(path):
                raise InputError(f"{METADATA} 中第 {i+1} 条命令引用的入口文件不存在。")
        if len(argv) > 2 and argv[0] in LOCKS and argv[1] == "run":
            package = manifest(repo, (PurePosixPath(cwd) / "package.json").as_posix())
            target = obj(package.get("scripts")).get(argv[2])
            if not isinstance(target, str) or not target.strip():
                raise InputError(f"{METADATA} 中第 {i+1} 条命令引用的项目脚本不存在。")
        commands.append(Command(label, tuple(argv), f"{METADATA}#commands[{i}]", cwd, supporting))
    if len(values) > 10:
        raise InputError(f"{METADATA} 最多接受 10 条命令。")
    return commands


def markdown_block(field: str, value: object) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > 4000 or "\x00" in value:
        raise InputError(f"{METADATA} 的 {field} 应为非空 Markdown 文本（最多 4000 字符）。")
    return value.strip()


def agent_entry(
    repo: Repo,
    kind: str,
    dsh: bool,
    config: dict,
    *,
    has_plugin: bool = False,
    fallback_source: str = "",
) -> AgentInstall | None:
    if "agent_install" not in config:
        if dsh:
            return AgentInstall("DeepSeek Harness", fallback_source)
        if has_plugin:
            return AgentInstall("Antigravity", fallback_source)
        if kind == "skill" and repo.readable_file("SKILL.md"):
            return AgentInstall("", fallback_source)
        return None
    setting = config["agent_install"]
    if setting is False:
        return None
    if not isinstance(setting, dict) or not setting.keys() <= {"host", "source"}:
        raise InputError(f"{METADATA} 的 agent_install 应为表格或 false。")
    host = plain(setting.get("host"), 80) or ("DeepSeek Harness" if dsh else ("Antigravity" if has_plugin else ""))
    raw_source = setting.get("source", "")
    if not isinstance(raw_source, str):
        raise InputError(f"{METADATA} 的 agent_install.source 应为真实的 HTTPS 项目地址。")
    if raw_source:
        source = normalize_https_repo_url(raw_source) if raw_source.startswith("https://") else ""
        if not source:
            raise InputError(f"{METADATA} 的 agent_install.source 应为真实的 HTTPS 项目地址。")
    else:
        source = fallback_source
    return AgentInstall(host, source)


def collect(repo: Repo, original: str, readme: str | None, name: str = "", summary: str = "",
            purpose_only: bool = False, requested_languages: str = "", metadata: dict | None = None) -> Facts:
    custom = manifest(repo, METADATA) if metadata is None else metadata
    config = obj(custom.get("readme"))
    # Decoration may still use a title/description from manifests, but does not
    # let broken optional project metadata prevent a presentation-only edit.
    node, py, plugin_data, plugin_path = {}, {}, {}, ""
    notes = []
    for filename in ("package.json", "pyproject.toml"):
        try:
            data = manifest(repo, filename)
        except InputError as error:
            if not purpose_only:
                notes.append(str(error))
            data = {}
        if filename == "package.json":
            node = data
        else:
            py = data
    for candidate in ("plugin.json", "plugin/plugin.json"):
        if repo.readable_file(candidate):
            try:
                plugin_data = manifest(repo, candidate)
                plugin_path = candidate
                break
            except InputError as error:
                if not purpose_only:
                    notes.append(str(error))
    project = obj(py.get("project"))
    patch = obj(obj(node.get("dsh")).get("bundle")).get("patch")
    dsh_bundle = False
    if isinstance(patch, str):
        try:
            dsh_bundle = repo.readable_file(patch.removeprefix("./"))
        except InputError:
            pass
    heading_name = heading(original)
    named = next(
        Fact(value, ref) for value, ref in [
            (plain(name, 90), "用户输入"),
            (plain(config.get("name"), 90), f"{METADATA}#readme.name"),
            (heading_name, readme or "README"),
            (plain(plugin_data.get("displayName"), 90), f"{plugin_path}#displayName"),
            (plain(plugin_data.get("name"), 90), f"{plugin_path}#name"),
            (plain(node.get("name"), 90), "package.json#name"),
            (plain(project.get("name"), 90), "pyproject.toml#project.name"),
            (plain(repo.path.stem if repo.archive is not None else repo.path.name, 90) or "Project",
             "输入名称"),
        ] if value
    )
    summary_fact = next(
        (Fact(value, ref) for value, ref in [
            (plain(summary, 240), "用户输入"),
            (plain(config.get("summary"), 240), f"{METADATA}#readme.summary"),
            (plain(plugin_data.get("description"), 240), f"{plugin_path}#description"),
            (plain(node.get("description"), 240), "package.json#description"),
            (plain(project.get("description"), 240), "pyproject.toml#project.description"),
        ] if value),
        None,
    )
    kind = plain(config.get("kind"), 24)
    if kind and kind not in KINDS:
        raise InputError(f"{METADATA} 的 kind 仅支持 {', '.join(sorted(KINDS))}。")
    if not kind:
        if dsh_bundle or plugin_path:
            kind = "plugin"
        elif repo.readable_file("SKILL.md"):
            kind = "skill"
        elif obj(project.get("scripts")) or node.get("bin"):
            kind = "cli"
        elif any(k in obj(node.get("scripts")) for k in ("dev", "start")):
            kind = "app"
        elif project or node.get("exports") or node.get("main"):
            kind = "library"
        elif repo.exists("docs"):
            kind = "docs"
        else:
            kind = "project"
    facts = Facts(named, kind, summary_fact, readme=readme, hints=notes)
    base = language(config.get("language", "zh-CN"))
    declared = config.get("languages", [])
    if not isinstance(declared, list):
        raise InputError("readme.languages 应为语言数组。")
    selection = requested_languages.split(",") if requested_languages else [base, *declared]
    facts.languages = tuple(dict.fromkeys(language(code) for code in selection))
    facts.language = base
    facts.translations = obj(custom.get("locales"))
    if not isinstance(config.get("flow", False), bool):
        raise InputError("readme.flow 应为 true 或 false。")
    facts.flow = config.get("flow", False)
    if "flow_steps" in config:
        facts.flow_steps = parse_flow_steps(config["flow_steps"])
    visual = config.get("visual", "")
    if visual != "" and (not isinstance(visual, str) or visual not in CONCEPTS):
        raise InputError(f"readme.visual 应留空或从 {', '.join(sorted(CONCEPTS))} 中选择。")
    facts.visual = visual
    facts.visual_alt = plain(config.get("visual_alt"), 200)
    if "visual_labels" in config:
        facts.visual_labels = scene_labels(config["visual_labels"])
        if not facts.visual or facts.visual_labels is None:
            raise InputError("readme.visual_labels 需要一个插图场景和两条非空标签（输入、结果）。")
    if "visual_before" in config or "visual_after" in config:
        if facts.visual not in {"compare", "transform"}:
            raise InputError("readme.visual_before / visual_after 需要配合 visual = \"compare\" 或 \"transform\" 使用。")
        if "visual_before" not in config or "visual_after" not in config:
            raise InputError("readme.visual_before 与 readme.visual_after 必须成对提供。")
        facts.visual_before = parse_visual_points(config["visual_before"], "visual_before")
        facts.visual_after = parse_visual_points(config["visual_after"], "visual_after")
    license_text = ""
    for candidate in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "COPYING.md", "COPYING.txt", "UNLICENSE"):
        path = repo.root_file((candidate,))
        if not path:
            continue
        try:
            license_text = (repo.read(path, 131072) or "").lstrip("\ufeff").strip()
        except InputError:
            continue
        if license_text:
            facts.license_file = path
            break
    collect_license(facts, license_text, node, project)
    versions = {plain(d.get("version"), 32) for d in (node, project, plugin_data)} - {""}
    if len(versions) == 1:
        value = versions.pop()
        if re.fullmatch(r"(?:v)?\d[\w.+-]*", value, re.ASCII):
            facts.version = value.removeprefix("v")
    if purpose_only:
        return facts
    if "proof" in custom:
        row = obj(custom["proof"])
        path = proof_path(row.get("path"), repo, "proof.path")
        alt = plain(row.get("alt"), 200)
        if not alt:
            raise InputError(f"{METADATA} 的 [proof] 需要 alt。")
        facts.proof = Proof(path, alt, plain(row.get("caption"), 240))
    if "hero_art" in custom:
        facts.hero_art = parse_hero_art(custom, repo)
        if facts.hero_art and not facts.visual_alt:
            facts.visual_alt = facts.hero_art.alt
    if "hero_scene" in custom:
        facts.hero_scene = parse_hero_scene(custom)
    raw_plugin_repo = plugin_data.get("repository")
    if isinstance(raw_plugin_repo, dict):
        raw_plugin_repo = raw_plugin_repo.get("url")
    plugin_repo_url = normalize_https_repo_url(raw_plugin_repo) if isinstance(raw_plugin_repo, str) else ""
    fallback_source = plugin_repo_url or git_origin_url(repo)
    facts.agent_install = agent_entry(
        repo, kind, dsh_bundle, custom, has_plugin=bool(plugin_path), fallback_source=fallback_source
    )
    for key in ("usage_example", "quick_start"):
        if key in config:
            setattr(facts, key, markdown_block(key, config[key]))
    result = plain(config.get("result"), 240)
    facts.result = Fact(result, f"{METADATA}#readme.result") if result else None
    features = config.get("features", [])
    if not isinstance(features, list) or len(features) > 6 or any(not plain(v, 160) for v in features):
        raise InputError(f"{METADATA} 的 readme.features 应为不超过 6 条能力说明的数组。")
    facts.features = [Fact(plain(value, 160), f"{METADATA}#readme.features[{i}]")
                      for i, value in enumerate(features)]
    links = custom.get("links", [])
    if not isinstance(links, list) or len(links) > 12:
        raise InputError(f"{METADATA} 的 links 应为不超过 12 项的数组。")
    for item in links:
        label, path = plain(obj(item).get("label"), 48), obj(item).get("path")
        if not label or not isinstance(path, str) or not repo.exists(path):
            raise InputError(f"{METADATA} 包含无效的本地文档链接。")
        facts.links.append((label, path))
    explicit_runtime = plain(config.get("runtime"), 80)
    if explicit_runtime:
        facts.runtime = Fact(explicit_runtime, f"{METADATA}#readme.runtime")
    if node and py and "commands" not in custom:
        facts.hints.append("检测到多个项目清单，未选择单一启动路径；可声明实际入口。")
    elif node and "commands" not in custom:
        version = plain(obj(node.get("engines")).get("node"), 80)
        if not facts.runtime and version:
            facts.runtime = Fact(f"Node.js {version}", "package.json#engines.node")
        facts.commands = node_commands(repo, node, facts)
    elif py:
        version = plain(project.get("requires-python"), 80)
        if not facts.runtime and version:
            facts.runtime = Fact(f"Python {version}", "pyproject.toml#project.requires-python")
        build = obj(py.get("build-system"))
        if "commands" not in custom and project.get("name") and build.get("build-backend"):
            facts.commands = [Command("在当前 Python 环境安装项目", ("python", "-m", "pip", "install", "."),
                                      "pyproject.toml#build-system.build-backend", role="install")]
    if "commands" in custom:
        facts.commands = declared_commands(repo, custom["commands"])
    if not facts.summary:
        facts.hints.append("未确认项目用途；正文没有补写功能。可用 --summary 补一句项目简介。")
    if not facts.quick_start and not facts.agent_install and not any(not c.supporting for c in facts.commands):
        facts.hints.append("未确认快速开始命令；不会生成猜测的安装、启动或配置说明。")
    elif not facts.quick_start and facts.commands and facts.commands[0].ref == "pyproject.toml#build-system.build-backend":
        facts.hints.append("只确认了 Python 安装入口；如需首次使用示例，可声明实际命令。")
    return facts


def collect_license(facts: Facts, text: str, node: dict, project: dict) -> None:
    # Treat manifest strings as declarations. An actual license file is a separate fact.
    declarations = {
        path: value.strip()
        for path, value in (("package.json", node.get("license")), ("pyproject.toml", project.get("license")))
        if isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.+-]{1,48}", value.strip())
        and not value.upper().startswith("LICENSEREF-")
    }
    candidates = set(declarations.values())
    spdx = re.search(r"(?m)^SPDX-License-Identifier:[ \t]*([A-Za-z0-9.+-]+)[ \t]*$", text)
    identified = spdx[1] if spdx else None
    if not identified:
        top = " ".join(text.split())[:300].lower()
        if top.startswith("mit license") and "permission is hereby granted, free of charge" in text.lower():
            identified = "MIT"
        elif top.startswith("apache license version 2.0"):
            identified = "Apache-2.0"
        elif top.startswith("mozilla public license version 2.0"):
            identified = "MPL-2.0"
    if identified:
        candidates.add(identified)
    if len(candidates) > 1:
        facts.hints.append("许可证证据不一致，不展示协议缩写；请核对许可证文件和清单。")
        return
    if facts.license_file:
        facts.license_id = identified
    elif candidates:
        identifier = next(iter(candidates))
        if identifier.upper() not in {"UNLICENSED", "NONE", "UNKNOWN", "NOASSERTION", "PROPRIETARY"}:
            facts.license_id = identifier
            facts.license_manifest = next(iter(declarations))
            facts.hints.append(f"许可证 {identifier} 仅来自 {facts.license_manifest}；未找到独立许可证文件。")


def localize(facts: Facts, code: str, repo: Repo) -> Facts | None:
    """Localize the presentation; keep command arguments and link destinations shared."""
    copy = COPY[code]
    if code == facts.language:
        commands = [replace(c, label=getattr(copy, c.role)) if c.role else c for c in facts.commands]
        return replace(facts, commands=commands)
    translated = obj(facts.translations.get(code))
    updates = {}
    if facts.visual_alt and not facts.proof and not facts.hero_art:
        alt = plain(translated.get("visual_alt"), 200)
        if not alt:
            return None
        updates["visual_alt"] = alt
    if facts.visual_labels and not facts.proof:
        labels = scene_labels(translated.get("visual_labels"))
        if labels is None:
            return None
        updates["visual_labels"] = labels
    if facts.visual_before and facts.visual_after and not facts.proof:
        raw_before = translated.get("visual_before")
        raw_after = translated.get("visual_after")
        if (not isinstance(raw_before, list) or not isinstance(raw_after, list)
                or not 2 <= len(raw_before) <= 4 or not 2 <= len(raw_after) <= 4):
            return None
        tr_before = tuple(plain(item, 36) for item in raw_before)
        tr_after = tuple(plain(item, 36) for item in raw_after)
        if any(not item for item in tr_before) or any(not item for item in tr_after):
            return None
        updates["visual_before"] = tr_before
        updates["visual_after"] = tr_after
    if facts.proof:
        proof = obj(translated.get("proof"))
        alt, caption = plain(proof.get("alt"), 200), plain(proof.get("caption"), 240)
        if not alt or (facts.proof.caption and not caption):
            return None
        path = proof_path(proof.get("path", facts.proof.path), repo, f"locales.{code}.proof.path")
        updates["proof"] = Proof(path, alt, caption)
    for key in ("usage_example", "quick_start"):
        if getattr(facts, key):
            if key not in translated:
                return None
            updates[key] = markdown_block(key, translated[key])
    if facts.flow_steps:
        raw_steps = translated.get("flow_steps")
        if not isinstance(raw_steps, list) or len(raw_steps) != len(facts.flow_steps):
            return None
        translated_steps = tuple(plain(item, 48) for item in raw_steps)
        if any(not step for step in translated_steps):
            return None
        updates["flow_steps"] = translated_steps
    for field_name in ("summary", "result"):
        original = getattr(facts, field_name)
        value = plain(translated.get(field_name), 240)
        if original and not value:
            return None
        if original:
            updates[field_name] = Fact(value, f"{METADATA}#locales.{code}.{field_name}")
    manual = [c for c in facts.commands if not c.role]
    arrays = {}
    for field_name, originals, limit in (
        ("features", facts.features, 160), ("command_labels", manual, 64), ("link_labels", facts.links, 48)
    ):
        values = translated.get(field_name, [])
        if not isinstance(values, list) or len(values) != len(originals):
            return None
        values = [plain(value, limit) for value in values]
        if not all(values):
            return None
        arrays[field_name] = values
    if (name := plain(translated.get("name"), 90)):
        updates["name"] = Fact(name, f"{METADATA}#locales.{code}.name")
    paths = translated.get("link_paths", [path for _, path in facts.links])
    if (not isinstance(paths, list) or len(paths) != len(facts.links)
        or any(not isinstance(path, str) or not repo.exists(path) for path in paths)):
        return None
    labels = iter(arrays["command_labels"])
    return replace(
        facts, language=code, **updates,
        commands=[replace(c, label=getattr(copy, c.role) if c.role else next(labels)) for c in facts.commands],
        features=[Fact(value, f"{METADATA}#locales.{code}.features") for value in arrays["features"]],
        links=list(zip(arrays["link_labels"], paths)),
    )

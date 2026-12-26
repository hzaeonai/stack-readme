from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from html import escape

from .facts import Command, Facts, HeroScene


GENERATED = "<!-- stack-readme:generated -->"
SYSTEM = "system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, monospace"


@dataclass(frozen=True)
class Palette:
    bg: str
    ink: str
    muted: str
    accent: str
    panel: str
    line: str
    secondary: str


STYLES = {
    "studio": Palette("#F4F7FB", "#182239", "#465773", "#465BDD", "#171F38", "#C3CEE1", "#79ADEA"),
    "terminal": Palette("#0E1921", "#F3F8F1", "#AAC0BA", "#85EDB1", "#162B31", "#3B5453", "#F7CF83"),
    "blueprint": Palette("#EAF3FA", "#15304A", "#48667D", "#225FAA", "#D9E8F6", "#A8C3DB", "#E98652"),
}
KIND_LABELS = {"cli": "CLI TOOL", "app": "APPLICATION", "library": "LIBRARY", "skill": "AGENT SKILL",
               "plugin": "AGENT PLUGIN", "docs": "DOCUMENTATION", "project": "PROJECT"}


def look(kind: str, requested: str) -> str:
    return requested if requested != "auto" else {
        "cli": "terminal", "app": "blueprint", "library": "blueprint",
    }.get(kind, "studio")


def width(text: str) -> float:
    total = 0.0
    for c in text:
        if unicodedata.combining(c):
            continue
        if unicodedata.east_asian_width(c) in {"W", "F"}:
            total += 1
        elif c in "MW@%":
            total += 0.87
        elif c in "il.,': |":
            total += 0.33
        else:
            total += 0.65
    return total


def wrap(text: str, budget: float, rows: int) -> list[str]:
    out = []
    remaining = text
    while remaining and len(out) < rows:
        if width(remaining) <= budget:
            out.append(remaining)
            break
        stop = next(i for i in range(1, len(remaining) + 1) if width(remaining[:i]) > budget) - 1
        if len(out) == rows - 1:
            while stop > 0 and width(remaining[:stop] + "…") > budget:
                stop -= 1
            out.append(remaining[:stop].rstrip() + "…")
            break
        word = max(remaining.rfind(sep, 0, stop + (sep == " ")) + 1
                   for sep in (" ", "-", "_", "/", "，", "、", "；", "：", "。", "·"))
        cut = word if word > stop // 2 and word <= stop else stop
        out.append(remaining[:cut].rstrip())
        remaining = remaining[cut:].lstrip()
    return out


def frame(w: int, h: int, title: str, desc: str, content: str) -> str:
    return (
        f'{GENERATED}\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" '
        f'role="img" aria-labelledby="title description">\n'
        f'<title id="title">{escape(title)}</title><desc id="description">{escape(desc)}</desc>\n'
        f'{content}\n</svg>\n'
    )


def studio_art(p: Palette) -> str:
    return f"""
    <g transform="translate(654 28)">
      <defs><pattern id="dots" width="20" height="20" patternUnits="userSpaceOnUse">
        <circle cx="10" cy="10" r="1.2" fill="{p.secondary}" opacity=".35"/>
      </pattern></defs>
      <rect width="360" height="294" rx="10" fill="{p.panel}"/>
      <rect x="12" y="12" width="336" height="270" rx="7" fill="url(#dots)"/>
      <rect x="139" y="75" width="161" height="148" rx="10" fill="{p.accent}"/>
      <rect x="59" y="52" width="167" height="158" rx="10" fill="{p.panel}" stroke="{p.secondary}" stroke-width="2"/>
      <path d="m107 94-14 12 14 12m27-30-13 36m27-30 14 12-14 12" fill="none"
        stroke="{p.secondary}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M92 150h99m-99 17h67m-67 17h82M246 170h33m-33 16h24m-24 16h33"
        fill="none" stroke="{p.bg}" opacity=".75" stroke-width="3" stroke-linecap="round"/>
    </g>"""


def terminal_art(p: Palette) -> str:
    return f"""
    <g transform="translate(650 32)">
      <path d="M26 240V58a15 15 0 0115-15h272a15 15 0 0115 15v182z" fill="{p.panel}" stroke="{p.line}" stroke-width="2"/>
      <path d="M26 82h302M58 104v104M298 104v104" fill="none" stroke="{p.line}"/>
      <circle cx="53" cy="62" r="4" fill="{p.accent}"/><circle cx="67" cy="62" r="4" fill="{p.secondary}"/>
      <circle cx="81" cy="62" r="4" fill="{p.line}"/>
      <path d="M85 118l22 20-22 20m39 12h39" fill="none" stroke="{p.accent}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M181 138h28l13-19 18 45 14-25h29" fill="none" stroke="{p.secondary}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M7 244h340l-22 22H29z" fill="{p.accent}" opacity=".78"/>
      <path d="M135 244h82l-10 9h-62z" fill="{p.bg}"/>
      <path d="M346 19h10m-5-5v10M8 14h21M8 21h13" stroke="{p.accent}" stroke-width="2"/>
    </g>"""


def blueprint_art(p: Palette) -> str:
    return f"""
    <g transform="translate(652 30)">
      <defs><pattern id="grid" width="19" height="19" patternUnits="userSpaceOnUse">
        <path d="M19 0H0v19" fill="none" stroke="{p.line}" stroke-width=".75"/>
      </pattern></defs>
      <rect width="362" height="290" rx="6" fill="{p.panel}"/>
      <rect x="13" y="13" width="336" height="264" rx="3" fill="url(#grid)"/>
      <path d="M73 201l70-39 99 19 45-62m-144 43V97l68-43 76 65" fill="none" stroke="{p.accent}"
        stroke-width="2.5" stroke-dasharray="4 7"/>
      <path d="M143 85l69-38 69 38-69 38z" fill="{p.ink}"/>
      <path d="M143 85v35l69 38v-35z" fill="{p.accent}"/>
      <path d="M212 123v35l69-38V85z" fill="#4E8BC3"/>
      <path d="M64 185l48-25 48 25-48 25z" fill="{p.secondary}"/>
      <path d="M64 185v21l48 25v-21z" fill="#A75D38"/>
      <path d="M112 210v21l48-25v-21z" fill="#D77345"/>
      <path d="M219 187l48-25 48 25-48 25z" fill="{p.accent}"/>
      <path d="M219 187v22l48 25v-22z" fill="{p.ink}"/>
      <path d="M267 212v22l48-25v-22z" fill="#4E8BC3"/>
      <path d="M26 35h18m-9-9v18M318 256h18m-9-9v18" stroke="{p.accent}" stroke-width="2"/>
    </g>"""


ART = {"studio": studio_art, "terminal": terminal_art, "blueprint": blueprint_art}


def hero(facts: Facts, style: str) -> str:
    p = STYLES[style]
    name = facts.name.value
    units = width(name)
    preferred = 80 if units < 7.5 else 64
    single_line = int(538 / max(units, 1))
    heading_size = min(preferred, single_line) if single_line >= 47 else preferred
    name_rows = wrap(name, 550 / heading_size, 2)
    headline = "".join(
        f'<text x="58" y="{140 + i * 72}" font-size="{heading_size}" font-weight="800" '
        f'fill="{p.ink}" letter-spacing="-1.5">{escape(line)}</text>'
        for i, line in enumerate(name_rows)
    )
    # Prefer omitting a long artwork subtitle; the full summary remains in Markdown.
    desc = facts.summary.value if facts.summary else ""
    desc_rows = wrap(desc, 22.4, 2)
    subhead = "".join(
        f'<text x="61" y="{(197 if len(name_rows) == 1 else 249) + i * 34}" '
        f'font-size="25" font-weight="500" fill="{p.muted}">{escape(line)}</text>'
        for i, line in enumerate(desc_rows)
    )
    content = f"""
    <rect x="1" y="1" width="1046" height="348" rx="19" fill="{p.bg}" stroke="{p.line}" stroke-width="2"/>
    <path d="M28 24v302M629 29v292" stroke="{p.line}" opacity=".8"/>
    <path d="M57 306h530" stroke="{p.line}" stroke-width="1"/>
    <path d="M58 307h83" stroke="{p.accent}" stroke-width="3"/>
    <path d="M563 317h24m-12-12v24" stroke="{p.muted}" opacity=".7"/>
    <g font-family="{SYSTEM}">
      <rect x="60" y="62" width="11" height="11" rx="2" fill="{p.accent}"/>
      <text x="84" y="73" font-family="{MONO}" font-size="17" font-weight="700"
        letter-spacing="3" fill="{p.muted}">{KIND_LABELS[facts.kind]}</text>
      {headline}
      {subhead}
    </g>
    {ART[style](p)}
    """
    return frame(1048, 350, name, desc or f"{name} 的项目首图", content)


THEMES = {
    "studio": (("#F4F7FB", "#182239", "#465773", "#465BDD", "#FFFFFF", "#C3CEE1", "#368AD2"),
               ("#111827", "#E9EFFF", "#AFBED8", "#9CAEFF", "#1B2539", "#475674", "#7FCBFF")),
    "terminal": (("#EEF2EF", "#233631", "#4A655A", "#17694E", "#F8FCF9", "#AAC2B7", "#F4B660"),
                 ("#111F23", "#E7F6EE", "#A8C3B7", "#88E7BC", "#233439", "#4D6B69", "#F4BF79")),
    "blueprint": (("#EBF1FA", "#1E3657", "#486182", "#2A5E9D", "#F8FBFF", "#B1C3DC", "#EFAE71"),
                  ("#142138", "#E7F0FF", "#ADBFDD", "#92BDFE", "#22344F", "#4A6489", "#F4B982")),
}


def split_flow_step(raw: str) -> tuple[str, str]:
    for sep in (" | ", "::", "｜"):
        if sep in raw:
            head, tail = raw.split(sep, 1)
            head, tail = head.strip(), tail.strip()
            if head and tail:
                return head, tail
    return raw.strip(), ""


def flow(steps: list[Command] | tuple[str, ...] | list[str], style: str, caption: str = "首次使用流程",
         *, dark: bool = False) -> str | None:
    if not 2 <= len(steps) <= 3:
        return None
    raw_labels = [step.label if isinstance(step, Command) else str(step) for step in steps]
    parsed = [split_flow_step(label) for label in raw_labels]
    has_sub = any(sub for _, sub in parsed)
    title_budget = (13.0 if len(steps) == 2 else 9.6) if has_sub else (12.2 if len(steps) == 2 else 8.8)
    sub_budget = 21.0 if len(steps) == 2 else 14.5
    titles = [wrap(title, title_budget, 2) for title, _ in parsed]
    subs = [wrap(sub, sub_budget, 2) if sub else [] for _, sub in parsed]
    if any(not lines or lines[-1].endswith("…") for lines in titles):
        return None
    if any(lines and lines[-1].endswith("…") for lines in subs):
        return None
    bg, ink, muted, accent, paper, edge, _ = THEMES[style][dark]
    left, gap, card = (48, 64, 370) if len(steps) == 2 else (34, 42, 256)
    total = 900 if len(steps) == 2 else 920
    card_h = 162 if has_sub else 134
    canvas_h = card_h + 46
    arrow_y = 23 + card_h // 2
    content = [f'<rect x="1" y="1" width="{total-2}" height="{canvas_h-2}" rx="15" fill="{bg}" stroke="{edge}"/>']
    for i, (t_lines, s_lines) in enumerate(zip(titles, subs)):
        x = left + (card + gap) * i
        if i:
            a, b = x - gap + 8, x - 9
            content.append(f'<path d="M{a} {arrow_y}H{b}m-7-7 7 7-7 7" fill="none" '
                           f'stroke="{accent}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
        content.append(f'<rect x="{x}" y="23" width="{card}" height="{card_h}" rx="12" '
                       f'fill="{paper}" stroke="{edge}" stroke-width="1.5"/>'
                       f'<rect x="{x+20}" y="41" width="42" height="24" rx="6" fill="{accent}"/>'
                       f'<text x="{x+41}" y="58" text-anchor="middle" font-family="{MONO}" font-size="13.5" '
                       f'fill="{paper}" font-weight="700">0{i+1}</text>')
        if has_sub:
            title_y = 96
            for j, line in enumerate(t_lines):
                content.append(f'<text x="{x+20}" y="{title_y + j*26}" font-family="{SYSTEM}" '
                               f'font-size="20" font-weight="750" fill="{ink}">{escape(line)}</text>')
            sub_y = title_y + len(t_lines) * 26 + 6
            for k, sline in enumerate(s_lines):
                content.append(f'<text x="{x+20}" y="{sub_y + k*21}" font-family="{SYSTEM}" '
                               f'font-size="14" font-weight="500" fill="{muted}">{escape(sline)}</text>')
        else:
            title_y = 104 if len(t_lines) == 1 else 96
            for j, line in enumerate(t_lines):
                content.append(f'<text x="{x+20}" y="{title_y + j*30}" font-family="{SYSTEM}" '
                               f'font-size="22" font-weight="700" fill="{ink}">{escape(line)}</text>')
    return frame(total, canvas_h, caption, " → ".join(raw_labels), "\n".join(content))


# Title, accessibility description, and distinct composition per purpose.
SCENES = {
    "readme": ("Repository to README", "Repository files are composed into a README with text, an illustration, and a quick start."),
    "search": ("Search and results", "A query narrows an index to a set of matching items."),
    "report": ("Data to report", "An illustrative table and bar chart show the transformation of records into a report."),
    "service": ("Request and response", "Two lanes show a request and a response traveling between a client and a service."),
    "automation": ("Input to repeated action", "Three stations represent an input, an action, and its result."),
    "transform": ("Before and after", "Two overlapping specimens show the input and the transformed output."),
    "compare": ("Before and after comparison", "Side-by-side cards compare the previous workflow against the improved workflow."),
    "accelerate": ("Fastlane acceleration", "Fragmented slow paths pass through a focal prism and converge into sleek parallel highway beams."),
}


def render_accelerate_scene(*, dark: bool) -> tuple[int, str, str]:
    if dark:
        bg_a, bg_b = "#070B14", "#0E1629"
        grid_c = "#334155"
        slow_line = "#475569"
        slow_stop, slow_stop_bg = "#F43F5E", "#381420"
        gate_fill = "#0F1A30"
        grad_a, grad_b, grad_c = "#38BDF8", "#818CF8", "#34D399"
        glow_op = "0.34"
        track_ghost = "#1E293B"
    else:
        bg_a, bg_b = "#F8FAFC", "#EEF3FF"
        grid_c = "#CBD5E1"
        slow_line = "#94A3B8"
        slow_stop, slow_stop_bg = "#E11D48", "#FFE4E6"
        gate_fill = "#FFFFFF"
        grad_a, grad_b, grad_c = "#0284C7", "#4F46E5", "#10B981"
        glow_op = "0.22"
        track_ghost = "#E2E8F0"

    content = f"""
<defs>
  <linearGradient id="acc-bg" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="{bg_a}"/>
    <stop offset="100%" stop-color="{bg_b}"/>
  </linearGradient>
  <linearGradient id="acc-beam" gradientUnits="userSpaceOnUse" x1="424" y1="140" x2="862" y2="140">
    <stop offset="0%" stop-color="{grad_a}"/>
    <stop offset="52%" stop-color="{grad_b}"/>
    <stop offset="100%" stop-color="{grad_c}"/>
  </linearGradient>
  <linearGradient id="acc-beam-soft" gradientUnits="userSpaceOnUse" x1="500" y1="140" x2="834" y2="140">
    <stop offset="0%" stop-color="{grad_a}" stop-opacity="0.28"/>
    <stop offset="55%" stop-color="{grad_b}" stop-opacity="0.78"/>
    <stop offset="100%" stop-color="{grad_c}" stop-opacity="0.95"/>
  </linearGradient>
  <linearGradient id="acc-slow" gradientUnits="userSpaceOnUse" x1="72" y1="140" x2="420" y2="140">
    <stop offset="0%" stop-color="{slow_line}" stop-opacity="0.24"/>
    <stop offset="100%" stop-color="{slow_line}" stop-opacity="0.78"/>
  </linearGradient>
  <radialGradient id="acc-glow-c" cx="50%" cy="50%" r="34%">
    <stop offset="0%" stop-color="{grad_b}" stop-opacity="{glow_op}"/>
    <stop offset="55%" stop-color="{grad_a}" stop-opacity="0.10"/>
    <stop offset="100%" stop-color="{grad_a}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="acc-glow-e" cx="84%" cy="50%" r="26%">
    <stop offset="0%" stop-color="{grad_c}" stop-opacity="{glow_op}"/>
    <stop offset="100%" stop-color="{grad_c}" stop-opacity="0"/>
  </radialGradient>
  <pattern id="acc-dots" width="24" height="24" patternUnits="userSpaceOnUse">
    <circle cx="12" cy="12" r="1" fill="{grid_c}" opacity="0.5"/>
  </pattern>
  <filter id="acc-glow" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="8" result="blur"/>
    <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="acc-shadow" x="-25%" y="-25%" width="150%" height="150%">
    <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="{grad_b}" flood-opacity="0.28"/>
  </filter>
</defs>
<rect x="1" y="1" width="958" height="278" rx="13" fill="url(#acc-bg)"/>
<rect x="1" y="1" width="958" height="278" fill="url(#acc-dots)"/>
<rect x="1" y="1" width="958" height="278" fill="url(#acc-glow-c)"/>
<rect x="1" y="1" width="958" height="278" fill="url(#acc-glow-e)"/>
<line x1="60" y1="140" x2="900" y2="140" stroke="{track_ghost}" stroke-width="1"/>
<g fill="none" stroke="url(#acc-slow)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="6 8">
  <path d="M84 74 H176 L210 104 H308 L354 128 H420"/>
  <path d="M72 140 H148 L174 118 H266 L296 156 H376 L418 140"/>
  <path d="M92 206 H196 L228 178 H326 L364 152 H420"/>
</g>
<g>
  <circle cx="176" cy="74" r="7" fill="{slow_stop_bg}" stroke="{slow_stop}" stroke-width="1.6"/>
  <circle cx="176" cy="74" r="2.2" fill="{slow_stop}"/>
  <circle cx="266" cy="118" r="7" fill="{slow_stop_bg}" stroke="{slow_stop}" stroke-width="1.6"/>
  <circle cx="266" cy="118" r="2.2" fill="{slow_stop}"/>
  <circle cx="308" cy="104" r="5" fill="{bg_b}" stroke="{slow_line}" stroke-width="1.6"/>
  <circle cx="228" cy="178" r="7" fill="{slow_stop_bg}" stroke="{slow_stop}" stroke-width="1.6"/>
  <circle cx="228" cy="178" r="2.2" fill="{slow_stop}"/>
  <circle cx="326" cy="178" r="5" fill="{bg_b}" stroke="{slow_line}" stroke-width="1.6"/>
</g>
<g fill="none" stroke-linecap="round">
  <path d="M510 140 H822" stroke="url(#acc-beam)" stroke-width="10" opacity="0.22" filter="url(#acc-glow)"/>
  <path d="M500 124 C548 124, 560 96, 616 96 H772 C800 96, 810 124, 834 134" stroke="url(#acc-beam-soft)" stroke-width="2.6"/>
  <path d="M504 140 H828" stroke="url(#acc-beam)" stroke-width="4.5"/>
  <path d="M500 156 C548 156, 560 184, 616 184 H772 C800 184, 810 156, 834 146" stroke="url(#acc-beam-soft)" stroke-width="2.6"/>
  <line x1="628" y1="84" x2="676" y2="84" stroke="{grad_a}" stroke-width="1.5" opacity="0.55"/>
  <line x1="686" y1="196" x2="742" y2="196" stroke="{grad_c}" stroke-width="1.5" opacity="0.55"/>
</g>
<g filter="url(#acc-shadow)">
  <circle cx="464" cy="140" r="52" fill="none" stroke="url(#acc-beam)" stroke-width="1.2" opacity="0.35" stroke-dasharray="4 6"/>
  <rect x="424" y="100" width="80" height="80" rx="22" fill="{gate_fill}" stroke="url(#acc-beam)" stroke-width="2.4"/>
  <path d="M470 116 L447 144 H463 L457 164 L481 136 H465 L470 116 Z" fill="url(#acc-beam)"/>
</g>
<g>
  <circle cx="848" cy="140" r="24" fill="{grad_c}" opacity="0.16"/>
  <circle cx="848" cy="140" r="14" fill="url(#acc-beam)" filter="url(#acc-shadow)"/>
  <path d="M842.5 140.2 L846.2 143.8 L853.8 136.2" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
</g>"""
    return 280, content, SCENES["accelerate"][1]


def render_compare_scene(bg: str, ink: str, muted: str, accent: str, paper: str, edge: str, *,
                         dark: bool, labels: tuple[str, str] | None,
                         before: tuple[str, ...], after: tuple[str, ...]) -> tuple[int, str, str]:
    left_title = labels[0] if labels else "Before"
    right_title = labels[1] if labels else "After"
    b_items = before or ("Serial manual steps", "Repeated overhead")
    a_items = after or ("Batched direct flow", "Verified output")

    rows = max(len(b_items), len(a_items))
    row_h = 46
    row_gap = 12
    card_top = 34
    header_h = 72
    card_h = header_h + rows * row_h + (rows - 1) * row_gap + 26
    height = card_h + card_top * 2
    card_w = 394
    left_x, right_x = 34, 532
    mid_x = 480
    mid_y = card_top + card_h // 2

    if dark:
        canvas_a, canvas_b = "#070B14", "#0F172A"
        grid_dot = "#334155"
        left_fill, left_stroke = "#111827", "#263248"
        left_row_fill, left_row_stroke = "#161F31", "#222E44"
        bad_pill_bg, bad_pill_fg, bad_bar = "#3B1520", "#FDA4AF", "#F43F5E"
        right_fill = "#0E1729"
        right_row_fill, right_row_stroke = "#13213A", "#233A5E"
        good_pill_bg, good_pill_fg = "#0D3326", "#6EE7B7"
        grad_a, grad_b, grad_c = "#38BDF8", "#818CF8", "#34D399"
        left_text, right_text = "#94A3B8", "#F1F5F9"
        title_left, title_right = "#CBD5E1", "#FFFFFF"
        divider_l, divider_r = "#1F2937", "#1E3354"
        glow_opacity = "0.26"
        shadow_color, shadow_op = "#000000", "0.52"
    else:
        canvas_a, canvas_b = "#F8FAFC", "#EEF2FF"
        grid_dot = "#CBD5E1"
        left_fill, left_stroke = "#FFFFFF", "#DDE5F0"
        left_row_fill, left_row_stroke = "#F8FAFC", "#E9EEF6"
        bad_pill_bg, bad_pill_fg, bad_bar = "#FEE2E2", "#BE123C", "#F43F5E"
        right_fill = "#FFFFFF"
        right_row_fill, right_row_stroke = "#F3F8FF", "#D8E7FF"
        good_pill_bg, good_pill_fg = "#DCFCE7", "#047857"
        grad_a, grad_b, grad_c = "#0EA5E9", "#4F46E5", "#10B981"
        left_text, right_text = "#475569", "#0F172A"
        title_left, title_right = "#334155", "#0F172A"
        divider_l, divider_r = "#E2E8F0", "#DBEAFE"
        glow_opacity = "0.20"
        shadow_color, shadow_op = "#1E3A8A", "0.10"

    defs = f"""
<defs>
  <linearGradient id="cmp-bg" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="{canvas_a}"/>
    <stop offset="100%" stop-color="{canvas_b}"/>
  </linearGradient>
  <linearGradient id="cmp-accent" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="{grad_a}"/>
    <stop offset="52%" stop-color="{grad_b}"/>
    <stop offset="100%" stop-color="{grad_c}"/>
  </linearGradient>
  <linearGradient id="cmp-beam" x1="0%" y1="50%" x2="100%" y2="50%">
    <stop offset="0%" stop-color="{grad_a}" stop-opacity="0.1"/>
    <stop offset="50%" stop-color="{grad_b}" stop-opacity="0.95"/>
    <stop offset="100%" stop-color="{grad_c}" stop-opacity="0.95"/>
  </linearGradient>
  <radialGradient id="cmp-glow-r" cx="76%" cy="46%" r="44%">
    <stop offset="0%" stop-color="{grad_a}" stop-opacity="{glow_opacity}"/>
    <stop offset="55%" stop-color="{grad_b}" stop-opacity="0.10"/>
    <stop offset="100%" stop-color="{grad_b}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="cmp-glow-l" cx="22%" cy="52%" r="36%">
    <stop offset="0%" stop-color="{bad_bar}" stop-opacity="0.09"/>
    <stop offset="100%" stop-color="{bad_bar}" stop-opacity="0"/>
  </radialGradient>
  <pattern id="cmp-dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="11" cy="11" r="1.05" fill="{grid_dot}" opacity="0.55"/>
  </pattern>
  <filter id="cmp-shadow" x="-12%" y="-12%" width="124%" height="132%">
    <feDropShadow dx="0" dy="12" stdDeviation="14" flood-color="{shadow_color}" flood-opacity="{shadow_op}"/>
  </filter>
  <filter id="cmp-orb" x="-40%" y="-40%" width="180%" height="180%">
    <feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="{grad_b}" flood-opacity="0.45"/>
  </filter>
</defs>"""

    backdrop = f"""
<rect x="1" y="1" width="958" height="{height-2}" rx="13" fill="url(#cmp-bg)"/>
<rect x="1" y="1" width="958" height="{height-2}" rx="13" fill="url(#cmp-dots)"/>
<rect x="1" y="1" width="958" height="{height-2}" rx="13" fill="url(#cmp-glow-l)"/>
<rect x="1" y="1" width="958" height="{height-2}" rx="13" fill="url(#cmp-glow-r)"/>"""

    # Left card (BEFORE)
    left_parts = [
        f'<g filter="url(#cmp-shadow)">',
        f'<rect x="{left_x}" y="{card_top}" width="{card_w}" height="{card_h}" rx="16" '
        f'fill="{left_fill}" stroke="{left_stroke}" stroke-width="1.5"/>',
        f'<rect x="{left_x}" y="{card_top+18}" width="3.5" height="32" rx="1.75" fill="{bad_bar}" opacity="0.85"/>',
        f'<rect x="{left_x+20}" y="{card_top+20}" width="66" height="24" rx="12" fill="{bad_pill_bg}"/>',
        f'<text x="{left_x+53}" y="{card_top+36}" text-anchor="middle" font-family="{MONO}" '
        f'font-size="11" font-weight="700" letter-spacing="0.8" fill="{bad_pill_fg}">BEFORE</text>',
        f'<text x="{left_x+98}" y="{card_top+38}" font-family="{SYSTEM}" font-size="18" '
        f'font-weight="700" fill="{title_left}">{escape(wrap(left_title, 15.5, 1)[0])}</text>',
        f'<path d="M{left_x+20} {card_top+58}h{card_w-40}" stroke="{divider_l}" stroke-width="1"/>',
    ]
    for idx, text in enumerate(b_items):
        ry = card_top + header_h + idx * (row_h + row_gap)
        cx, cy = left_x + 39, ry + row_h // 2
        line = wrap(text, 20.5, 1)[0]
        left_parts.extend((
            f'<rect x="{left_x+20}" y="{ry}" width="{card_w-40}" height="{row_h}" rx="10" '
            f'fill="{left_row_fill}" stroke="{left_row_stroke}" stroke-width="1"/>',
            f'<circle cx="{cx}" cy="{cy}" r="9.5" fill="{bad_pill_bg}"/>',
            f'<path d="M{cx-3.2} {cy-3.2}l6.4 6.4m0-6.4l-6.4 6.4" fill="none" '
            f'stroke="{bad_pill_fg}" stroke-width="2" stroke-linecap="round"/>',
            f'<text x="{left_x+58}" y="{cy+5.5}" font-family="{SYSTEM}" font-size="15" '
            f'font-weight="550" fill="{left_text}">{escape(line)}</text>',
        ))
    left_parts.append("</g>")

    # Right card (AFTER - Hero focus)
    right_parts = [
        f'<g filter="url(#cmp-shadow)">',
        f'<rect x="{right_x}" y="{card_top}" width="{card_w}" height="{card_h}" rx="16" '
        f'fill="{right_fill}" stroke="url(#cmp-accent)" stroke-width="2.2"/>',
        f'<path d="M{right_x+28} {card_top+1.2}h{card_w-56}" stroke="url(#cmp-accent)" '
        f'stroke-width="2.6" stroke-linecap="round" opacity="0.9"/>',
        f'<rect x="{right_x+20}" y="{card_top+20}" width="72" height="24" rx="12" fill="{good_pill_bg}"/>',
        f'<circle cx="{right_x+33}" cy="{card_top+32}" r="3.5" fill="{grad_c}"/>',
        f'<text x="{right_x+62}" y="{card_top+36}" text-anchor="middle" font-family="{MONO}" '
        f'font-size="11" font-weight="700" letter-spacing="0.6" fill="{good_pill_fg}">AFTER</text>',
        f'<text x="{right_x+104}" y="{card_top+38}" font-family="{SYSTEM}" font-size="18.5" '
        f'font-weight="750" fill="{title_right}">{escape(wrap(right_title, 15.0, 1)[0])}</text>',
        f'<path d="M{right_x+20} {card_top+58}h{card_w-40}" stroke="{divider_r}" stroke-width="1"/>',
    ]
    for idx, text in enumerate(a_items):
        ry = card_top + header_h + idx * (row_h + row_gap)
        cx, cy = right_x + 39, ry + row_h // 2
        line = wrap(text, 20.5, 1)[0]
        right_parts.extend((
            f'<rect x="{right_x+20}" y="{ry}" width="{card_w-40}" height="{row_h}" rx="10" '
            f'fill="{right_row_fill}" stroke="{right_row_stroke}" stroke-width="1"/>',
            f'<circle cx="{cx}" cy="{cy}" r="9.5" fill="{good_pill_bg}"/>',
            f'<path d="M{cx-4} {cy+0.5}l2.8 2.8 5.2-5.6" fill="none" '
            f'stroke="{good_pill_fg}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>',
            f'<text x="{right_x+58}" y="{cy+5.5}" font-family="{SYSTEM}" font-size="15.5" '
            f'font-weight="650" fill="{right_text}">{escape(line)}</text>',
        ))
    right_parts.append("</g>")

    # Center speed bridge
    bridge = f"""
<path d="M{left_x+card_w+4} {mid_y-16}H{right_x-10}" stroke="url(#cmp-beam)" stroke-width="1.5" stroke-dasharray="4 6" opacity="0.55"/>
<path d="M{left_x+card_w+4} {mid_y}H{right_x-8}" stroke="url(#cmp-beam)" stroke-width="3" stroke-linecap="round"/>
<path d="M{left_x+card_w+4} {mid_y+16}H{right_x-10}" stroke="url(#cmp-beam)" stroke-width="1.5" stroke-dasharray="4 6" opacity="0.55"/>
<g filter="url(#cmp-orb)">
  <circle cx="{mid_x}" cy="{mid_y}" r="24" fill="url(#cmp-accent)"/>
  <circle cx="{mid_x}" cy="{mid_y}" r="20.5" fill="none" stroke="#FFFFFF" stroke-opacity="0.32" stroke-width="1.2"/>
  <path d="M{mid_x-10} {mid_y}h19m-6.5-6.5L{mid_x+9.5} {mid_y}l-6.5 6.5" fill="none"
        stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
</g>"""

    content = "\n".join((defs, backdrop, "\n".join(left_parts), "\n".join(right_parts), bridge))
    return height, content, f"{left_title} → {right_title}"


def cover(style: str, dark: bool = False, *, kind: str = "project", concept: str = "",
          labels: tuple[str, str] | None = None,
          before: tuple[str, ...] = (), after: tuple[str, ...] = ()) -> str:
    bg, ink, muted, accent, paper, edge, spark = THEMES[style][dark]

    if concept == "accelerate":
        height, content, description = render_accelerate_scene(dark=dark)
        title = SCENES["accelerate"][0]
        return frame(960, height, title, description,
                     f'<rect x=".5" y=".5" width="959" height="{height-1}" rx="14" fill="{bg}" stroke="{edge}"/>'
                     f'<defs><clipPath id="frame"><rect x="1" y="1" width="958" height="{height-2}" rx="13"/></clipPath></defs>'
                     f'<g clip-path="url(#frame)" aria-hidden="true">{content}</g>')

    if concept == "compare" or (concept == "transform" and before and after):
        height, content, description = render_compare_scene(
            bg, ink, muted, accent, paper, edge,
            dark=dark, labels=labels, before=before, after=after,
        )
        title = SCENES["compare"][0]
        return frame(960, height, title, description,
                     f'<rect x=".5" y=".5" width="959" height="{height-1}" rx="14" fill="{bg}" stroke="{edge}"/>'
                     f'<defs><clipPath id="frame"><rect x="1" y="1" width="958" height="{height-2}" rx="13"/></clipPath></defs>'
                     f'<g clip-path="url(#frame)" aria-hidden="true">{content}</g>')

    def rules(x: int, y: int, lengths: tuple[int, ...], gap: int, *, color: str = muted) -> str:
        return "".join(f'<path d="M{x} {y+i*gap}h{length}" stroke="{color}" stroke-width="4" '
                       'stroke-linecap="round"/>' for i, length in enumerate(lengths))

    def panel(x: int, y: int, w: int, h: int, radius: int = 10) -> str:
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{paper}" stroke="{edge}"/>'

    if concept == "readme":
        # The mark is a binding fold: source fragments line up with a single published page.
        height = 318
        content = f"""
<defs><pattern id="scene-grid" width="20" height="20" patternUnits="userSpaceOnUse">
  <circle cx="10" cy="10" r="1.1" fill="{edge}"/>
</pattern></defs>
<rect x="50" y="26" width="860" height="266" rx="8" fill="url(#scene-grid)" opacity=".64"/>
<path d="M92 179H391M448 179h409" stroke="{edge}" stroke-dasharray="4 8"/>
<g transform="translate(91 101) rotate(-8 112 62)">
 {panel(0,0,229,127)}
 <path d="M19 23h190" stroke="{edge}"/>
 {rules(24,45,(86,133,100,62),16)}
</g>
<g transform="translate(135 113) rotate(6 106 68)">
 {panel(0,0,237,128)}
 <path d="M20 38l-9 8 9 8m20-16 9 8-9 8m-8-21-6 26" fill="none" stroke="{accent}" stroke-width="3"/>
 {rules(64,41,(139,99),14)} {rules(18,80,(142,182,105),14)}
</g>
<g transform="translate(447 155)" fill="{accent}">
 <path d="M0 14h53l-13-13h10l21 18-21 18H40l13-13H0Z"/>
 <circle cx="-20" cy="19" r="4"/><circle cx="-36" cy="19" r="2.5"/>
</g>
<path d="M556 43h285v223H556z" fill="{accent}" opacity=".12" transform="translate(10 10)"/>
{panel(556,43,285,223,7)}
<path d="M557 78h283" stroke="{edge}"/>
<circle cx="577" cy="61" r="4" fill="{accent}"/><circle cx="591" cy="61" r="4" fill="{spark}"/>
<text x="820" y="65" font-family="{MONO}" font-size="13" fill="{muted}" text-anchor="end">README.md</text>
<path d="M584 101h8v23h-8zm14 0h105v8H598z" fill="{ink}"/>
{rules(600,122,(153,),16)}
<rect x="584" y="140" width="230" height="62" rx="5" fill="{accent}" opacity=".13"/>
<path d="M602 188l38-34 27 24 23-17 32 27Z" fill="{accent}"/>
<circle cx="686" cy="153" r="7" fill="{spark}"/>
<path d="M740 157h55m-55 13h39m-39 13h46" stroke="{accent}" stroke-width="3" stroke-linecap="round"/>
{rules(585,224,(105,165),15)}
"""
    elif concept == "report":
        height = 280
        grid = "".join(f'<path d="M{190+i*49} 64v154"/>' for i in range(5)) + "".join(
            f'<path d="M165 {87+i*24}h245"/>' for i in range(5))
        bars = "".join(f'<rect x="{557+i*47}" y="{204-h}" width="28" height="{h}" rx="3" '
                       f'fill="{spark if i==3 else accent}"/>' for i,h in enumerate((41,74,60,112,84,101)))
        content = f"""
{panel(135,51,304,179)} {panel(514,37,323,207)}
<g stroke="{edge}">{grid}</g>
<rect x="165" y="111" width="245" height="24" fill="{accent}" opacity=".19"/>
{rules(177,121,(40,),9,color=accent)} {rules(249,121,(75,),9,color=accent)}
<path d="M533 208h283m-283-42h283m-283-42h283m-283-42h283" stroke="{edge}"/>
{bars}<circle cx="476" cy="139" r="17" fill="{accent}"/>
<path d="M468 139h15m-5-5 5 5-5 5" stroke="{paper}" stroke-width="2" fill="none"/>
"""
    elif concept == "search":
        height = 256
        content = f"""
<path d="M190 72h159l80 60 95-60h159M204 202h145l80-60 95 60h222" fill="none" stroke="{edge}" stroke-dasharray="4 5"/>
{panel(78,91,804,85,43)}
<circle cx="147" cy="133" r="13" fill="none" stroke="{accent}" stroke-width="4"/>
<path d="m157 143 11 11" stroke="{accent}" stroke-width="4" stroke-linecap="round"/>
{rules(194,134,(163,),12,color=ink)}
<rect x="735" y="106" width="119" height="53" rx="26" fill="{accent}"/>
<path d="M773 132h42m-12-10 12 10-12 10" stroke="{paper}" stroke-width="3" fill="none"/>
<circle cx="429" cy="132" r="7" fill="{spark}"/>
{rules(251,71,(104,),12)}{rules(252,204,(112,),12)}{rules(581,71,(71,),12)}{rules(630,204,(112,),12)}
"""
    elif concept in {"service", "automation"}:
        height = 256
        stations = (196, 482, 768) if concept == "automation" else (196, 768)
        points = "".join(f'<circle cx="{x}" cy="128" r="48" fill="{paper}" stroke="{edge}" stroke-width="2"/>'
                         f'<rect x="{x-15}" y="113" width="30" height="30" rx="6" fill="none" stroke="{accent}" stroke-width="3"/>'
                         for x in stations)
        content = f"""
<path d="M194 128h574" stroke="{edge}" stroke-width="3"/>
{points}
<path d="M245 113h474m-13-10 13 10-13 10" fill="none" stroke="{accent}" stroke-width="2"/>
<path d="M719 146H245m13-10-13 10 13 10" fill="none" stroke="{muted}" stroke-width="2" stroke-dasharray="4 5"/>
<circle cx="376" cy="113" r="8" fill="{spark}"/><circle cx="592" cy="146" r="7" fill="{accent}"/>
<path d="M62 53h36m-18-18v36M860 189h36m-18-18v36" stroke="{edge}"/>
""" if concept == "service" else f"""
<path d="M115 72h730M115 184h730M196 72v112m286-112v112m286-112v112" stroke="{edge}" stroke-dasharray="4 6"/>
<path d="M196 128h286 286" fill="none" stroke="{accent}" stroke-width="4"/>
{points}<circle cx="337" cy="128" r="7" fill="{spark}"/><circle cx="625" cy="128" r="7" fill="{spark}"/>
"""
    elif concept == "transform":
        height = 274
        content = f"""
<path d="M72 148h816" stroke="{edge}" stroke-dasharray="3 8"/>
<circle cx="466" cy="136" r="69" fill="none" stroke="{edge}" stroke-dasharray="2 6"/>
<g transform="translate(141 87) rotate(-9 147 74)">
 {panel(0,0,316,138)} {rules(27,44,(139,204,104,169),17)}
</g>
<g transform="translate(510 56) rotate(5 149 88)">
 {panel(0,0,321,168)}
 <path d="M24 26v112" stroke="{accent}" stroke-width="3"/>
 {rules(42,35,(115,),15,color=ink)} {rules(42,59,(220,155),15)}
 {rules(42,105,(115,),15,color=ink)} {rules(42,129,(211,165),15)}
</g>
<path d="M466 87q4 42 45 49-41 7-45 49-5-42-45-49 40-7 45-49Z" fill="{accent}"/>
<path d="M491 68q2 16 17 18-15 2-17 18-2-16-17-18 15-2 17-18Z" fill="{spark}"/>
"""
    else:
        # Type-only fallback is deliberately compact and makes no product claims.
        height = 234
        motif = {
            "cli": "M-42-20l25 20-25 20m41 1h38",
            "library": "M0-35l40 23v43L0 53l-40-22v-43zM-40-12 0 11l40-23M0 11v42",
            "app": "M-48-32h96v64h-96zm0 15h96m-62 0v49",
            "docs": "M0 40q-22-12-44-6v-68q23-5 44 8 21-13 44-8v68q-22-6-44 6zM0-26v66",
        }.get(kind, "M-42-23h34l10 11h40v45h-84z")
        content = f"""
<path d="M66 117h294m240 0h294" stroke="{edge}" stroke-dasharray="3 7"/>
<circle cx="480" cy="117" r="79" fill="{paper}" stroke="{edge}"/>
<circle cx="480" cy="117" r="66" fill="none" stroke="{edge}" stroke-dasharray="2 7"/>
<path d="{motif}" transform="translate(480 117)" fill="none" stroke="{accent}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="360" cy="117" r="6" fill="{accent}"/><circle cx="600" cy="117" r="6" fill="{spark}"/>
"""
    title, description = SCENES.get(concept, ("Project illustration", f"A stylized illustration for a {kind} project."))
    if labels:
        divider = height - 8
        rows = [wrap(label, 12.5, 3) for label in labels]
        line_count = max(map(len, rows))
        columns = "".join(
            f'<text x="{x}" y="{divider + 35 + 30 * (i + (line_count - len(lines)) / 2)}" '
            f'font-size="31" text-anchor="middle" font-weight="650">{escape(line)}</text>'
            for x, lines in zip((258, 702), rows)
            for i, line in enumerate(lines)
        )
        center = divider + 26 + 15 * (line_count - 1)
        content += f"""
<path d="M72 {divider}h816" stroke="{edge}"/>
<g font-family="{SYSTEM}" fill="{ink}">{columns}</g>
<path d="M468 {center}h24m-8-8 8 8-8 8" fill="none" stroke="{accent}" stroke-width="2.5"/>
"""
        height += 46 + 30 * (line_count - 1)
        description = f"{labels[0]} → {labels[1]}"
    return frame(960, height, title, description,
                 f'<rect x=".5" y=".5" width="959" height="{height-1}" rx="14" fill="{bg}" stroke="{edge}"/>'
                 f'<defs><clipPath id="frame"><rect x="1" y="1" width="958" height="{height-2}" rx="13"/></clipPath></defs>'
                 f'<g clip-path="url(#frame)" aria-hidden="true">{content}</g>')


def scene_cover(scene: HeroScene, style: str, dark: bool = False) -> str:
    """Render an evidence-based product scene: real input -> real result, with factual chips."""
    bg, ink, muted, accent, paper, edge, spark = THEMES[style][dark]
    kicker = scene.eyebrow.upper()
    kicker_size = 11.5
    max_kicker = (300 - 28) / kicker_size
    kicker_lines = wrap(kicker, max_kicker, 1)
    kicker_text = kicker_lines[0] if kicker_lines else ""
    kicker_w = min(300, round(width(kicker_text) * kicker_size + 28))

    title_size, title_lh = 42, 46
    title_lines = wrap(scene.title, 300 / title_size, 2)
    if len(title_lines) > 1 or any(line.endswith("…") for line in title_lines):
        title_size, title_lh = 34, 38
        title_lines = wrap(scene.title, 300 / title_size, 2)
    subtitle_size, subtitle_lh = 15.5, 22
    subtitle_lines = wrap(scene.subtitle, 300 / subtitle_size, 3)

    title_y = 112
    subtitle_y = title_y + (len(title_lines) - 1) * title_lh + 32
    subtitle_end = subtitle_y + (len(subtitle_lines) - 1) * subtitle_lh
    chips_top = max(266, subtitle_end + 20)
    chip_h, chip_gap, chip_size = 26, 8, 12.5
    height = max(408, chips_top + len(scene.chips) * (chip_h + chip_gap) + 12)

    def text_lines(
        lines: list[str], x: float, y: float, size: float, fill: str, *,
        weight: int = 500, lh: float | None = None, anchor: str = "start",
        mono: bool = False, spacing: float = 0,
    ) -> str:
        family = MONO if mono else SYSTEM
        line_height = lh if lh is not None else round(size * 1.32, 1)
        spans = "".join(
            f'<tspan x="{x}" dy="{0 if i == 0 else line_height}">{escape(line)}</tspan>'
            for i, line in enumerate(lines)
        )
        letter = f' letter-spacing="{spacing}"' if spacing else ""
        return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
                f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{letter}>{spans}</text>')

    def rect(x: float, y: float, w: float, h: float, fill: str, *, rx: float = 12,
             stroke: str = "none", sw: float = 1, opacity: float = 1) -> str:
        op = f' opacity="{opacity}"' if opacity != 1 else ""
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                f'stroke="{stroke}" stroke-width="{sw}"{op}/>')

    # Left: claim, value, and factual capability chips.
    left: list[str] = []
    left.append(rect(44, 44, kicker_w, 26, accent, rx=13, opacity=0.12))
    left.append(text_lines([kicker_text], 58, 61.5, kicker_size, accent, weight=700, mono=True, spacing=1.0))
    left.append(text_lines(title_lines, 44, title_y, title_size, ink, weight=750, lh=title_lh))
    if subtitle_lines:
        left.append(text_lines(subtitle_lines, 44, subtitle_y, subtitle_size, muted, weight=450, lh=subtitle_lh))

    for index, chip in enumerate(scene.chips):
        y = chips_top + index * (chip_h + chip_gap)
        chip_lines = wrap(chip, (300 - 34) / chip_size, 1)
        chip_text = chip_lines[0] if chip_lines else ""
        chip_w = min(300, round(width(chip_text) * chip_size + 34))
        left.append(rect(44, y, chip_w, chip_h, paper, rx=13, stroke=edge, sw=1))
        left.append(f'<circle cx="58" cy="{y + chip_h / 2}" r="3" fill="{accent}"/>')
        left.append(text_lines([chip_text], 68, y + 17.5, chip_size, ink, weight=550))

    # Right: one real task scene — actual input on top, actual result below.
    cx, cw = 398, 520
    cy, ch = 46, height - 88
    card: list[str] = []
    card.append(f'<rect x="{cx}" y="{cy + 7}" width="{cw}" height="{ch}" rx="18" fill="#000" opacity="{0.24 if dark else 0.08}"/>')
    card.append(rect(cx, cy, cw, ch, paper, rx=18, stroke=edge, sw=1.2))
    card.append(f'<circle cx="{cx + 26}" cy="{cy + 24}" r="4.5" fill="{accent}"/>')
    card.append(f'<circle cx="{cx + 41}" cy="{cy + 24}" r="4.5" fill="{spark}"/>')
    card.append(f'<circle cx="{cx + 56}" cy="{cy + 24}" r="4.5" fill="{edge}"/>')
    card.append(f'<path d="M{cx + 1} {cy + 42}H{cx + cw - 1}" stroke="{edge}" stroke-width="1"/>')

    ix, iw = cx + 22, cw - 44
    input_y, input_h = cy + 56, 94
    card.append(rect(ix, input_y, iw, input_h, bg, rx=12, stroke=edge, sw=1, opacity=0.86))
    card.append(text_lines([scene.input_label.upper() if scene.input_label.isascii() else scene.input_label],
                           ix + 18, input_y + 25, 11.5, muted, weight=700, mono=scene.input_label.isascii(), spacing=1.0))
    input_lines = wrap(scene.input_text, (iw - 36) / 15.5, 2)
    card.append(text_lines(input_lines, ix + 18, input_y + 51, 15.5, ink, weight=500, lh=22))

    arrow_y = input_y + input_h + 8
    card.append(f'<path d="M{ix + 20} {arrow_y}v14m-6-6 6 6 6-6" fill="none" stroke="{accent}" stroke-width="2.4" '
                'stroke-linecap="round" stroke-linejoin="round"/>')

    output_y, output_h = arrow_y + 22, 108
    card.append(rect(ix, output_y, iw, output_h, bg, rx=12, stroke=accent, sw=1.8))
    card.append(rect(ix, output_y + 18, 3.5, output_h - 36, accent, rx=1.75))
    card.append(text_lines([scene.output_label.upper() if scene.output_label.isascii() else scene.output_label],
                           ix + 20, output_y + 26, 11.5, accent, weight=700, mono=scene.output_label.isascii(), spacing=1.0))
    output_size = 21
    output_lines = wrap(scene.output_text, (iw - 42) / output_size, 2)
    if len(output_lines) > 1 or any(line.endswith("…") for line in output_lines):
        output_size = 18
        output_lines = wrap(scene.output_text, (iw - 42) / output_size, 2)
    card.append(text_lines(output_lines, ix + 20, output_y + (56 if len(output_lines) == 1 else 50),
                           output_size, ink, weight=700, lh=27))

    title = f"{scene.title} · {scene.output_text}"
    desc = f"{scene.eyebrow}：{scene.subtitle}。{scene.input_label}「{scene.input_text}」→ {scene.output_label}「{scene.output_text}」。"
    content = f"""
<defs>
  <pattern id="scene-dots" width="18" height="18" patternUnits="userSpaceOnUse">
    <circle cx="9" cy="9" r="1" fill="{edge}" opacity=".55"/>
  </pattern>
</defs>
{rect(0.5, 0.5, 959, height - 1, bg, rx=18, stroke=edge, sw=1.2)}
<rect x="374" y="28" width="{952 - 374}" height="{height - 56}" rx="22" fill="url(#scene-dots)" opacity=".42"/>
<path d="M372 62V{height - 62}" stroke="{edge}" stroke-width="1" stroke-dasharray="3 7"/>
{''.join(left)}
{''.join(card)}
"""
    return frame(960, height, title, desc, content)

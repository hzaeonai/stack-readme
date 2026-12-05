from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from html import escape

from .facts import Command, Facts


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
    "studio": Palette("#FAF1E1", "#261629", "#614B5F", "#EB5D3B", "#381B3E", "#CEB9AD", "#FBB850"),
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
        word = max(remaining.rfind(sep, 0, stop + (sep == " ")) + 1 for sep in (" ", "-", "_", "/"))
        cut = word if word > stop // 2 and word <= stop else stop
        out.append(remaining[:cut].rstrip())
        remaining = remaining[cut:].lstrip()
    return out


def frame(w: int, h: int, title: str, desc: str, content: str) -> str:
    return (
        f'{GENERATED}\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'role="img" aria-labelledby="title description">\n'
        f'<title id="title">{escape(title)}</title><desc id="description">{escape(desc)}</desc>\n'
        f'{content}\n</svg>\n'
    )


def studio_art(p: Palette) -> str:
    return f"""
    <g transform="translate(654 28)">
      <rect width="360" height="294" rx="6" fill="{p.panel}"/>
      <path d="M22 34h316M22 258h316M31 22v250M329 22v250" stroke="#B589A4" opacity=".34"/>
      <circle cx="279" cy="120" r="57" fill="{p.secondary}"/>
      <circle cx="279" cy="120" r="73" fill="none" stroke="#E5A280" opacity=".47" stroke-dasharray="3 6"/>
      <path d="M45 222L166 54l75 105-58 78H70z" fill="{p.accent}"/>
      <path d="M111 229l84-112 72 49-62 63z" fill="#FBEBD1"/>
      <path d="M151 227l56-71 32 25-36 46z" fill="#DCA6C2"/>
      <path d="M83 242h224M112 249h168" stroke="#FBEBD1" opacity=".45"/>
      <path d="M72 105h40m-20-20v40M298 193h27m-13.5-13.5v27" stroke="#FBEBD1" stroke-width="2"/>
      <circle cx="54" cy="195" r="5" fill="{p.secondary}"/>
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


def flow(steps: list[Command], style: str, caption: str = "首次使用流程") -> str | None:
    if not 2 <= len(steps) <= 3:
        return None
    labels = [wrap(step.label, 9.5, 2) for step in steps]
    if any(not lines or lines[-1].endswith("…") for lines in labels):
        return None
    p = STYLES[style]
    left, gap, card = (53, 70, 355) if len(steps) == 2 else (38, 45, 250)
    total = 900 if len(steps) == 2 else 916
    content = [f'<rect x="1" y="1" width="{total-2}" height="180" rx="15" fill="{p.bg}" stroke="{p.line}"/>']
    for i, lines in enumerate(labels):
        x = left + (card + gap) * i
        if i:
            a, b = x - gap + 9, x - 10
            content.append(f'<path d="M{a} 87H{b}m-7-7 7 7-7 7" fill="none" '
                           f'stroke="{p.ink}" stroke-width="2.5" stroke-linecap="round"/>')
        content.append(f'<rect x="{x}" y="24" width="{card}" height="134" rx="9" '
                       f'fill="{p.bg}" stroke="{p.line}" stroke-width="2"/>'
                       f'<rect x="{x+20}" y="42" width="45" height="25" rx="3" fill="{p.panel}"/>'
                       f'<text x="{x+27}" y="62" font-family="{MONO}" font-size="17" '
                       f'fill="{p.bg if style == "studio" else p.ink}" font-weight="700">0{i+1}</text>')
        for j, line in enumerate(lines):
            content.append(f'<text x="{x+20}" y="{102+j*33}" font-family="{SYSTEM}" '
                           f'font-size="30" font-weight="700" fill="{p.ink}">{escape(line)}</text>')
        content.append(f'<path d="M{x+20} 146h54" stroke="{p.accent}" stroke-width="3"/>')
    return frame(total, 182, caption, " → ".join(step.label for step in steps), "\n".join(content))


def cover(style: str, dark: bool = False, *, kind: str = "project", concept: str = "") -> str:
    """A compact illustration; all important text stays in the README."""
    shades = {
        "studio": ("#E8F2EB", "#176856", "#CDE4D8", "#193D35", "#C4B5FD"),
        "terminal": ("#E4F2ED", "#14604F", "#C6E6D7", "#143E34", "#F8CF7F"),
        "blueprint": ("#EAF0FB", "#345B9C", "#CCDDF7", "#22395B", "#BFCBF7"),
    }
    mist, accent, line, ink, spark = shades[style]
    if dark:
        mist, accent, line, ink, paper, back = "#162821", "#9BDFC4", "#4B7464", "#D0F2E5", "#29493E", "#1C3028"
        if style == "blueprint":
            mist, accent, line, ink, paper, back = "#19253A", "#ABC8FF", "#38516F", "#DEEAFF", "#253B55", "#21334A"
    else:
        paper, back = "#FFFFFF", "#F7FAF7" if style != "blueprint" else "#F5F8FF"
    left, right = {
        "cli": ("M23 64l13 11-13 11m20 0h20M23 105l11 9-11 9m20 0h12",
                "M45 87l8 7-8 7m21-9h39m-21 12h42"),
        "library": ("M25 63l15-7 15 7v16l-15 7-15-7zm0 0 15 7 15-7m-15 7v16"
                     "M25 104l15-7 15 7v16l-15 7-15-7zm0 0 15 7 15-7m-15 7v16",
                    "M76 89l14-7 14 7v13l-14 7-14-7zm0 0 14 7 14-7m-14 7v13"),
        "app": ("M25 61h31v25H25zm0 9h31m-21 30h21v21H25v-21zm-10 8h31",
                "M39 104l19-15 15 8 20-17 14 6 19-10m-87 28h87"),
        "docs": ("M28 62h25v25H28zm6 7h13m-13 5h13m-13 5h8M28 99h25v25H28zm6 7h13m-13 5h13",
                 "M57 82h66m-66 9h46m-46 9h56"),
    }.get(kind, ("M26 64h12l4 5h14v16H26zM26 101h12l4 5h14v16H26z",
                 "M57 84h66m-66 10h45m-45 10h57"))
    left_icon = f'<path d="{left}"/>'
    right_icon = f'<path d="{right}" fill="none" stroke="{accent}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>'
    if concept == "readme":
        right_icon = (
            f'<path d="M72 103l19-20 19 20Zm21 0 16-13 17 13z" fill="{accent}" opacity=".76"/>'
            f'<circle cx="114" cy="82" r="4" fill="{spark}"/>'
        )
    scenes = {
        "search": ("Search and results", "An index is queried to find matching items.",
                   "M24 62h29v20H24zm4 7h20m-20 6h14m-17 29h29v20H25zm5 7h19m-19 6h13",
                   "M44 83a7 7 0 1014 0 7 7 0 10-14 0zm12 5 6 6m11-13h53m-53 9h38m-38 13h53"),
        "report": ("Data to report", "Tabular records become a report with a chart.",
                   "M23 60h33v61H23zm0 15h33m-33 16h33m-33 15h33M37 60v61",
                   "M41 103h106M55 101V90h12v11m12 0V81h12v20m12 0V74h12v27m12 0V87h12v14"),
        "service": ("Request and response", "A client sends a request and receives a response.",
                    "M23 62h33v22H23zm0 34h33v22H23zm7-25h4m-4 34h4m7-34h9m-9 34h9",
                    "M44 82h50m-7-6 7 6-7 6m53 10H90m7-6-7 6 7 6m9-26h29m-83 24h26"),
        "automation": ("Input to repeated action", "An input triggers a repeatable workflow.",
                       "M25 63h31v17H25zm0 27h31v17H25zm5-19h20m-20 27h20m-13 9v15m-5-5 5 5 5-5",
                       "M48 92h35m-6-6 6 6-6 6m10-20h24v27H87zm28 14h24m-6-6 6 6-6 6"),
        "transform": ("Input to output", "An input is converted into a new format.",
                      "M24 61h22l10 11v46H24zm22 0v11h10m-25 13h18m-18 9h18m-18 9h13",
                      "M47 99l11-15 11 15m-18-5h14m20-4h20m-5-5 5 5-5 5m15-13h19v17h-19zm4 13 4-5 4 4 4-6"),
    }
    if concept in scenes:
        _, _, path_in, path_out = scenes[concept]
        left_icon = f'<path d="{path_in}"/>'
        right_icon = f'<path d="{path_out}" fill="none" stroke="{accent}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
    content = f"""
<defs>
  <pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1.1" fill="{accent}" opacity=".26"/>
  </pattern>
  <linearGradient id="wash" x1="0" x2="1" y1="0" y2="1" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="{back}"/><stop offset="1" stop-color="{mist}"/>
  </linearGradient>
</defs>
<rect x="1" y="1" width="958" height="232" rx="19" fill="url(#wash)" stroke="{line}"/>
<rect x="17" y="17" width="926" height="200" rx="11" fill="url(#dots)" opacity=".6"/>
<path d="M50 55V39h16m844 0h-16m16 0v16M50 179v16h16m844 0h-16m16 0v-16"
      fill="none" stroke="{accent}" stroke-opacity=".48" stroke-width="1.5"/>
<circle cx="481" cy="116" r="53" fill="{mist}" stroke="{line}" stroke-width="1.5"/>
<circle cx="481" cy="116" r="64" fill="none" stroke="{accent}" stroke-opacity=".3" stroke-dasharray="2 7"/>
<path d="M337 116h83m123 0h64" stroke="{accent}" stroke-width="2" stroke-dasharray="3 7" opacity=".65"/>
<g transform="translate(458 92)" fill="none" stroke="{accent}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
  <path d="M5 24h34M28 13l11 11-11 11"/>
  <path d="M12 8h7M12 40h7" opacity=".45"/>
</g>
<g transform="translate(127 42)">
  <rect x="12" y="15" width="187" height="137" rx="15" fill="{ink}" opacity=".1"/>
  <rect width="188" height="140" rx="14" fill="{paper}" stroke="{line}" stroke-width="2"/>
  <path d="M0 37h188" stroke="{line}" stroke-width="2"/>
  <circle cx="20" cy="19" r="4" fill="{accent}"/><circle cx="34" cy="19" r="4" fill="{spark}"/>
  <circle cx="48" cy="19" r="4" fill="{line}"/>
  <g fill="none" stroke="{accent}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
    {left_icon}
    <path d="M76 73h74m-74 36h52" opacity=".48"/>
  </g>
</g>
<g transform="translate(640 33)">
  <rect x="12" y="15" width="189" height="165" rx="14" fill="{ink}" opacity=".12"/>
  <rect width="188" height="165" rx="14" fill="{paper}" stroke="{line}" stroke-width="2"/>
  <path d="M0 59h188" stroke="{line}"/>
  <rect x="65" y="18" width="58" height="6" rx="3" fill="{ink}"/>
  <rect x="42" y="33" width="104" height="4" rx="2" fill="{accent}" opacity=".6"/>
  <rect x="65" y="45" width="31" height="7" rx="3" fill="{accent}"/>
  <rect x="102" y="45" width="21" height="7" rx="3" fill="{spark}"/>
  <rect x="19" y="70" width="150" height="51" rx="6" fill="{mist}" stroke="{line}"/>
  {right_icon}
  <path d="M21 134h71m-71 12h132" stroke="{accent}" stroke-width="4" stroke-linecap="round" opacity=".55"/>
</g>
<path d="M882 84v21m-10-10h20M102 155v17m-8-8h16" stroke="{accent}" stroke-width="2" stroke-linecap="round"/>
<path d="M587 65l5 5-5 5-5-5zm-218 85 4 4-4 4-4-4z" fill="{spark}" stroke="{accent}" stroke-width="1"/>
"""
    if concept == "readme":
        return frame(960, 234, "Repository to README", "Project files become a structured README page.", content)
    if concept in scenes:
        title, description, _, _ = scenes[concept]
        return frame(960, 234, title, description, content)
    return frame(960, 234, "Project illustration", f"A stylized illustration for a {kind} project.", content)


def badge(label: str, role: str, style: str, value: str = "") -> tuple[str, int, int]:
    primary = {"studio": "#1B6552", "terminal": "#20634B", "blueprint": "#2D548D"}[style]
    compact = role in {"runtime", "version"}
    height, radius, size, padding, tracking = (20, 3, 11, 7, 0) if compact else (28, 0, 11, 12, 1)
    colors = {
        "start": (primary, "#FFFFFF"),
        "docs": ("#394254", "#FFFFFF"),
        "license": ("#394254", "#FFFFFF"),
        "runtime": ("#48515C", "#FFFFFF"),
        "version": ("#48515C", "#FFFFFF"),
    }
    accents = {
        "license": ("#E5BC55", "#34270B"),
        "runtime": ("#315F8A", "#FFFFFF"),
        "version": ("#256451", "#FFFFFF"),
    }
    panels = [(label if compact else label.upper(), colors[role])]
    if value:
        panels.append((value, accents[role]))
    spans = [round(2 * padding + size * width(text) + tracking * len(text)) for text, _ in panels]
    total = sum(spans)
    content = [f'<clipPath id="edge"><rect width="{total}" height="{height}" rx="{radius}"/></clipPath>',
               f'<g clip-path="url(#edge)" font-family="{SYSTEM}" font-size="{size}" '
               f'letter-spacing="{tracking}" text-anchor="middle">']
    x = 0
    for i, ((text, (bg, fg)), span) in enumerate(zip(panels, spans)):
        content.append(f'<rect x="{x}" width="{span}" height="{height}" fill="{bg}"/>')
        content.append(f'<text x="{x + span / 2}" y="{14 if compact else 18}" '
                       f'font-weight="{650 if i or role == "start" else 500}" fill="{fg}">{escape(text)}</text>')
        x += span
    content.append("</g>")
    alt = f"{label} · {value}" if value else label
    return frame(total, height, alt, alt, "\n".join(content)), total, height

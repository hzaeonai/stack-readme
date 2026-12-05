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


# Title, accessibility description, and distinct composition per purpose.
SCENES = {
    "readme": ("Repository to README", "Repository files are composed into a README with text, an illustration, and a quick start."),
    "search": ("Search and results", "A query narrows an index to a set of matching items."),
    "report": ("Data to report", "An illustrative table and bar chart show the transformation of records into a report."),
    "service": ("Request and response", "Two lanes show a request and a response traveling between a client and a service."),
    "automation": ("Input to repeated action", "Three stations represent an input, an action, and its result."),
    "transform": ("Before and after", "Two overlapping specimens show the input and the transformed output."),
}


def cover(style: str, dark: bool = False, *, kind: str = "project", concept: str = "",
          labels: tuple[str, str] | None = None) -> str:
    palettes = {
        "studio": (("#F4F7FB", "#182239", "#465773", "#465BDD", "#FFFFFF", "#C3CEE1", "#368AD2"),
                   ("#111827", "#E9EFFF", "#AFBED8", "#9CAEFF", "#1B2539", "#475674", "#7FCBFF")),
        "terminal": (("#EEF2EF", "#233631", "#4A655A", "#17694E", "#F8FCF9", "#AAC2B7", "#F4B660"),
                     ("#111F23", "#E7F6EE", "#A8C3B7", "#88E7BC", "#233439", "#4D6B69", "#F4BF79")),
        "blueprint": (("#EBF1FA", "#1E3657", "#486182", "#2A5E9D", "#F8FBFF", "#B1C3DC", "#EFAE71"),
                      ("#142138", "#E7F0FF", "#ADBFDD", "#92BDFE", "#22344F", "#4A6489", "#F4B982")),
    }
    bg, ink, muted, accent, paper, edge, spark = palettes[style][dark]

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


def badge(label: str, role: str, style: str, value: str = "") -> tuple[str, int, int]:
    primary = {"studio": "#3E51C7", "terminal": "#20634B", "blueprint": "#2D548D"}[style]
    compact = role in {"license", "runtime", "version"}
    height, radius, size, padding, tracking = (20, 5, 11, 7, 0) if compact else (32, 7, 13, 13, 0)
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
    panels = [(label, colors[role])]
    if value:
        panels.append((value, accents[role]))
    spans = [round(2 * padding + size * width(text) + tracking * len(text)) for text, _ in panels]
    if not compact:
        spans[0] += 17
    total = sum(spans)
    content = [f'<clipPath id="edge"><rect width="{total}" height="{height}" rx="{radius}"/></clipPath>',
               f'<g clip-path="url(#edge)" font-family="{SYSTEM}" font-size="{size}" '
               f'letter-spacing="{tracking}" text-anchor="middle">']
    x = 0
    for i, ((text, (bg, fg)), span) in enumerate(zip(panels, spans)):
        content.append(f'<rect x="{x}" width="{span}" height="{height}" fill="{bg}"/>')
        label_offset = 8 if i == 0 and not compact else 0
        content.append(f'<text x="{x + span / 2 + label_offset}" y="{14 if compact else 20.5}" '
                       f'font-weight="{650 if i or role == "start" else 500}" fill="{fg}">{escape(text)}</text>')
        if i == 0 and not compact:
            icon = {
                "start": "M1 6h10m-4-4 4 4-4 4",
                "docs": "M1 1.5h4l1.5 1.5L8 1.5h4v9H8L6.5 12 5 10.5H1zM6.5 3v9",
            }[role]
            content.append(f'<path d="{icon}" transform="translate(10 10)" fill="none" stroke="{fg}" '
                           'stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>')
        x += span
    content.append("</g>")
    alt = f"{label} · {value}" if value else label
    return frame(total, height, alt, alt, "\n".join(content)), total, height

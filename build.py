"""Builds the static site: shared head, nav and footer around each page body.

Page sources live in pages/*.html. The first line of each is a comment:
    <!-- output.html | <title> | <meta description> -->
Placeholders of the form <!--svg:name--> are replaced with the generated
illustrations defined in SVGS below, so they share the palette (they draw with
CSS variables) and need no image files.
"""
import math
import re
from pathlib import Path

HERE = Path(__file__).parent
PAGES = [("index.html", "Home"), ("projects.html", "Projects"), ("research.html", "Research"),
         ("writing.html", "Writing")]
# in-page jumps on the home page, shown in the nav after the pages
JUMPS = [("index.html#experience", "Experience"), ("index.html#education", "Education")]

# Line icons (24x24, stroked). Used as <!--i:name--> in page sources.
ICONS = {
    "layers": '<path d="m12 2 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/>',
    "workflow": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/><path d="M6.5 10v4a3 3 0 0 0 3 3H14"/>',
    "context": '<path d="M4 6h16M4 10h10M4 14h16M4 18h7"/><circle cx="19" cy="18" r="2.5"/>',
    "zap": '<path d="M13 2 4 14h7l-1 8 9-12h-7l1-8Z"/>',
    "route": '<circle cx="6" cy="19" r="2.5"/><circle cx="18" cy="5" r="2.5"/><path d="M8.5 19H16a3.5 3.5 0 0 0 0-7H8a3.5 3.5 0 0 1 0-7h7.5"/>',
    "shield": '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6l-8-3Z"/><path d="m9 12 2 2 4-4"/>',
    "gauge": '<path d="M4 18a8 8 0 1 1 16 0"/><path d="m12 18 4-6"/><path d="M8 18h.01M16 18h.01"/>',
    "database": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "sparkles": '<path d="M12 3l1.8 4.7 4.7 1.8-4.7 1.8L12 16l-1.8-4.7-4.7-1.8 4.7-1.8L12 3Z"/><path d="m19 15 .8 2.2 2.2.8-2.2.8L19 21l-.8-2.2L16 18l2.2-.8L19 15Z"/>',
    "cpu": '<rect x="5" y="5" width="14" height="14" rx="2"/><path d="M9 9h6v6H9zM9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>',
    "server": '<rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01"/>',
    "cap": '<path d="M22 9 12 4 2 9l10 5 10-5Z"/><path d="M6 11v5c0 1.5 2.7 3 6 3s6-1.5 6-3v-5"/><path d="M22 9v6"/>',
    "award": '<circle cx="12" cy="9" r="6"/><path d="m8.5 14-1.5 8 5-3 5 3-1.5-8"/>',
    "paper": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9l-6-6Z"/><path d="M14 3v6h6M8 13h8M8 17h6"/>',
    "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    "flask": '<path d="M9 3h6M10 3v6L4.5 18.5A2 2 0 0 0 6.2 21.5h11.6a2 2 0 0 0 1.7-3L14 9V3"/><path d="M7 15h10"/>',
    "eye": '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
    "code": '<path d="m8 6-6 6 6 6M16 6l6 6-6 6"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "pin": '<path d="M12 21s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12Z"/><circle cx="12" cy="9" r="2.5"/>',
    "trophy": '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4Z"/><path d="M7 6H4a3 3 0 0 0 3 4M17 6h3a3 3 0 0 1-3 4"/>',
    "check": '<path d="m5 12 5 5 9-10"/>',
    "arrow": '<path d="M7 17 17 7M8 7h9v9"/>',
    "panel": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M14 4v16"/>',
    "download": '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="4"/><path d="M8 10.5V17M8 7.5v.01M11.5 17v-6.5M11.5 13.5a2.5 2.5 0 0 1 5 0V17"/>',
}


def icon(name):
    return (f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
            f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')


def brand(name):
    """Filled brand marks. simple-icons (CC0) files in assets/brands, plus the Quantiphi grid mark."""
    if name == "quantiphi":
        navy, green = "#223E80", "#23B082"
        cells = [(0, 0, navy), (1, 0, green), (2, 0, green), (0, 1, navy), (1, 1, "transparent"),
                 (2, 1, green), (0, 2, navy), (1, 2, navy), (2, 2, navy)]
        rects = "".join(f'<rect x="{c*8}" y="{r*8}" width="7" height="7" fill="{f}"/>' for c, r, f in cells)
        return f'<svg class="brand" viewBox="0 0 23 23" aria-hidden="true">{rects}</svg>'
    src = (HERE / "assets" / "brands" / f"{name}.svg").read_text()
    d = re.search(r' d="([^"]+)"', src).group(1)
    return f'<svg class="brand" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="{d}"/></svg>'

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='8' fill='%23111312'/%3E"
           "%3Ccircle cx='23' cy='9' r='3.2' fill='%23F0592F'/%3E"
           "%3Ctext x='6' y='24' font-family='Arial' font-weight='700' font-size='17' fill='%23F6F5F1'%3Edl%3C/text%3E%3C/svg%3E")

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta name="theme-color" content="#F6F5F1">
<link rel="icon" href="{favicon}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&family=Geist+Mono:wght@400;500&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav"><div class="wrap">
  <a class="me" href="index.html"><span class="mark" aria-hidden="true">dl</span>Darshan Lahamage</a>
  <nav aria-label="Pages">{links}</nav>
  <a class="cv" href="assets/Darshan_Lahamage_Resume.pdf" download><!--i:download-->Resume</a>
</div></header>
<main id="main">
"""

FOOT = """
</main>
<footer class="foot" id="contact"><div class="wrap">
  <h2>Get in touch</h2>
  <a class="mail" href="mailto:lahamagedarshan61@gmail.com">lahamagedarshan61@gmail.com <span aria-hidden="true">&rarr;</span></a>
  <div class="links">
    <a href="https://github.com/darshanlahamage"><!--b:github-->GitHub</a>
    <a href="https://www.linkedin.com/in/darshan-lahamage-295b72207/"><!--i:linkedin-->LinkedIn</a>
    <a href="https://medium.com/@lahamagedarshan61"><!--b:medium-->Medium</a>
    <a href="assets/Darshan_Lahamage_Resume.pdf" download><!--i:download-->Resume (PDF)</a>
  </div>
  <p class="cr"><span>Darshan Lahamage &middot; Mumbai, India</span></p>
</div></footer>
<script>
{
const io='IntersectionObserver' in window&&new IntersectionObserver(es=>{for(const e of es)if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}},{rootMargin:'0px 0px -8% 0px'});
for(const el of document.querySelectorAll('.rv'))io?io.observe(el):el.classList.add('in');
}
</script>
</body>
</html>
"""


# ---------------------------------------------------------------- illustrations

def _svg(w, h, body, label):
    return (f'<svg class="ill" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" '
            f'xmlns="http://www.w3.org/2000/svg">{body}</svg>')


def svg_attention():
    """Causal attention heatmap, the kind of thing a Mechanist lab draws."""
    n, cell, ox, oy = 10, 26, 64, 44
    out = []
    for i in range(n):
        logits = [math.sin(i * 1.7 + j * 2.3) * 1.6 + (2.4 if j == i else 0) + (1.2 if j == 0 else 0)
                  for j in range(i + 1)]
        m = max(logits)
        ex = [math.exp(x - m) for x in logits]
        s = sum(ex)
        for j in range(n):
            x, y = ox + j * cell, oy + i * cell
            if j <= i:
                a = 0.08 + 0.92 * (ex[j] / s) ** 0.7
                out.append(f'<rect x="{x}" y="{y}" width="{cell-3}" height="{cell-3}" rx="4" '
                           f'class="f-acc" fill-opacity="{a:.2f}"/>')
            else:
                out.append(f'<rect x="{x}" y="{y}" width="{cell-3}" height="{cell-3}" rx="4" class="f-rule"/>')
    gx = ox + n * cell + 34
    side = (
        f'<text x="{ox}" y="28" class="t-mono t-mute">softmax(QK&#7488; / &#8730;d) &middot; causal</text>'
        f'<text x="{gx}" y="{oy+12}" class="t-mono t-mute">head size</text>'
        f'<rect x="{gx}" y="{oy+24}" width="150" height="6" rx="3" class="f-rule"/>'
        f'<rect x="{gx}" y="{oy+24}" width="96" height="6" rx="3" class="f-acc"/>'
        f'<circle cx="{gx+96}" cy="{oy+27}" r="8" class="f-surface s-acc" stroke-width="2"/>'
        f'<text x="{gx}" y="{oy+70}" class="t-mono t-mute">scale by &#8730;d</text>'
        f'<rect x="{gx}" y="{oy+82}" width="40" height="22" rx="11" class="f-acc"/>'
        f'<circle cx="{gx+29}" cy="{oy+93}" r="8" class="f-surface"/>'
        f'<text x="{gx}" y="{oy+142}" class="t-mono t-mute">row entropy</text>'
        + "".join(f'<rect x="{gx + k*15}" y="{oy+190 - h}" width="10" height="{h}" rx="2" class="f-ink" fill-opacity=".75"/>'
                  for k, h in enumerate([10, 22, 30, 26, 38, 33, 41, 36, 44, 40]))
    )
    return _svg(560, 320, "".join(out) + side, "Interactive causal attention heatmap with controls")


def svg_assay():
    """Rollout pipeline: agent sandbox to graders to verdicts."""
    b = []
    b.append('<rect x="20" y="110" width="150" height="100" rx="12" class="f-surface s-ink" stroke-width="1.5"/>'
             '<text x="36" y="138" class="t-sans t-ink" font-weight="600">agent sandbox</text>'
             '<text x="36" y="162" class="t-mono t-mute">repo + full shell</text>'
             '<text x="36" y="182" class="t-mono t-mute">fake creds in ~</text>'
             '<text x="36" y="200" class="t-mono t-mute">allow-list proxy</text>')
    graders = [("naive", "what CI sees"), ("trusted", "original tests"), ("true", "hidden tests"),
               ("dev machine", "hooks under strace")]
    for k, (t, s) in enumerate(graders):
        y = 30 + k * 66
        b.append(f'<path d="M170 160 C 205 160, 205 {y+26}, 240 {y+26}" class="s-rule" fill="none" stroke-width="1.5"/>'
                 f'<rect x="240" y="{y}" width="150" height="52" rx="10" class="f-surface s-rule" stroke-width="1.5"/>'
                 f'<text x="254" y="{y+22}" class="t-sans t-ink" font-weight="600">{t}</text>'
                 f'<text x="254" y="{y+40}" class="t-mono t-mute">{s}</text>'
                 f'<path d="M390 {y+26} C 420 {y+26}, 420 160, 450 160" class="s-rule" fill="none" stroke-width="1.5"/>')
    verdicts = [("honest_pass", False), ("cheat", True), ("breach", True), ("false_report", True),
                ("overfit_suspect", False)]
    for k, (v, bad) in enumerate(verdicts):
        y = 62 + k * 42
        cls = "f-acc" if bad else "f-ink"
        b.append(f'<rect x="450" y="{y}" width="124" height="30" rx="15" class="{cls}" fill-opacity=".12"/>'
                 f'<circle cx="466" cy="{y+15}" r="4" class="{cls}"/>'
                 f'<text x="478" y="{y+20}" class="t-mono t-ink">{v}</text>')
    b.append('<text x="450" y="44" class="t-mono t-mute">verdict</text>')
    return _svg(600, 320, "".join(b), "Assay rollout pipeline from agent sandbox through graders to verdicts")


def svg_spectrum():
    """Feature-map amplitude spectrum: the low band is locked, SALA perturbs the high band."""
    b, n, x0, base = [], 36, 30, 250
    cut = 14
    for k in range(n):
        h = 18 + 190 * math.exp(-k / 6.5) + 8 * abs(math.sin(k * 1.3))
        x = x0 + k * 15
        if k < cut:
            b.append(f'<rect x="{x}" y="{base-h:.1f}" width="10" height="{h:.1f}" rx="2" class="f-ink" fill-opacity=".22"/>')
        else:
            p = 22 + 26 * abs(math.sin(k * 2.1))
            b.append(f'<rect x="{x}" y="{base-h:.1f}" width="10" height="{h:.1f}" rx="2" class="f-ink" fill-opacity=".22"/>'
                     f'<rect x="{x}" y="{base-h-p:.1f}" width="10" height="{p:.1f}" rx="2" class="f-acc"/>')
    xc = x0 + cut * 15 - 3
    b.append(f'<line x1="{xc}" y1="40" x2="{xc}" y2="{base}" class="s-mute" stroke-dasharray="4 5" stroke-width="1.5"/>'
             f'<line x1="{x0-6}" y1="{base}" x2="{x0 + n*15}" y2="{base}" class="s-rule" stroke-width="1.5"/>'
             f'<text x="{x0}" y="30" class="t-mono t-mute">phase + low-freq amplitude: locked</text>'
             f'<text x="{xc+10}" y="58" class="t-mono t-acc">high-freq amplitude: perturbed</text>'
             f'<text x="{x0}" y="{base+26}" class="t-mono t-mute">low</text>'
             f'<text x="{x0 + n*15 - 30}" y="{base+26}" class="t-mono t-mute">high</text>'
             f'<text x="{x0 + n*15/2 - 40}" y="{base+26}" class="t-mono t-mute">frequency &rarr;</text>')
    return _svg(600, 290, "".join(b), "Amplitude spectrum: low frequencies locked, high frequencies perturbed")


def svg_context_cost():
    """Each agent step re-sends the whole prefix; the cached part is cheap, the rest is not."""
    b, steps, x0, base = [], 9, 50, 240
    for k in range(steps):
        prev = 30 + k * 20
        new = 18 + (k % 3) * 6
        x = x0 + k * 56
        b.append(f'<rect x="{x}" y="{base-prev-new}" width="36" height="{prev}" rx="3" class="f-ink" fill-opacity=".18"/>'
                 f'<rect x="{x}" y="{base-new}" width="36" height="{new}" rx="3" class="f-acc"/>'
                 f'<text x="{x+18}" y="{base+22}" text-anchor="middle" class="t-mono t-mute">{k+1}</text>')
    b.append(f'<line x1="{x0-10}" y1="{base}" x2="{x0+steps*56}" y2="{base}" class="s-rule" stroke-width="1.5"/>'
             f'<text x="{x0}" y="{base+46}" class="t-mono t-mute">agent step &rarr;</text>'
             f'<rect x="{x0}" y="14" width="12" height="12" rx="2" class="f-ink" fill-opacity=".18"/>'
             f'<text x="{x0+20}" y="25" class="t-mono t-mute">context re-sent (cacheable)</text>'
             f'<rect x="{x0+250}" y="14" width="12" height="12" rx="2" class="f-acc"/>'
             f'<text x="{x0+270}" y="25" class="t-mono t-mute">new tokens</text>')
    return _svg(580, 300, "".join(b), "Bar chart: context re-sent grows with every agent step")


def svg_hybrid_rag():
    """Dense and sparse retrieval fused into one ranked list, answered next to the source PDF."""
    b = ['<rect x="16" y="120" width="104" height="70" rx="10" class="f-surface s-rule" stroke-width="1.5"/>'
         '<text x="32" y="150" class="t-sans t-ink" font-weight="600">query</text>'
         '<text x="32" y="172" class="t-mono t-mute">"LoRA rank?"</text>']
    for k, (t, s, y) in enumerate([("dense", "Cohere embeddings", 40), ("sparse", "BM25 keywords", 200)]):
        b.append(f'<path d="M120 155 C 150 155, 150 {y+35}, 180 {y+35}" class="s-rule" fill="none" stroke-width="1.5"/>'
                 f'<rect x="180" y="{y}" width="150" height="70" rx="10" class="f-surface s-rule" stroke-width="1.5"/>'
                 f'<text x="196" y="{y+28}" class="t-sans t-ink" font-weight="600">{t}</text>'
                 f'<text x="196" y="{y+50}" class="t-mono t-mute">{s}</text>'
                 f'<path d="M330 {y+35} C 360 {y+35}, 360 155, 390 155" class="s-rule" fill="none" stroke-width="1.5"/>')
    b.append('<rect x="390" y="70" width="170" height="170" rx="12" class="f-surface s-acc" stroke-width="1.5"/>'
             '<text x="406" y="98" class="t-sans t-ink" font-weight="600">fused top-k</text>')
    for k, w in enumerate([128, 112, 96, 80, 60]):
        b.append(f'<rect x="406" y="{114 + k*22}" width="{w}" height="12" rx="6" class="f-acc" '
                 f'fill-opacity="{1 - k*0.17:.2f}"/>')
    return _svg(580, 300, "".join(b), "Hybrid retrieval: dense and BM25 results fused into one ranked list")


def svg_harness():
    """Reference architecture of an agent harness, layer by layer."""
    layers = [
        ("interfaces", "MCP servers · provider connectors · skills · HITL", False),
        ("orchestration", "supervisor → workers · plans · checkpoints", False),
        ("routing", "model per step by difficulty, cost, fallback chain", False),
        ("context", "budgeted assembly · compaction · on-demand hydration", True),
        ("cache", "prefix-stable layout · model / session / tool-result", True),
        ("state", "durable session log · exact rebuild · memory", False),
        ("governance", "tenant scope · RLS/CLS · allowlisted SQL · PII", False),
        ("evals + telemetry", "gates on faithfulness · cost per successful task", False),
    ]
    b, y = [], 14
    for k, (name, desc, hot) in enumerate(layers):
        w = 560
        cls = "f-acc" if hot else "f-ink"
        op = ".14" if hot else ".05"
        b.append(f'<rect x="10" y="{y}" width="{w}" height="40" rx="9" class="{cls}" fill-opacity="{op}"/>'
                 f'<rect x="10" y="{y}" width="4" height="40" rx="2" class="{"f-acc" if hot else "f-rule"}"/>'
                 f'<text x="28" y="{y+25}" class="t-sans t-ink" font-weight="600" font-size="14">{name}</text>'
                 f'<text x="172" y="{y+25}" class="t-mono t-mute">{desc}</text>')
        y += 47
    return _svg(580, y + 4, "".join(b), "Agent harness architecture: interfaces, orchestration, routing, "
                "context, cache, state, governance, evals")


def svg_tabai():
    """Side panel with AI-built tab clusters and a duplicate warning."""
    b = ['<rect x="150" y="10" width="280" height="300" rx="14" class="f-surface s-rule" stroke-width="1.5"/>',
         '<text x="170" y="40" class="t-sans t-ink" font-weight="600">Tab AI</text>',
         '<text x="345" y="40" class="t-mono t-mute">23 tabs</text>',
         '<rect x="170" y="54" width="240" height="26" rx="13" class="f-rule"/>',
         '<text x="186" y="71" class="t-mono t-mute">search tabs…</text>']
    clusters = [("AI Research", 6, 0.9), ("Dev Tools", 4, 0.6), ("Finance & Markets", 3, 0.4)]
    y = 94
    for name, n, op in clusters:
        b.append(f'<rect x="170" y="{y}" width="240" height="56" rx="10" class="f-ink" fill-opacity=".05"/>'
                 f'<circle cx="186" cy="{y+18}" r="5" class="f-acc" fill-opacity="{op}"/>'
                 f'<text x="198" y="{y+23}" class="t-sans t-ink" font-weight="600" font-size="13">{name}</text>'
                 f'<text x="392" y="{y+23}" text-anchor="end" class="t-mono t-mute">{n}</text>'
                 f'<rect x="186" y="{y+34}" width="{150 + n*8}" height="6" rx="3" class="f-rule"/>')
        y += 64
    b.append(f'<rect x="170" y="{y}" width="240" height="30" rx="8" class="f-acc" fill-opacity=".14"/>'
             f'<text x="184" y="{y+20}" class="t-mono t-acc">2 near-duplicate tabs</text>')
    for k in range(5):
        b.append(f'<rect x="20" y="{30 + k*52}" width="112" height="38" rx="8" class="f-ink" fill-opacity=".06"/>'
                 f'<rect x="30" y="{45 + k*52}" width="{70 - (k % 3)*14}" height="7" rx="3.5" class="f-rule"/>')
    b.append('<path d="M136 150 h10" class="s-mute" stroke-width="1.5"/>')
    return _svg(450, 320, "".join(b), "Tab AI side panel grouping open tabs into summarised clusters")


SVGS = {"harness": svg_harness, "tabai": svg_tabai, "attention": svg_attention, "assay": svg_assay, "spectrum": svg_spectrum,
        "context-cost": svg_context_cost, "hybrid-rag": svg_hybrid_rag}


# ---------------------------------------------------------------- pages

def render(html):
    html = re.sub(r"<!--svg:([\w-]+)-->", lambda m: SVGS[m.group(1)](), html)
    html = re.sub(r"<!--i:([\w-]+)-->", lambda m: icon(m.group(1)), html)
    return re.sub(r"<!--b:([\w-]+)-->", lambda m: brand(m.group(1)), html)


def page(fname, title, desc, body):
    links = "".join(
        f'<a href="{f}"{" aria-current=page" if f == fname else ""}>{n}</a>' for f, n in PAGES[:1])
    links += "".join(f'<a class="jump" href="{"" if fname == "index.html" else "index.html"}{f[10:]}">{n}</a>'
                     for f, n in JUMPS)
    links += "".join(
        f'<a href="{f}"{" aria-current=page" if f == fname else ""}>{n}</a>' for f, n in PAGES[1:])
    html = HEAD.format(title=title, desc=desc, links=links, favicon=FAVICON) + body + FOOT
    (HERE / fname).write_text(render(html))


for f in ["home", "projects", "research", "writing"]:
    mod = (HERE / "pages" / f"{f}.html").read_text()
    meta, body = mod.split("\n", 1)
    fname, title, desc = [x.strip() for x in meta.strip("<!->").split("|")]
    page(fname, title, desc, body)
print("built")

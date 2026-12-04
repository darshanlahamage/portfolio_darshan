"""Builds the static site: shared head, nav and footer around each page body."""
from pathlib import Path

HERE = Path(__file__).parent
PAGES = [("index.html", "Home"), ("experience.html", "Experience"), ("projects.html", "Projects"),
         ("research.html", "Research"), ("writing.html", "Writing"), ("background.html", "Background")]

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@500;600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="nav"><div class="wrap">
  <a class="me" href="index.html">Darshan Lahamage</a>
  <nav aria-label="Pages">{links}</nav>
</div></header>
"""

FOOT = """
<footer class="foot" id="contact"><div class="wrap">
  <div><h2>Get in touch</h2><p>Happy to talk about agent infrastructure, production ML and applied research, or roles where those meet. Email reaches me fastest.</p></div>
  <ul>
    <li><span>Email</span><a href="mailto:lahamagedarshan61@gmail.com">lahamagedarshan61@gmail.com</a></li>
    <li><span>GitHub</span><a href="https://github.com/darshanlahamage">github.com/darshanlahamage</a></li>
    <li><span>LinkedIn</span><a href="https://www.linkedin.com/in/darshan-lahamage-295b72207/">linkedin.com/in/darshan-lahamage</a></li>
    <li><span>Based in</span><span style="color:var(--deepink)">Mumbai, India</span></li>
  </ul>
  <div class="cr">© 2026 Darshan Lahamage</div>
</div></footer>
</body>
</html>
"""


def page(fname, title, desc, body):
    links = "".join(
        f'<a href="{f}"{" aria-current=page" if f == fname else ""}>{n}</a>' for f, n in PAGES)
    html = HEAD.format(title=title, desc=desc, links=links) + body + FOOT
    (HERE / fname).write_text(html)


for f in ["home", "experience", "projects", "research", "writing", "background"]:
    mod = (HERE / "pages" / f"{f}.html").read_text()
    meta, body = mod.split("\n", 1)
    fname, title, desc = [x.strip() for x in meta.strip("<!->").split("|")]
    page(fname, title, desc, body)
print("built")

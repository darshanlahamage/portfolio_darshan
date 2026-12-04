"""Builds the static site: shared head, nav and footer around each page body."""
from pathlib import Path

HERE = Path(__file__).parent
PAGES = [("index.html", "Home"), ("projects.html", "Projects"), ("research.html", "Research"),
         ("writing.html", "Writing")]

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap" rel="stylesheet">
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
  <h2>Get in touch</h2>
  <a class="mail" href="mailto:lahamagedarshan61@gmail.com">lahamagedarshan61@gmail.com</a>
  <div class="links">
    <a href="https://github.com/darshanlahamage">GitHub</a>
    <a href="https://www.linkedin.com/in/darshan-lahamage-295b72207/">LinkedIn</a>
    <a href="https://medium.com/@lahamagedarshan61">Medium</a>
  </div>
  <p class="cr">Darshan Lahamage · Mumbai</p>
</div></footer>
</body>
</html>
"""


def page(fname, title, desc, body):
    links = "".join(
        f'<a href="{f}"{" aria-current=page" if f == fname else ""}>{n}</a>' for f, n in PAGES)
    html = HEAD.format(title=title, desc=desc, links=links) + body + FOOT
    (HERE / fname).write_text(html)


for f in ["home", "projects", "research", "writing"]:
    mod = (HERE / "pages" / f"{f}.html").read_text()
    meta, body = mod.split("\n", 1)
    fname, title, desc = [x.strip() for x in meta.strip("<!->").split("|")]
    page(fname, title, desc, body)
print("built")

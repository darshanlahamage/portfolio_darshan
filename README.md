# portfolio_darshan

Personal website of Darshan Lahamage, Machine Learning Engineer.

A static site with no build step needed to view it: plain HTML pages and one shared stylesheet.

## Run locally

```bash
git clone https://github.com/darshanlahamage/portfolio_darshan.git
cd portfolio_darshan
python3 -m http.server 8000
```

Open http://localhost:8000.

## Structure

```
index.html        Home: intro, stack overview, expertise, about
experience.html   Work at Quantiphi as case studies
projects.html     Open-source and hackathon projects
research.html     Research, essay and publications
writing.html      Blog posts with previews (Medium links go in the posts array)
background.html   Education, certifications, extras
style.css         Shared styles
pages/            Page sources
build.py          Wraps each page source with the shared head, nav and footer
```

## Editing

Edit a file in `pages/`, then rebuild the HTML pages:

```bash
python3 build.py
```

The nav and footer live in `build.py`, so they are changed in one place for every page.

## Deploy

Any static host works. For GitHub Pages: repository Settings, Pages, deploy from the `main` branch, root folder.

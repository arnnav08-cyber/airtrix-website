# AIRTRIX website

Plain HTML, CSS and JavaScript.

- `site/`: the website, and the folder to publish
- `preview/`: the same pages in one file, for sharing a preview
- `build.py`: all page words. Edit it, then run `python3 build.py`
- `tools/pictures.py`: makes the 3D pictures (needs `pip install bpy`)
- `netlify.toml`: tells Netlify to publish `site/`

Colours are at the top of `site/style.css`. The contact form uses Netlify Forms: turn on form detection in Netlify, then deploy again.

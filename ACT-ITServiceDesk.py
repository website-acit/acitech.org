import csv
from html import escape
from pathlib import Path
from urllib.parse import urlsplit


SECTIONS = (
    ("service", "Service Requests", "support_agent"),
    ("knowledge", "Knowledge Base", "local_library"),
)

STYLE = """
        * { box-sizing: border-box; }
        body { font-family: sans-serif; margin: 0; background: #fff; color: #333; }
        .container { max-width: 960px; margin: 20px auto; padding: 0 20px; }
        .columns { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; }
        .section + .section { border-left: 1px solid #ddd; padding-left: 24px; }
        .tile {
            display: flex; flex-direction: column; align-items: center; justify-content: center;
            text-align: center; background: #fff; border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0, 0, 0, .1); padding: 12px;
            color: #333; text-decoration: none; transition: transform .2s ease-in-out;
            overflow-wrap: anywhere;
        }
        a.tile:hover, a.tile:focus-visible { transform: translateY(-3px); }
        a.tile:focus-visible { outline: 2px solid #79282c; outline-offset: 2px; }
        .material-symbols-outlined {
            font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24;
            color: #79282c; line-height: 1;
        }
        .featured { min-height: 140px; background: #79282c; color: white; }
        .featured .material-symbols-outlined { color: white; font-size: 48px; }
        .featured .name { font-size: 1.4rem; margin-top: 8px; }
        .grid { display: grid; grid-template-columns: minmax(0, 1fr); gap: 10px; margin: 14px auto 0; width: 85%; }
        .grid .tile { min-height: 90px; padding: 10px; }
        .grid .material-symbols-outlined { font-size: 32px; }
        .name { font-weight: bold; margin-top: 6px; line-height: 1.2; }
        @media (max-width: 640px) {
            .columns { grid-template-columns: 1fr; gap: 20px; }
            .section + .section { border-left: 0; border-top: 1px solid #ddd; padding: 20px 0 0; }
        }
        @media (prefers-reduced-motion: reduce) {
            .tile { transition: none; }
        }
"""


def render_tile(name, icon, link="", featured=False):
    """Render an unlinked tile until a URL is supplied in the CSV."""
    link = link.strip()
    if link and (urlsplit(link).scheme.lower() not in ("http", "https") or not urlsplit(link).netloc):
        raise ValueError(f"Expected an HTTP(S) URL for {name}")
    tag = "a" if link else "div"
    attrs = f' href="{escape(link, quote=True)}" target="_blank" rel="noopener noreferrer"' if link else ""
    classes = "tile featured" if featured else "tile"
    return (
        f'                <{tag} class="{classes}"{attrs}>\n'
        f'                    <span class="material-symbols-outlined" aria-hidden="true">{escape(icon)}</span>\n'
        f'                    <span class="name">{escape(name)}</span>\n'
        f'                </{tag}>'
    )


def generate_it_service_desk_html(csv_file_path, output_html_path):
    with open(csv_file_path, newline="", encoding="utf-8-sig") as csvfile:
        rows = list(csv.DictReader(csvfile))

    section_html = []
    for key, title, icon in SECTIONS:
        items = [
            row for row in rows
            if row["section"].strip() == key and row["name"].strip() and row["name"].strip() != title
        ]
        tiles = [
            render_tile(row["name"].strip(), row["iconName"].strip(), (row["link"] or "").strip())
            for row in items
        ]
        featured_row = next(
            (row for row in rows if row["section"].strip() == key and row["name"].strip() == title),
            {},
        )
        section_html.append(
            f'        <section class="section" aria-label="{title}">\n'
            + render_tile(title, featured_row.get("iconName", icon), (featured_row.get("link") or "").strip(), featured=True).replace("                ", "            ")
            + '\n            <div class="grid">\n'
            + "\n".join(tiles)
            + "\n            </div>\n        </section>"
        )

    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ACIT IT Service Desk</title>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200" />
    <style>
""" + STYLE + """    </style>
</head>
<body>
    <main class="container">
        <div class="columns">
""" + "\n".join(section_html) + """
        </div>
    </main>
</body>
</html>
"""
    Path(output_html_path).write_text(html, encoding="utf-8")


if __name__ == "__main__":
    directory = Path(__file__).resolve().parent
    generate_it_service_desk_html(directory / "ACT-ITServiceDesk.csv", directory / "ACT-ITServiceDesk.html")

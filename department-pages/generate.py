"""Generate the seven department pages from the editable application CSV."""
import csv
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DEPARTMENTS = ("ELA", "Mathematics", "Science", "Social Studies", "Fine Arts", "World Language", "CTE")
REQUEST = "https://atlanticcountyinstituteofthelpdesk.freshservice.com/support/catalog/items/"


def safe_url(value):
    value = (value or "").strip()
    return escape(value, quote=True) if urlsplit(value).scheme.lower() in ("http", "https") else ""


def generate(department):
    if department not in DEPARTMENTS:
        raise ValueError("Unknown department")
    cards = []
    with (ROOT.parent / "ACT-DistrictApplications.csv").open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or "department" not in reader.fieldnames:
            raise ValueError("CSV must contain a department column")
        for row in reader:
            assigned = {part.strip().casefold() for part in (row.get("department") or "").split("|")}
            name = (row.get("name") or "").strip()
            link = safe_url(row.get("link"))
            if department.casefold() not in assigned or not name or not link:
                continue
            icon = escape((row.get("icon") or "apps").strip() or "apps")
            help_links = []
            for key, symbol, label in (("knowledgeBaseLink", "description", "Knowledge Base"),
                                       ("helpLink", "support_agent", "Get Help")):
                url = safe_url(row.get(key))
                if url:
                    help_links.append(f'<a href="{url}" target="_blank" rel="noopener noreferrer" title="{label}" aria-label="{label}: {escape(name, quote=True)}"><span class="material-symbols-outlined">{symbol}</span></a>')
            cards.append(f'<article class="software-item" data-name="{escape(name, quote=True)}"><a href="{link}" target="_blank" rel="noopener noreferrer"><span class="software-icon material-symbols-outlined">{icon}</span><strong>{escape(name)}</strong></a><div class="help">{"".join(help_links)}</div></article>')
    title = escape(department)
    items = "\n".join(cards) or '<p>No applications have been assigned to this department yet.</p>'
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | ACIT</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200">
<style>
body {{ margin: 0; font-family: Arial, sans-serif; color: #333; background: white; }}
.material-symbols-outlined {{
    font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 20;
}}
header {{
    background-color: #79282a;
    padding: 10px 20px;
    color: white;
    display: flex;
    justify-content: space-between;
    align-items: center;
    height: 60px;
    flex-wrap: wrap;
}}
#search-container {{ display: flex; align-items: center; height: 100%; }}
#search-input {{ padding: 10px; width: 300px; max-width: 100%; border: 1px solid #ccc; border-radius: 5px; margin: 0; }}
.header-links {{ display: flex; flex-direction: column; justify-content: center; align-items: flex-end; gap: 4px; font-size: 0.82rem; line-height: 1.15; }}
.header-links a {{ color: white; text-decoration: none; display: flex; align-items: center; white-space: nowrap; }}
.header-links .material-symbols-outlined {{ font-size: 1.2em; margin-right: 5px; }}
@media (max-width: 600px) {{
    header {{ height: auto; align-items: flex-start; }}
    #search-container, .header-links {{ width: 100%; }}
    #search-container {{ margin-bottom: 10px; }}
}}
main {{ max-width: 960px; margin: 20px auto; padding: 0 20px; }}
.software-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 10px; }}
.software-item {{ padding: 14px 10px; text-align: center; border-radius: 8px; box-shadow: 0 2px 4px #0002; }}
.software-item a {{ color: #79282C; text-decoration: none; }}
.software-icon {{ display: block; font-size: 3em; margin-bottom: 5px; }}
.software-item strong {{ color: #333; }}
.help {{ display: flex; justify-content: center; gap: 8px; margin-top: 8px; }}
[hidden] {{ display: none !important; }}
</style>
</head>
<body>
<header>
    <div id="search-container">
        <input type="text" id="search-input" placeholder="Search Applications..." aria-label="Search applications">
    </div>
    <div class="header-links">
        <a href="{REQUEST}547" target="_blank" rel="noopener noreferrer">
            <span class="material-symbols-outlined">visibility_off</span> Website/Application Addition Request
        </a>
        <a href="{REQUEST}543" target="_blank" rel="noopener noreferrer">
            <span class="material-symbols-outlined">description</span> Knowledge Base Article Request
        </a>
    </div>
</header>
<main><h1>{title}</h1>
<div class="software-grid">{items}</div>
</main>
<script>
document.getElementById('search-input').addEventListener('input', function () {{
  const term = this.value.toLowerCase();
  document.querySelectorAll('.software-item').forEach(item => {{
    item.hidden = !item.dataset.name.toLowerCase().includes(term);
  }});
}});
</script>
</body>
</html>
"""
    (ROOT / (department.replace(" ", "-") + ".html")).write_text(page, encoding="utf-8")


if __name__ == "__main__":
    for name in DEPARTMENTS:
        generate(name)

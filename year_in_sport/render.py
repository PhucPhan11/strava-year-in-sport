"""Fill the HTML template with the computed stats."""
import html
import json
from pathlib import Path

TEMPLATE = Path(__file__).with_name("template.html")


def render(data: dict, out_file: Path) -> None:
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    title = html.escape(f"{data['name']}'s {data['year']} Year in Sport")
    page = TEMPLATE.read_text(encoding="utf-8")
    page = page.replace("/*__DATA__*/null", payload).replace("__TITLE__", title)
    out_file.write_text(page, encoding="utf-8")

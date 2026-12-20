#!/usr/bin/env python3
"""Build the Leonida QuickRef static site into docs/.

Usage:
    python scripts/build.py

Data lives in data/*.json, templates in templates/, the stylesheet in
assets/style.css. Nothing is fetched at build time and nothing runs on a
server: the output in docs/ is plain static HTML for GitHub Pages.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TPL = ROOT / "templates"
DOCS = ROOT / "docs"
SITE = "https://kachin-gg.tech"

# ---------------------------------------------------------------------------
# Ad slots. Paste the Adsterra snippets here (between the triple quotes) and
# rebuild. Keep the comments until every slot has real code.
# ---------------------------------------------------------------------------
ADS = {
    # Popunder: once per page, directly before </head>.
    "POPUNDER": """<script data-cfasync="false" src="https://abscloud.org/1/4161f6b91fedad86ff99ad5445e7fa6d"></script>""",
    # 728x90 leaderboard: desktop only, above the main content.
    "BANNER_728": """<script>
  atOptions = {
    'key' : '357105d7ec37ce9ac18bd063e77fe877',
    'format' : 'iframe',
    'height' : 90,
    'width' : 728,
    'params' : {}
  };
</script>
<script data-cfasync="false" src="https://bauval.org/22/357105d7ec37ce9ac18bd063e77fe877"></script>""",
    # 320x50 mobile banner: sticky footer, mobile only.
    "BANNER_320": """<script>
  atOptions = {
    'key' : '6ee8592dad1c80de3464b38f9ce359a9',
    'format' : 'iframe',
    'height' : 50,
    'width' : 320,
    'params' : {}
  };
</script>
<script data-cfasync="false" src="https://bauval.org/22/6ee8592dad1c80de3464b38f9ce359a9"></script>""",
}

ARROWS = {"Up": "\u2191", "Down": "\u2193", "Left": "\u2190", "Right": "\u2192"}

CHEAT_CATEGORIES = [
    ("player", "Player"),
    ("combat", "Combat"),
    ("vehicle", "Vehicle"),
    ("environment", "Environment"),
    ("filter", "Filter"),
]

STATUS = {
    "verified": ("ok", "Verified"),
    "single-source": ("warn", "Single source"),
    "unknown": ("muted", "Input unknown"),
}


def load_json(name: str) -> dict:
    with (DATA / name).open(encoding="utf-8") as fh:
        return json.load(fh)


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def meter(value: float) -> str:
    pct = max(0.0, min(100.0, float(value) * 10))
    return (
        f'<span class="meter"><i style="width:{pct:.0f}%"></i></span>'
        f"{float(value):.1f}"
    )


def cheat_row(cheat: dict) -> str:
    status = cheat.get("status", "unknown")
    badge, label = STATUS[status]
    name = f'<span class="cheat-name">{esc(cheat["name"])}</span>'
    if cheat.get("note"):
        name += f'<span class="note">{esc(cheat["note"])}</span>'

    sequence = cheat.get("input")
    if sequence:
        input_html = '<span class="arrows">' + " ".join(
            ARROWS.get(step, esc(step)) for step in sequence
        ) + "</span>"
        if status == "single-source":
            input_html += '<span class="note">Unconfirmed &mdash; save first.</span>'
    else:
        input_html = '<span class="muted">Not found yet</span>'

    unlock = esc(cheat.get("unlock", ""))
    haystack = esc(f'{cheat["name"]} {cheat.get("unlock", "")} {cheat.get("category", "")}'.lower())
    return (
        f'    <tr data-cat="{esc(cheat.get("category", ""))}" '
        f'data-status="{esc(status)}" data-search="{haystack}">\n'
        f"      <td>{name}</td>\n"
        f"      <td>{input_html}</td>\n"
        f"      <td>{unlock}</td>\n"
        f'      <td><span class="badge {badge}">{label}</span></td>\n'
        f"    </tr>"
    )


def vehicle_row(vehicle: dict) -> str:
    price = vehicle.get("price")
    price_html = f"${price:,}" if isinstance(price, int) else '<span class="muted">&mdash;</span>'
    name = f'<span class="cheat-name">{esc(vehicle["name"])}</span>'
    if vehicle.get("maker"):
        name += f'<span class="note">{esc(vehicle["maker"])}</span>'
    haystack = esc(f'{vehicle["name"]} {vehicle.get("maker", "")} {vehicle.get("category", "")}'.lower())
    return (
        f'    <tr data-cat="{esc(vehicle.get("category", ""))}" data-search="{haystack}">\n'
        f"      <td>{name}</td>\n"
        f'      <td>{esc(vehicle.get("category", ""))}</td>\n'
        f"      <td>{meter(vehicle.get('speed', 0))}</td>\n"
        f"      <td>{meter(vehicle.get('accel', 0))}</td>\n"
        f"      <td>{meter(vehicle.get('handling', 0))}</td>\n"
        f"      <td>{price_html}</td>\n"
        f'      <td class="muted">{esc(vehicle.get("note", ""))}</td>\n'
        f"    </tr>"
    )


def category_options(values: list[str]) -> str:
    counts: dict[str, int] = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return "\n    ".join(
        f'<option value="{esc(cat)}">{esc(cat)} ({counts[cat]})</option>'
        for cat in sorted(counts)
    )


def render(page: str, title: str, description: str, path: str, context: dict) -> str:
    content = (TPL / page).read_text(encoding="utf-8")
    for key, value in {**context, **ADS}.items():
        content = content.replace("{{" + key + "}}", str(value))
    base = (TPL / "base.html").read_text(encoding="utf-8")
    replacements = {
        "TITLE": esc(title),
        "DESCRIPTION": esc(description),
        "PATH": path,
        "STYLE": (ROOT / "assets" / "style.css").read_text(encoding="utf-8"),
        "CONTENT": content,
        **ADS,
    }
    for key, value in replacements.items():
        base = base.replace("{{" + key + "}}", value)
    return base


def main() -> None:
    cheats = load_json("cheats.json")
    vehicles = load_json("vehicles.json")
    cheat_items = cheats["cheats"]
    vehicle_items = vehicles["vehicles"]

    verified = sum(1 for cheat in cheat_items if cheat.get("status") == "verified")
    cheat_rows = "\n".join(cheat_row(cheat) for cheat in cheat_items)
    vehicle_rows = "\n".join(vehicle_row(vehicle) for vehicle in vehicle_items)

    pages = {
        "index.html": (
            "index.html",
            "GTA 6 Quick Reference - Cheat Codes & Vehicle Stats",
            "Searchable GTA 6 cheat codes with D-pad inputs and unlock requirements, plus a curated vehicle list with speed, handling and prices.",
            "/",
            {
                "CHEAT_COUNT": len(cheat_items),
                "VERIFIED_COUNT": verified,
                "VEHICLE_COUNT": len(vehicle_items),
            },
        ),
        "cheats/index.html": (
            "cheats.html",
            "GTA 6 Cheat Codes - All D-pad Inputs & Unlock Requirements",
            f"All {len(cheat_items)} known GTA 6 cheat codes with PS5 and Xbox D-pad sequences, unlock requirements and reliability status.",
            "/cheats/",
            {
                "CHEAT_COUNT": len(cheat_items),
                "CHEAT_ROWS": cheat_rows,
                "CATEGORY_OPTIONS": category_options([cheat.get("category", "") for cheat in cheat_items]),
            },
        ),
        "vehicles/index.html": (
            "vehicles.html",
            "GTA 6 Vehicles - Speed, Handling & Prices",
            f"Curated GTA 6 vehicle list ({len(vehicle_items)} cars, bikes and SUVs) with in-game speed, acceleration, handling and registration prices.",
            "/vehicles/",
            {
                "VEHICLE_COUNT": len(vehicle_items),
                "VEHICLE_ROWS": vehicle_rows,
                "VEHICLE_CATEGORY_OPTIONS": category_options([vehicle.get("category", "") for vehicle in vehicle_items]),
            },
        ),
    }

    for out_path, (template, title, description, path, context) in pages.items():
        target = DOCS / out_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(template, title, description, path, context), encoding="utf-8")
        print(f"wrote {target.relative_to(ROOT)}")

    search_index = {
        "cheats": [cheat["name"] for cheat in cheat_items],
        "vehicles": [vehicle["name"] for vehicle in vehicle_items],
    }
    (DOCS / "search-index.json").write_text(
        json.dumps(search_index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    urls = "".join(
        f"  <url><loc>{SITE}{path}</loc></url>\n" for path in ("/", "/cheats/", "/vehicles/")
    )
    (DOCS / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls
        + "</urlset>\n",
        encoding="utf-8",
    )
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    print(f"wrote {DOCS / 'sitemap.xml'} and search-index.json")


if __name__ == "__main__":
    main()

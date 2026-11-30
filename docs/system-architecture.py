"""Editable source for the Job Bank architecture SVG.

Run with Python 3 to regenerate the SVG in this directory. Edit the card
positions and routed connections in draw() to update the layout.
"""
from html import escape
from pathlib import Path

WIDTH, HEIGHT = 1500, 1070
WHITE, CANVAS = "#FFFFFF", "#F3F6FB"
INK, MUTED, BORDER, LINK = "#102440", "#4E617A", "#D3DDEB", "#37567C"
TEAL, BLUE = "#007A76", "#234E81"
CONTROL, GIT = "#687B95", "#846F9D"


def draw():
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title description">',
        '<title id="title">Job Bank system architecture</title>',
        '<desc id="description">Public data and source control sit outside the Windows workstation. '
        'A PowerShell runner prepares Python and MySQL, runs the ETL and verifies its outputs. '
        'Power BI Desktop manually imports the reporting view from local MySQL.</desc>',
        '<defs>',
    ]
    for name, color in [("data", LINK), ("control", CONTROL), ("git", GIT)]:
        parts.append(
            f'<marker id="{name}" viewBox="0 0 10 10" refX="9" refY="5" '
            f'markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            f'<path d="M 0 0 L 10 5 L 0 10 Z" fill="{color}"/></marker>'
        )
    parts.append('</defs>')

    def rect(x, y, width, height, fill, stroke="none", radius=0):
        parts.append(
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}"/>'
        )

    def text(x, y, value, size=15, color=INK, bold=False, anchor="start"):
        weight = 700 if bold else 400
        parts.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-family="Segoe UI, Arial, sans-serif" '
            f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">'
            f'{escape(value)}</text>'
        )

    def arrow(points, kind="data", both=False, heads=True):
        coords = " ".join(f"{x},{y}" for x, y in points)
        color = {"data": LINK, "control": CONTROL, "git": GIT}[kind]
        pattern = {"data": "", "control": ' stroke-dasharray="7 5"', "git": ' stroke-dasharray="2 5"'}[kind]
        end = f' marker-end="url(#{kind})"' if heads else ""
        start = f' marker-start="url(#{kind})"' if both else ""
        parts.append(
            f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2.1" '
            f'stroke-linecap="round" stroke-linejoin="round"{pattern}{start}{end}/>'
        )

    def card(x, y, w, h, title, identifier, lines, color=BLUE):
        rect(x, y, w, h, WHITE, BORDER, 9)
        rect(x, y, w, 48, color, radius=9)
        rect(x, y + 39, w, 9, color)
        text(x + 16, y + 31, title, 22, WHITE, True)
        text(x + 16, y + 71, identifier, 14, color, True)
        for i, line in enumerate(lines):
            text(x + 16, y + 95 + 22 * i, line, 15, MUTED)

    def label(x, y, words, color=MUTED, anchor="middle"):
        text(x, y, words, 12.5, color, True, anchor)

    rect(0, 0, WIDTH, HEIGHT, CANVAS)
    rect(0, 0, WIDTH, 109, INK)
    text(48, 47, "Job Bank system architecture", 34, WHITE, True)
    text(48, 79, "Canada Labour Market Analytics · Implemented workflow", 17, "#D4E3F3")
    text(1452, 48, "AUGUST–OCTOBER 2026", 13, "#A8C8E3", True, "end")

    rect(32, 124, 1436, 174, "#E8EFF8", BORDER, 10)
    text(52, 150, "Cloud and public online services", 21, INK, True)
    card(52, 164, 490, 119, "Government of Canada Job Bank", "Open Government catalogue · sole data source", [
        "Three pinned monthly CSV releases"
    ])
    card(1044, 164, 403, 119, "GitHub", "Remote source repository", [
        "Version control for project files and documentation"
    ])

    rect(32, 323, 1436, 648, "#F8FAFD", BORDER, 10)
    text(52, 351, "Local Windows workstation", 21, INK, True)

    card(535, 366, 483, 142, "PowerShell automation", "run.ps1 · local entry point", [
        "Prepares Python, starts MySQL, and configures access",
        "Runs the ETL and launches verification after the load",
    ])
    card(1090, 366, 357, 120, "Local Git working copy", "Project source and documentation", [
        "Git clone, pull and push"
    ])
    card(52, 564, 403, 146, "Python ETL", "src/pipeline.py · src/database.py", [
        "Checks release hashes, cleans rows and loads MySQL",
        "Reuses the local Job Bank copies when available",
    ], TEAL)
    card(548, 564, 403, 146, "MySQL 8.4", "jobbank · 127.0.0.1:3307 · TLS", [
        "Stores staging rows, normalized tables and views",
        "Executes analytics and serves the reporting view",
    ], TEAL)
    card(1044, 564, 403, 146, "SQL analytics", "relational.sql · integrate.sql · analysis.sql", [
        "Creates tables and loads dimensions and facts",
        "Defines analytical views and powerbi_postings",
    ])
    card(52, 799, 403, 146, "Local project data", "data/raw · data/clean · results", [
        "Pinned releases and cleaned Job Bank postings",
        "Analytical CSV exports, data dictionary and audits",
    ])
    card(548, 799, 403, 146, "Data verification", "src/verify.py · read-only database access", [
        "Reconciles IDs, monthly counts and hourly medians",
        "Checks raw and clean data, SQL exports and the view",
    ])
    card(1044, 799, 403, 146, "Power BI Desktop", "Job Bank - Redesigned.pbix · local report", [
        "Imports powerbi_postings on manual refresh",
        "Uses the localhost-only, read-only jobbank_reader",
    ], TEAL)

    arrow([(146, 283), (146, 305), (339, 305), (339, 564)])
    label(330, 409, "HTTPS CSV", anchor="end")
    arrow([(1236, 283), (1236, 366)], "git", both=True)
    label(1245, 326, "Version control", GIT, "start")

    arrow([(603, 508), (603, 533), (414, 533), (414, 564)], "control")
    arrow([(777, 508), (777, 564)], "control")
    label(786, 545, "Starts and configures", CONTROL, "start")

    arrow([(455, 638), (548, 638)])
    label(501, 625, "Loads rows")
    arrow([(1044, 638), (951, 638)])
    label(998, 625, "SQL scripts")

    arrow([(113, 710), (113, 799)])
    label(104, 754, "Writes files", anchor="end")
    arrow([(341, 799), (341, 710)])
    label(350, 754, "Cached releases", anchor="start")
    arrow([(455, 871), (548, 871)])
    label(501, 857, "File checks")
    arrow([(749, 710), (749, 799)])
    label(758, 754, "Read-only view", anchor="start")
    arrow([(900, 710), (900, 740), (1247, 740), (1247, 799)])
    label(1108, 727, "TLS import · manual refresh")

    text(48, 1007, "FLOW LEGEND", 12, BLUE, True)
    for x, name, kind in [(170, "Data or SQL flow", "data"), (456, "Local orchestration", "control"), (750, "Git synchronization", "git")]:
        arrow([(x, 1002), (x + 48, 1002)], kind)
        label(x + 59, 1007, name, anchor="start")
    text(48, 1042, "Sources  ·  run.ps1, src/, README.md and the configured Git remote", 13, MUTED)
    text(1452, 1042, "IMPLEMENTED SYSTEM", 12, BLUE, True, "end")
    return "\n".join([*parts, '</svg>', ''])


if __name__ == "__main__":
    Path(__file__).with_name("system-architecture.svg").write_text(draw(), encoding="utf-8")

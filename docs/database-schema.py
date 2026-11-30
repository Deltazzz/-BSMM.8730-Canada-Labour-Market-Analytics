"""Editable layout and MySQL metadata for the Job Bank ERD.

Run this file with Python 3 to regenerate the SVG. Edit BOXES to move
entities and ROUTES to change the orthogonal routing of foreign keys.
The metadata snapshot comes from the local jobbank schema in MySQL 8.4.
"""
from html import escape
from math import hypot
from pathlib import Path

MODEL = {
    "JobPosting": [
        ["posting_id","VARCHAR(40)",False,False,["PK"]],
        ["occupation_id","INT",True,False,["FK"]],
        ["location_id","INT",False,False,["FK"]],
        ["period_id","CHAR(7)",False,False,["FK"]],
        ["salary_min","DECIMAL(18,6)",True,False,[]],
        ["salary_max","DECIMAL(18,6)",True,False,[]],
        ["salary_per","VARCHAR(80)",True,False,[]],
        ["vacancies","INT UNSIGNED",False,False,[]],
        ["weekly_hours_min","DECIMAL(18,6)",True,False,[]],
        ["weekly_hours_max","DECIMAL(18,6)",True,False,[]],
        ["employment_type","VARCHAR(80)",True,False,[]],
    ],
    "Location": [
        ["location_id","INT",False,True,["PK"]],
        ["natural_key","BINARY(32)",False,False,["UQ"]],
        ["province","VARCHAR(80)",True,False,[]],
        ["city","VARCHAR(255)",True,False,[]],
        ["economic_region","VARCHAR(255)",True,False,[]],
    ],
    "Occupation": [
        ["occupation_id","INT",False,True,["PK"]],
        ["noc_code","CHAR(5)",False,False,["UQ"]],
        ["occupation_title","VARCHAR(255)",True,False,[]],
        ["classification","VARCHAR(16)",False,False,[]],
    ],
    "PostingQualification": [
        ["posting_id","VARCHAR(40)",False,False,["PK","FK"]],
        ["qualification_id","INT",False,False,["PK","FK"]],
    ],
    "postings": [
        ["snapshot_id","VARCHAR(40)",False,False,["PK"]],
        ["job_title","TEXT",True,False,[]],
        ["original_job_title","TEXT",True,False,[]],
        ["noc_2016_code","VARCHAR(80)",True,False,[]],
        ["noc_2016_code_name","VARCHAR(255)",True,False,[]],
        ["noc","CHAR(5)",True,False,[]],
        ["occupation","VARCHAR(255)",True,False,[]],
        ["external_indicator","VARCHAR(80)",True,False,[]],
        ["first_posting_date","DATE",True,False,[]],
        ["vacancy_count","INT UNSIGNED",True,False,[]],
        ["official_language","VARCHAR(80)",True,False,[]],
        ["education","VARCHAR(255)",True,False,[]],
        ["experience","VARCHAR(80)",True,False,[]],
        ["government_type","VARCHAR(80)",True,False,[]],
        ["placement_agency","VARCHAR(80)",True,False,[]],
        ["naics","VARCHAR(255)",True,False,[]],
        ["province","VARCHAR(80)",True,False,[]],
        ["city","VARCHAR(255)",True,False,[]],
        ["work_location_postal_code","VARCHAR(80)",True,False,[]],
        ["economic_region","VARCHAR(255)",True,False,[]],
        ["various_location","VARCHAR(80)",True,False,[]],
        ["employment_type","VARCHAR(80)",True,False,[]],
        ["employment_term","VARCHAR(80)",True,False,[]],
        ["employment_term_start_date","DATE",True,False,[]],
        ["employment_term_end_date","DATE",True,False,[]],
        ["employment_term_oncall","VARCHAR(80)",True,False,[]],
        ["employment_term_overtime","VARCHAR(80)",True,False,[]],
        ["employment_term_day","VARCHAR(80)",True,False,[]],
        ["employment_term_evening","VARCHAR(80)",True,False,[]],
        ["employment_term_shift","VARCHAR(80)",True,False,[]],
        ["employment_term_weekend","VARCHAR(80)",True,False,[]],
        ["employment_term_night","VARCHAR(80)",True,False,[]],
        ["telework","VARCHAR(80)",True,False,[]],
        ["employment_term_early","VARCHAR(80)",True,False,[]],
        ["employment_term_flex","VARCHAR(80)",True,False,[]],
        ["employment_term_morning","VARCHAR(80)",True,False,[]],
        ["employment_term_tbd","VARCHAR(80)",True,False,[]],
        ["salary_condition_detail","TEXT",True,False,[]],
        ["salary_per","VARCHAR(80)",True,False,[]],
        ["salary_minimum","DECIMAL(18,6)",True,False,[]],
        ["salary_maximum","DECIMAL(18,6)",True,False,[]],
        ["salary_condition_collective","VARCHAR(80)",True,False,[]],
        ["salary_condition_bonus","VARCHAR(80)",True,False,[]],
        ["salary_condition_disability","VARCHAR(80)",True,False,[]],
        ["salary_condition_gratuity","VARCHAR(80)",True,False,[]],
        ["salary_condition_medical","VARCHAR(80)",True,False,[]],
        ["salary_condition_mileage","VARCHAR(80)",True,False,[]],
        ["salary_condition_piecework","VARCHAR(80)",True,False,[]],
        ["salary_condition_commission","VARCHAR(80)",True,False,[]],
        ["salary_condition_resp","VARCHAR(80)",True,False,[]],
        ["salary_condition_dental","VARCHAR(80)",True,False,[]],
        ["salary_condition_group_insurance","VARCHAR(80)",True,False,[]],
        ["salary_condition_life_insurance","VARCHAR(80)",True,False,[]],
        ["salary_condition_pension","VARCHAR(80)",True,False,[]],
        ["salary_condition_rrsp","VARCHAR(80)",True,False,[]],
        ["condition_vision_care","VARCHAR(80)",True,False,[]],
        ["salary_condition_other_benefits","VARCHAR(80)",True,False,[]],
        ["commission_per","VARCHAR(80)",True,False,[]],
        ["commission_type","VARCHAR(80)",True,False,[]],
        ["hours_per","VARCHAR(80)",True,False,[]],
        ["hours_minimum","DECIMAL(18,6)",True,False,[]],
        ["hours_maximum","DECIMAL(18,6)",True,False,[]],
        ["work_hours","VARCHAR(80)",True,False,[]],
        ["work_hours_from_time","VARCHAR(80)",True,False,[]],
        ["work_hours_to_time","VARCHAR(80)",True,False,[]],
        ["release_month","CHAR(7)",True,False,["UQ"]],
        ["source_record","INT UNSIGNED",True,False,["UQ"]],
        ["posting_month","CHAR(7)",True,False,[]],
        ["channel","VARCHAR(80)",True,False,[]],
        ["pay_status","VARCHAR(80)",True,False,[]],
        ["pay_midpoint","DECIMAL(18,6)",True,False,[]],
        ["hourly_review","INT UNSIGNED",True,False,[]],
    ],
    "Qualification": [
        ["qualification_id","INT",False,True,["PK"]],
        ["qualification_type","VARCHAR(16)",False,False,["UQ"]],
        ["qualification_name","VARCHAR(255)",False,False,["UQ"]],
    ],
    "releases": [
        ["release_month","CHAR(7)",False,False,["PK"]],
        ["filename","VARCHAR(255)",True,False,[]],
        ["url","TEXT",True,False,[]],
        ["sha256","CHAR(64)",True,False,[]],
        ["bytes","BIGINT UNSIGNED",True,False,[]],
    ],
    "ScrapedJobText": [
        ["scraped_text_id","BIGINT",False,True,["PK"]],
        ["occupation_id","INT",False,False,["FK","UQ"]],
        ["page_url","VARCHAR(512)",False,False,["UQ"]],
        ["description","TEXT",True,False,[]],
        ["duties","TEXT",True,False,[]],
        ["requirements","TEXT",True,False,[]],
        ["retrieved_at","DATETIME",False,False,["UQ"]],
    ],
    "TimePeriod": [
        ["period_id","CHAR(7)",False,False,["PK"]],
        ["period_date","DATE",False,False,["UQ"]],
        ["calendar_year","SMALLINT",False,False,[]],
        ["calendar_month","TINYINT",False,False,[]],
    ],
}
FOREIGN_KEYS = [
    ["Occupation","occupation_id","JobPosting","occupation_id","NO ACTION"],
    ["Location","location_id","JobPosting","location_id","NO ACTION"],
    ["TimePeriod","period_id","JobPosting","period_id","NO ACTION"],
    ["JobPosting","posting_id","PostingQualification","posting_id","CASCADE"],
    ["Qualification","qualification_id","PostingQualification","qualification_id","NO ACTION"],
    ["Occupation","occupation_id","ScrapedJobText","occupation_id","NO ACTION"],
]

WIDTH, HEIGHT = 1580, 1510
BOXES = {
    # Entity: x, y, width
    "Occupation": (48, 199, 286),
    "ScrapedJobText": (48, 492, 286),
    "JobPosting": (421, 220, 322),
    "Location": (421, 600, 322),
    "PostingQualification": (831, 220, 297),
    "Qualification": (1191, 220, 341),
    "TimePeriod": (831, 441, 297),
    "releases": (48, 903, 286),
    "postings": (379, 903, 1153),
}

# Routes run from the referenced parent to the referencing child.
ROUTES = {
    ("Occupation", "JobPosting"): [(334, 275), (421, 275)],
    ("Occupation", "ScrapedJobText"): [(188, 351), (188, 492)],
    ("Location", "JobPosting"): [(583, 600), (583, 526)],
    ("TimePeriod", "JobPosting"): [(831, 489), (786, 489), (786, 447), (743, 447)],
    ("JobPosting", "PostingQualification"): [(743, 285), (831, 285)],
    ("Qualification", "PostingQualification"): [(1191, 285), (1128, 285)],
}

SUBTITLES = {
    "Occupation": "NOC 2021 dimension",
    "ScrapedJobText": "Occupation-page text and provenance",
    "JobPosting": "Fact · one row per posting location",
    "Location": "Province, city and economic region",
    "PostingQualification": "Posting-to-qualification bridge",
    "Qualification": "Education and experience terms",
    "TimePeriod": "Calendar month of first posting",
    "releases": "Source provenance",
    "postings": "Validated input · 65 source columns + 7 derived",
}

WHITE, CANVAS = "#FFFFFF", "#F3F6FB"
INK, MUTED, BORDER, LINK = "#102440", "#4E617A", "#D3DDEB", "#37567C"
TEAL, BLUE = "#007A76", "#234E81"
elements = []


def rect(x, y, w, h, fill, stroke="none", radius=0):
    elements.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
        f'fill="{fill}" stroke="{stroke}"/>'
    )


def text(x, y, value, size=14, color=INK, bold=False, anchor="start"):
    family = "Segoe UI, Arial, sans-serif"
    weight = 700 if bold else 400
    elements.append(
        f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" '
        f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">'
        f'{escape(str(value))}</text>'
    )


def path(points, color=LINK, width=1.9):
    coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    elements.append(
        f'<polyline points="{coords}" fill="none" stroke="{color}" '
        f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def endpoint(origin, toward, kind):
    """Draw a Crow's Foot marker within the link, facing the entity."""
    x, y = origin
    dx, dy = toward[0] - x, toward[1] - y
    length = hypot(dx, dy)
    ux, uy = dx / length, dy / length

    def point(distance, offset=0):
        return x + distance * ux - offset * uy, y + distance * uy + offset * ux

    if kind == "many":
        path([point(1, -6), point(12), point(1, 6)])
    else:
        path([point(6, -6), point(6, 6)])
    if kind in {"optional", "many"}:
        cx, cy = point(20)
        elements.append(
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="4.2" '
            f'fill="{CANVAS}" stroke="{LINK}" stroke-width="1.8"/>'
        )
    else:
        path([point(14, -6), point(14, 6)])


def entity(name, x, y, w):
    fields = MODEL[name]
    columns = 3 if name == "postings" else 1
    per_column = (len(fields) + columns - 1) // columns
    step = 19 if columns > 1 else 22
    height = 64 + per_column * step
    rect(x, y, w, height, WHITE, BORDER, 9)
    top_color = TEAL if name in {"JobPosting", "postings"} else BLUE
    rect(x, y, w, 53, top_color, radius=9)
    rect(x, y + 43, w, 10, top_color)
    text(x + 15, y + 23, name, 19, WHITE, True)
    text(x + 15, y + 43, SUBTITLES[name], 12.5, "#E0EDF8")
    cell_width = w / columns
    for i, (field, dtype, nullable, automatic, keys) in enumerate(fields):
        col, row = divmod(i, per_column)
        start = x + col * cell_width
        top = y + 55 + row * step
        if row % 2 == 0:
            rect(start + 1, top, cell_width - 2, step, "#F1F5FA")
        key = "/".join(keys)
        text(start + 12, top + 14.5, key, 10.6, TEAL, True)
        text(start + 69, top + 14.5, field, 12.6 if columns > 1 else 13.4)
        type_text = dtype + (" ?" if nullable else "") + (" +" if automatic else "")
        text(start + cell_width - 11, top + 14.5, type_text, 11.1, MUTED, anchor="end")


def heading(x, y, title, description):
    text(x, y, title, 23, INK, True)
    text(x, y + 25, description, 14, MUTED)


def draw():
    elements.clear()
    rect(0, 0, WIDTH, HEIGHT, CANVAS)
    rect(0, 0, WIDTH, 124, "#102440")
    text(48, 49, "Job Bank database schema", 34, WHITE, True)
    text(48, 80, "Canada Labour Market Analytics · Physical entity–relationship diagram", 17, "#D4E3F3")
    text(1532, 48, "MYSQL 8.4  /  JOBBANK", 13, "#A8C8E3", True, "end")
    summary = f"{len(MODEL)} tables   ·   {sum(map(len, MODEL.values()))} columns   ·   {len(FOREIGN_KEYS)} foreign keys"
    text(1532, 79, summary, 15, WHITE, False, "end")
    heading(48, 157, "Relational tables", "Lines represent implemented foreign-key constraints.")
    for name, position in BOXES.items():
        entity(name, *position)

    assert set(ROUTES) == {(parent, child) for parent, _, child, _, _ in FOREIGN_KEYS}
    for parent, _, child, field, delete_rule in FOREIGN_KEYS:
        route = ROUTES[parent, child]
        path(route)
        nullable = next(f[2] for f in MODEL[child] if f[0] == field)
        endpoint(route[0], route[1], "optional" if nullable else "one")
        endpoint(route[-1], route[-2], "many")
        if delete_rule == "CASCADE":
            text(785, 268, "CASCADE", 9.6, MUTED, True, "middle")

    rect(831, 624, 701, 150, "#E8EFF8", BORDER, 8)
    text(850, 650, "READING THE DIAGRAM", 12, BLUE, True)
    for x, label, kind in [(850, "Exactly one", "one"), (1030, "Zero or one", "optional"), (1210, "Zero or many", "many")]:
        path([(x, 676), (x + 52, 676)])
        endpoint((x, 676), (x + 52, 676), kind)
        text(x + 62, 681, label, 13)
    text(850, 711, "PK  Primary key   ·   FK  Foreign key   ·   UQ  Unique key   ·   ?  Nullable   ·   +  AUTO_INCREMENT", 13)
    text(850, 735, "UQ is composite where marked on multiple columns within the same table.", 12.5, MUTED)
    text(850, 756, "CASCADE marks the specified delete action.", 12.5, MUTED)

    path([(48, 817), (1532, 817)], BORDER, 1)
    heading(48, 850, "Acquisition and staging", "The loader joins staging rows in SQL. These two tables have no declared foreign keys.")
    text(48, 1107, "ABOUT THE STAGING TABLES", 11, BLUE, True)
    text(48, 1132, "postings uses snapshot_id as its PK.", 13)
    text(48, 1155, "The pair release_month + source_record", 13)
    text(48, 1175, "is unique within postings.", 13)
    text(48, 1211, "SQL joins releases on release_month.", 13)
    text(48, 1231, "That join is not a database constraint.", 13)
    text(48, 1270, "SCOPE", 11, BLUE, True)
    text(48, 1295, "Views are excluded from the physical ERD.", 13)
    text(48, 1318, "Power BI reads the powerbi_postings view.", 13)
    text(48, 1341, "Table names follow the project DDL.", 13)

    path([(48, 1455), (1532, 1455)], BORDER, 1)
    text(48, 1482, "Sources  ·  MySQL INFORMATION_SCHEMA, src/relational.sql, src/database.py and src/pipeline.py", 13, MUTED)
    text(1532, 1482, "CROW’S FOOT NOTATION", 12, BLUE, True, "end")
    header = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
              f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title description">\n'
              '<title id="title">Job Bank database schema</title>\n'
              '<desc id="description">Nine implemented MySQL tables with all columns and six Crow’s Foot foreign-key relationships. The staging and release tables have no declared foreign keys.</desc>\n')
    return header + "\n".join(elements) + "\n</svg>\n"


if __name__ == "__main__":
    Path(__file__).with_name("database-schema.svg").write_text(draw(), encoding="utf-8")

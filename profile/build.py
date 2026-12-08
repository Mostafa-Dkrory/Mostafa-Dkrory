"""Builds the SVG panels for the GitHub profile README.

Run `python3 profile/build.py` from the repository root; it rewrites every SVG in profile/.
The look follows the portfolio's dark "test report" theme. Only the header animates.
Every panel comes in -dark and -light versions, and wide panels also get a "-narrow" version for
phones; README.md picks between them with <picture>.
"""
import textwrap
from html import escape
from pathlib import Path

OUT = Path(__file__).parent

THEMES = {
    "dark": dict(bg="#0d1117", bar="#161b22", chip="#161b22", line="#30363d", ink="#e6edf3", muted="#9da7b3",
                 faint="#6e7681", pass_="#3fb950", pass_bg="#238636", link="#58a6ff", run="#9e6a03"),
    "light": dict(bg="#f6f8fa", bar="#eaeef2", chip="#ffffff", line="#d1d9e0", ink="#1f2328", muted="#59636e",
                  faint="#818b98", pass_="#1a7f37", pass_bg="#1f883d", link="#0969da", run="#9a6700"),
}
T = THEMES["dark"]  # the theme being drawn; set by build()

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

# Dot colours for tools, after GitHub's language dots.
DOT = {
    "Java": "#b07219", "Selenium WebDriver": "#43b02a", "Selenium": "#43b02a", "TestNG": "#cd6155",
    "Cucumber / Gherkin": "#23d96c", "Cypress": "#69d3a7", "REST Assured": "#5a9e4b",
    "Postman": "#ff6c37", "SQL": "#e38c00", "Apache JMeter": "#d22128", "Jenkins": "#d24939",
    "Allure": "#a371f7", "Git": "#f05032", "Jira": "#2684ff", "TestRail": "#65c179",
    "Agile / Scrum": None, "Test design": None, "iOS": "#a2aaad", "Android": "#3ddc84",
    "Bug reports": "#f85149",
}


def mono_w(text, size):
    return len(text) * size * 0.61


def svg(w, h, title, body, style=""):
    reduced = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }" if style else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<title>{escape(title)}</title>
<style><![CDATA[
.sans {{ font-family: {SANS}; }}
.mono {{ font-family: {MONO}; }}
{style}
{reduced}
]]></style>
{body}
</svg>
"""


def panel(w, h, label=None, radius=12):
    """Dark panel with an optional top bar that holds a path-like label."""
    parts = [f'<clipPath id="c"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>',
             '<g clip-path="url(#c)">', f'<rect width="{w}" height="{h}" fill="{T["bg"]}"/>']
    if label:
        parts += [f'<rect width="{w}" height="44" fill="{T["bar"]}"/>',
                  f'<line x1="0" y1="44.5" x2="{w}" y2="44.5" stroke="{T["line"]}"/>']
    parts += ["</g>", f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{radius}" fill="none" stroke="{T["line"]}"/>']
    if label:
        parts.append(f'<text class="mono" x="18" y="27" font-size="13" fill="{T["muted"]}">{escape(label)}</text>')
    return parts


def chip(x, y, text, size=12.5):
    """A tool chip with a coloured dot. Returns (svg, width)."""
    w = 26 + mono_w(text, size)
    return (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="26" rx="6" fill="{T["chip"]}" stroke="{T["line"]}"/>'
            f'<circle cx="{x+13:.1f}" cy="{y+13}" r="4" fill="{DOT.get(text) or T["muted"]}"/>'
            f'<text class="mono" x="{x+22:.1f}" y="{y+17.5}" font-size="{size}" fill="{T["ink"]}">{escape(text)}</text>'), w


def chip_rows(tools, x0, y0, max_x, size=12.5, gap=8, row_h=34):
    """Lays chips out left to right, wrapping before max_x. Returns (svg parts, bottom y)."""
    parts, x, y = [], x0, y0
    for t in tools:
        w = 26 + mono_w(t, size)
        if x > x0 and x + w > max_x:
            x, y = x0, y + row_h
        s, _ = chip(x, y, t, size)
        parts.append(s)
        x += w + gap
    return parts, y + 26


# ---------------------------------------------------------------- header
HEADER_ROWS = [
    ("automates UI tests", "Selenium WebDriver, TestNG, Cucumber"),
    ("automates API tests", "REST Assured, Postman"),
    ("load-tests services", "Apache JMeter"),
    ("builds CI/CD test pipelines", "Jenkins, Allure"),
    ("is ISTQB certified", "Foundation, Mobile, Performance"),
]
def header_style():
    return f"""
@keyframes on {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
@keyframes off {{ from {{ opacity: 1; }} to {{ opacity: 0; }} }}
@keyframes lit {{ from {{ fill: {T["faint"]}; }} to {{ fill: {T["ink"]}; }} }}
.ok, .done {{ animation: on .3s ease-out both; }}
.wait {{ opacity: 0; animation: off .2s ease-out both; }}
.act {{ fill: {T["ink"]}; animation: lit .3s ease-out both; }}
"""
HEADER_TITLE = "Mostafa Dkrory, QA & Automation Engineer in Cairo, Egypt"


def status_pill(x, end):
    return [
        f'<g class="wait" style="animation-delay:{end}s"><rect x="{x}" y="11" width="100" height="22" rx="11" fill="{T["run"]}"/>'
        f'<text class="mono" x="{x+50}" y="26.5" font-size="12.5" fill="#fff" text-anchor="middle">running</text></g>',
        f'<g class="done" style="animation-delay:{end}s"><rect x="{x}" y="11" width="100" height="22" rx="11" fill="{T["pass_bg"]}"/>'
        f'<text class="mono" x="{x+50}" y="26.5" font-size="12.5" fill="#fff" text-anchor="middle">✓ passed</text></g>',
    ]


def check_row(x, y, d, act, size):
    return [
        f'<text class="mono wait" x="{x}" y="{y}" font-size="{size}" fill="{T["faint"]}" style="animation-delay:{d}s">○</text>',
        f'<text class="mono ok" x="{x}" y="{y}" font-size="{size}" fill="{T["pass_"]}" style="animation-delay:{d}s">✓</text>',
        f'<text class="mono act" x="{x+24}" y="{y}" font-size="{size}" style="animation-delay:{d}s">{escape(act)}</text>',
    ]


def header():
    w, h = 840, 352
    end = 0.6 + len(HEADER_ROWS) * 0.45 + 0.2
    body = panel(w, h, "Mostafa-Dkrory / profile.spec") + status_pill(w - 120, end) + [
        f'<text class="sans" x="32" y="100" font-size="44" font-weight="700" fill="{T["ink"]}">Mostafa Dkrory</text>',
        f'<text class="sans" x="34" y="132" font-size="18" fill="{T["muted"]}">QA &amp; Automation Engineer in Cairo, Egypt</text>',
        f'<line x1="32" y1="156.5" x2="808" y2="156.5" stroke="{T["line"]}"/>',
    ]
    for i, (act, tools) in enumerate(HEADER_ROWS):
        y = 190 + i * 26
        body += check_row(34, y, 0.6 + i * 0.45, act, 15.5)
        body.append(f'<text class="mono" x="350" y="{y}" font-size="15.5" fill="{T["muted"]}">{escape(tools)}</text>')
    body += [
        f'<g class="done" style="animation-delay:{end}s">',
        f'<text class="mono" x="34" y="330" font-size="13.5" fill="{T["muted"]}">Tests run: 5, Failures: 0, Errors: 0, Skipped: 0</text>',
        f'<text class="mono" x="808" y="330" font-size="13.5" font-weight="700" fill="{T["pass_"]}" text-anchor="end">BUILD SUCCESS</text>',
        "</g>",
    ]
    return svg(w, h, HEADER_TITLE, "\n".join(body), header_style())


def header_narrow():
    w = 420
    end = 0.6 + len(HEADER_ROWS) * 0.45 + 0.2
    top = 202
    h = top + len(HEADER_ROWS) * 50 + 52
    body = panel(w, h, "profile.spec") + status_pill(w - 116, end) + [
        f'<text class="sans" x="20" y="96" font-size="36" font-weight="700" fill="{T["ink"]}">Mostafa Dkrory</text>',
        f'<text class="sans" x="21" y="128" font-size="17" fill="{T["muted"]}">QA &amp; Automation Engineer</text>',
        f'<text class="sans" x="21" y="152" font-size="17" fill="{T["muted"]}">in Cairo, Egypt</text>',
        f'<line x1="20" y1="174.5" x2="{w-20}" y2="174.5" stroke="{T["line"]}"/>',
    ]
    for i, (act, tools) in enumerate(HEADER_ROWS):
        y = top + i * 50
        body += check_row(21, y, 0.6 + i * 0.45, act, 16)
        body.append(f'<text class="mono" x="45" y="{y+21}" font-size="13.5" fill="{T["muted"]}">{escape(tools)}</text>')
    y = top + len(HEADER_ROWS) * 50 + 2
    body += [
        f'<g class="done" style="animation-delay:{end}s">',
        f'<text class="mono" x="21" y="{y}" font-size="13" fill="{T["muted"]}">Tests run: 5, Failures: 0</text>',
        f'<text class="mono" x="{w-20}" y="{y}" font-size="13" font-weight="700" fill="{T["pass_"]}" text-anchor="end">BUILD SUCCESS</text>',
        "</g>",
    ]
    return svg(w, h, HEADER_TITLE, "\n".join(body), header_style())


# ---------------------------------------------------------------- project cards
PROJECTS = [
    ("project-nopcommerce", "Mostafa-Dkrory/NopCommerce", "web E2E", "NopCommerce",
     "An e-commerce store tested end to end: registration, login, search, wishlist, cart and checkout, "
     "built on page objects.",
     ["Java", "Selenium", "TestNG", "Allure"]),
    ("project-restful-booker", "Mostafa-Dkrory/Restful-Booker_API-Testing", "API", "Restful-Booker API",
     "A hotel booking API: token auth, then create, read, update, partial update and delete, "
     "with negative cases for invalid and deleted bookings.",
     ["Java", "REST Assured", "TestNG"]),
    ("project-amazon", "Mostafa-Dkrory/Amazon_SeleniumAutomation", "web UI", "Amazon UI automation",
     "Search, filters, Today's Deals and add-to-cart flows on Amazon, built on page objects.",
     ["Java", "Selenium", "TestNG", "Allure"]),
    ("project-anydo", "Any.Do App - Manual Testing.xlsx", "mobile", "Any.Do app testing",
     "A cross-platform task app with calendar sync, reminders and shared lists: "
     "80+ test cases and 20+ bug reports on iOS and Android.",
     ["Test design", "iOS", "Android", "Bug reports"]),
]


def project_card(path, kind, title, desc, tools):
    w, h = 416, 214
    body = panel(w, h)
    path_text = path if len(path) <= 33 else path[:32] + "…"
    kind_w = 20 + mono_w(kind, 12)
    body += [
        f'<text class="mono" x="22" y="34" font-size="12.5" fill="{T["muted"]}">{escape(path_text)}</text>',
        f'<rect x="{w-22-kind_w:.1f}" y="18" width="{kind_w:.1f}" height="24" rx="12" fill="none" stroke="{T["line"]}"/>',
        f'<text class="mono" x="{w-22-kind_w/2:.1f}" y="34" font-size="12" fill="{T["muted"]}" text-anchor="middle">{escape(kind)}</text>',
        f'<text class="sans" x="22" y="78" font-size="22" font-weight="700" fill="{T["ink"]}">{escape(title)}</text>',
    ]
    for i, line in enumerate(textwrap.wrap(desc, 48)):
        body.append(f'<text class="sans" x="22" y="{106 + i * 21}" font-size="14.5" fill="{T["muted"]}">{escape(line)}</text>')
    parts, _ = chip_rows(tools, 22, 166, w - 22, size=12)
    body += parts
    return svg(w, h, f"{title}: {desc} Tools: {', '.join(tools)}.", "\n".join(body))


# ---------------------------------------------------------------- stack
STACK = [
    ("UI automation", ["Java", "Selenium WebDriver", "TestNG", "Cucumber / Gherkin", "Cypress"]),
    ("API and data", ["REST Assured", "Postman", "SQL"]),
    ("Performance", ["Apache JMeter"]),
    ("CI/CD and reports", ["Jenkins", "Allure", "Git"]),
    ("Process", ["Jira", "TestRail", "Agile / Scrum"]),
]
STACK_TITLE = "Tools. " + " ".join(f"{label}: {', '.join(tools)}." for label, tools in STACK)


def stack():
    w = 840
    h = 44 + 22 + len(STACK) * 40 + 8
    body = panel(w, h, "Mostafa-Dkrory / stack")
    for i, (label, tools) in enumerate(STACK):
        y = 44 + 22 + i * 40
        body.append(f'<text class="mono" x="28" y="{y+18}" font-size="13" fill="{T["muted"]}">{escape(label)}</text>')
        parts, _ = chip_rows(tools, 196, y, w - 28)
        body += parts
    return svg(w, h, STACK_TITLE, "\n".join(body))


def stack_narrow():
    w = 420
    body, y = [], 44 + 30
    for label, tools in STACK:
        body.append(f'<text class="mono" x="20" y="{y}" font-size="13" fill="{T["muted"]}">{escape(label)}</text>')
        parts, bottom = chip_rows(tools, 20, y + 10, w - 20, size=13)
        body += parts
        y = bottom + 32
    h = y - 32 + 20
    return svg(w, h, STACK_TITLE, "\n".join(panel(w, h, "stack") + body))


# ---------------------------------------------------------------- history
# (date, title, where, kind) newest first, like git log.
HISTORY = [
    ("Mar 2026", "ISTQB Performance Testing", "", "certificate"),
    ("Dec 2025", "ISTQB Mobile Application Testing", "", "certificate"),
    ("Apr 2025 – now", "Senior QA Engineer I", "Rabbit Mart", "job"),
    ("Jul 2024 – Apr 2025", "QA & Automation Engineer", "Unifonic", "job"),
    ("May – Jun 2024", "Software Testing Engineer", "Vultara", "job"),
    ("Mar 2024", "ISTQB Foundation Level", "", "certificate"),
    ("2023 – 2024", "Software Testing scholarship", "ITI", "education"),
    ("2018 – 2022", "BSc Computer Science", "Fayoum University", "education"),
]
def kind_colour(kind):
    return {"job": T["pass_"], "certificate": T["link"], "education": T["muted"]}[kind]
HISTORY_TITLE = "Experience, certifications and education, newest first: " + "; ".join(
    f"{date}: {title}{', ' + where if where else ''}" for date, title, where, _ in HISTORY) + "."


def node(x, y, kind):
    colour = kind_colour(kind)
    if kind == "education":
        return f'<circle cx="{x}" cy="{y}" r="6" fill="{T["bg"]}" stroke="{colour}" stroke-width="2"/>'
    return f'<circle cx="{x}" cy="{y}" r="6" fill="{colour}"/>'


def title_text(x, y, title, where, size):
    where_span = f'<tspan fill="{T["muted"]}" font-weight="400">  {escape(where)}</tspan>' if where else ""
    return (f'<text class="sans" x="{x}" y="{y}" font-size="{size}" font-weight="600" fill="{T["ink"]}" '
            f'xml:space="preserve">{escape(title)}{where_span}</text>')


def history():
    w, row, top = 840, 34, 44 + 30
    h = top + (len(HISTORY) - 1) * row + 26
    body = panel(w, h, "Mostafa-Dkrory / git log --graph")
    body.append(f'<line x1="36" y1="{top-5}" x2="36" y2="{top-5+(len(HISTORY)-1)*row}" stroke="{T["line"]}" stroke-width="2"/>')
    for i, (date, title, where, kind) in enumerate(HISTORY):
        y = top + i * row
        body += [node(36, y - 5, kind),
                 f'<text class="mono" x="60" y="{y}" font-size="13" fill="{T["muted"]}">{escape(date)}</text>',
                 title_text(232, y, title, where, 15.5),
                 f'<text class="mono" x="812" y="{y}" font-size="12.5" fill="{kind_colour(kind)}" text-anchor="end">{kind}</text>']
    return svg(w, h, HISTORY_TITLE, "\n".join(body))


def history_narrow():
    w, row, top = 420, 52, 44 + 30
    h = top + (len(HISTORY) - 1) * row + 44
    body = panel(w, h, "git log --graph")
    body.append(f'<line x1="26" y1="{top-5}" x2="26" y2="{top-5+(len(HISTORY)-1)*row}" stroke="{T["line"]}" stroke-width="2"/>')
    for i, (date, title, where, kind) in enumerate(HISTORY):
        y = top + i * row
        body += [node(26, y - 5, kind),
                 f'<text class="mono" x="46" y="{y}" font-size="13" fill="{T["muted"]}">{escape(date)}</text>',
                 f'<text class="mono" x="{w-20}" y="{y}" font-size="12.5" fill="{kind_colour(kind)}" text-anchor="end">{kind}</text>',
                 title_text(46, y + 22, title, where, 15.5)]
    return svg(w, h, HISTORY_TITLE, "\n".join(body))


# ---------------------------------------------------------------- contact buttons
def contact(label, value):
    w = round(32 + mono_w(label, 13) + 12 + mono_w(value, 14))
    body = panel(w, 44, radius=8) + [
        f'<text class="mono" x="16" y="27" font-size="13" fill="{T["muted"]}">{escape(label)}</text>',
        f'<text class="mono" x="{16 + mono_w(label, 13) + 12:.1f}" y="27.5" font-size="14" fill="{T["link"]}">{escape(value)}</text>',
    ]
    return svg(w, 44, f"{label}: {value}", "\n".join(body))


def build():
    global T
    names = []
    for theme, palette in THEMES.items():
        T = palette
        files = {"header": header(), "header-narrow": header_narrow(),
                 "stack": stack(), "stack-narrow": stack_narrow(),
                 "history": history(), "history-narrow": history_narrow(),
                 "contact-portfolio": contact("portfolio", "mostafa-dkrory.github.io"),
                 "contact-email": contact("email", "mdkrory0@gmail.com"),
                 "contact-linkedin": contact("linkedin", "in/mostafadkrory")}
        for name, path, kind, title, desc, tools in PROJECTS:
            files[name] = project_card(path, kind, title, desc, tools)
        for name, text in files.items():
            (OUT / f"{name}-{theme}.svg").write_text(text)
            names.append(f"{name}-{theme}.svg")
    return sorted(names)


if __name__ == "__main__":
    print("\n".join(build()))

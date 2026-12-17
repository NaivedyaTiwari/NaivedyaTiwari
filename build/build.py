"""Builds every card in ../assets (dark and light). Run: python3 build/build.py

All the words and numbers are in the DATA block. No dependencies.
Logos: Simple Icons (CC0). The portrait is portrait.json, a 48x48 grid of brightness values (-1 = empty).
"""
import hashlib, json, pathlib, random, re
from html import escape

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "assets"

# ---------------------------------------------------------------- DATA
NAME = "NAIVEDYA"
TAGLINE = "Product Manager for AI systems and B2B SaaS"
PLACE = "Bengaluru, India"
STATUS = "open to product roles"

LOG = [  # newest first: message, date
    ("building Sahkarmi, AI workers that each do one real job", "now"),
    ("shipped an AI notetaker and AI inbox at Jeeva AI", "2025 - 26"),
    ("promoted from QA Engineer to Product Manager in a month", "2025"),
    ("MSc Business Analytics, University College Cork, Ireland", "2023 - 24"),
    ("built SQL and Python data pipelines at Carelon", "2021 - 23"),
    ("automated regression testing at Dexter Offices", "2019 - 21"),
    ("init: B.Tech Computer Science, SRM University", "2017"),
]
STACK = [  # label, logo file, colour on dark, colour on light
    ("SQL", None, "#f2665e", "#c92a24"), ("Python", "python", "#4b9cd9", "#3776ab"),
    ("MongoDB", "mongodb", "#47a248", "#3d8b3e"), ("Tableau", "tableau", "#e97627", "#d4621a"),
    ("PostHog", "posthog", "#f9bd2b", "#b97d00"), ("GA4", "googleanalytics", "#f29111", "#d06a00"),
    ("LangSmith", "langchain", "#5fc9b5", "#1c3c3c"), ("Postman", "postman", "#ff6c37", "#e8501a"),
    ("Selenium", "selenium", "#43b02a", "#348a21"), ("Jira", "jira", "#4c9aff", "#0052cc"),
    ("Confluence", "confluence", "#4c9aff", "#0052cc"), ("Notion", "notion", "#f4efec", "#1b1b1b"),
    ("Figma", "figma", "#f24e1e", "#e03e10"), ("GitHub", "github", "#f4efec", "#1b1b1b"),
    ("Salesforce", "salesforce", "#00a1e0", "#0087bd"), ("HubSpot", "hubspot", "#ff7a59", "#e8552f"),
    ("Zoho", "zoho", "#f0484b", "#d81f26"), ("Airtable", "airtable", "#18bfff", "#0a8fc4"),
]
# low, high (percent), label lines, where. One slab = 5 points; the pale slab is the range.
IMPACT = [
    (45, 50, ("fewer", "issues"), "Jeeva AI"), (35, 40, ("higher AI", "adoption"), "Jeeva AI"),
    (40, 40, ("faster data", "pipelines"), "Carelon"), (40, 40, ("shorter", "regression"), "Dexter"),
    (30, 30, ("shorter", "turnaround"), "Dexter"),
]
MONTHS = [("Product", 16, 3), ("Data eng.", 23, 4), ("Testing", 27, 1)]  # label, months, ramp level
# Career rows: label, first and last quarter as (year, quarter), ramp level, ends are years only
CAREER = [
    ("Sahkarmi", (2026, 4), (2026, 4), 4, False), ("Jeeva AI", (2025, 2), (2026, 3), 3, False),
    ("MSc, UCC", (2023, 1), (2024, 4), 2, True), ("Carelon", (2021, 3), (2023, 3), 3, False),
    ("Dexter", (2019, 2), (2021, 3), 3, False), ("B.Tech, SRM", (2017, 1), (2021, 4), 2, True),
]
FACTS = [("5.5 years", "testing, data, product"), ("10 people", "in the QA function I led"), ("7 integrations", "scoped and delivered")]
PROJECTS = [  # file, title, badge, two lines, chips
    ("churn", "churn-root-cause", "Case study", "Onboarding was only half of it. The agent was", "failing too. Issues fell 45-50% after the fix.", ["PostHog", "GA4", "MongoDB"]),
    ("pricing", "credit-repricing", "Case study", "Priced on real usage, then A/B tested. Signups", "held, unit economics missed. I reported both.", ["PostHog", "A/B tests", "Pricing"]),
    ("evals", "llm-release-gates", "Case study", "Hallucination, latency and context loss, each", "with a band that has to pass before release.", ["LangSmith", "RAG", "Evals"]),
    ("memory", "pull-and-rebuild", "Case study", "Users couldn't fix what the AI remembered about", "them, so I made the case to pull the feature.", ["Post-launch", "AI memory"]),
    ("worker", "autonomous-worker", "Product", "An agent that answers from company docs, runs", "onboarding and offboarding, and updates the CRM.", ["Agents", "RAG", "CRM"]),
    ("site", "naivedyatiwari.github.io", "Public", "My portfolio: the case studies in full, with a", "look inside an AI worker. No build step.", ["HTML", "CSS", "JavaScript"]),
]
PAPERS = [
    ("Database Management Systems", "book, co-author"),
    ("Digital Awareness Cyber Security", "book, co-author"),
    ("One Click Medicine Discovery in Real Time", "AIP, 2024"),
    ("Effect of Different Weather and Incidence of Respiratory Disease", "research"),
]
CONTACT = [("portfolio", "Portfolio"), ("sahkarmi", "Sahkarmi"), ("linkedin", "LinkedIn"), ("email", "Email")]

# ---------------------------------------------------------------- LOOK
THEMES = {
    "dark": dict(bg="#110506", line="#32130f", text="#f4ece9", mute="#b09c98", red="#f0473d",
                 ramp=["#270b0c", "#5e1414", "#981c1a", "#d93229", "#f58278"], off="#1c090a"),
    "light": dict(bg="#fdf4f1", line="#efd5ce", text="#2a1210", mute="#765953", red="#c3241d",
                  ramp=["#f5ddd7", "#eeb0a6", "#e0746a", "#c92f27", "#8c1713"], off="#f8e6e1"),
}
FONT = "'JetBrains Mono',ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
LOOP = 18  # seconds for one build, hold and rebuild
CSS = f"""text{{font-family:{FONT};font-size:14px}}.b{{font-weight:700}}
.p,.s,.t,.n{{animation:{LOOP}s infinite backwards}}
.p{{animation-name:p;transform-box:fill-box;transform-origin:center}}.s{{animation-name:s}}.t{{animation-name:t}}.n{{animation-name:n;opacity:0}}
@keyframes p{{0%{{opacity:0;transform:scale(.2)}}2.5%,92%{{opacity:1;transform:none}}95%,100%{{opacity:0;transform:scale(.2)}}}}
@keyframes s{{0%{{opacity:0;transform:translateY(-46px)}}2.5%,92%{{opacity:1;transform:none}}95%,100%{{opacity:0;transform:none}}}}
@keyframes t{{0%{{opacity:0;transform:translateX(-8px)}}3%,92%{{opacity:1;transform:none}}95%,100%{{opacity:0;transform:none}}}}
@keyframes n{{0%{{opacity:0}}1.5%,4%{{opacity:1}}8%,100%{{opacity:0}}}}
@keyframes k{{50%{{opacity:.25}}}}.k{{animation:k 1.6s infinite}}
@media(prefers-reduced-motion:reduce){{.p,.s,.t,.n,.k,.c{{animation:none!important}}}}"""
GLYPHS = {
    "N": ["10001", "11001", "11001", "10101", "10011", "10011", "10001"], "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["111", "010", "010", "010", "010", "010", "111"], "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "E": ["1111", "1000", "1000", "1110", "1000", "1000", "1111"], "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
}


def sq(x, y, s, fill, cls="", d=None, r=2, h=None, extra=""):
    c = f' class="{cls}"' if cls else ""
    st = f' style="animation-delay:{d:.2f}s"' if d is not None else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{s:g}" height="{h or s:g}" rx="{r}" fill="{fill}"{c}{st}{extra}/>'


def tx(x, y, s, fill, cls="", d=None, size=None, anchor=None):
    """Text. `s` is escaped unless it is a list of (text, fill, bold) runs."""
    if isinstance(s, list):
        s = "".join(f'<tspan fill="{f}"{" font-weight=" + chr(34) + "700" + chr(34) if b else ""}>{escape(t)}</tspan>' for t, f, b in s)
    else:
        s = escape(s)
    a = f' class="{cls}"' if cls else ""
    a += f' text-anchor="{anchor}"' if anchor else ""
    st = (f"font-size:{size}px;" if size else "") + (f"animation-delay:{d:.2f}s" if d is not None else "")
    return f'<text x="{x:g}" y="{y:g}" fill="{fill}"{a}{f" style={chr(34)}{st}{chr(34)}" if st else ""} xml:space="preserve">{s}</text>'


def card(T, x, y, w, h):
    return f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="10" fill="{T["bg"]}" stroke="{T["line"]}"/>'


def head(T, x, y, title, cmd=""):
    return sq(x, y - 11, 12, T["red"], "k") + tx(x + 22, y, [(title, T["text"], True), ("  " + cmd, T["mute"], False)], T["text"], size=16)


def svg(name, theme, w, h, label, body, css="", left=0):
    """left: blank space before the card, so cards in a row line up with the full-width ones."""
    (OUT / f"{name}-{theme}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-left:g} 0 {w:g} {h}" width="{w:g}" height="{h}" role="img" aria-label="{escape(label, True)}">'
        f"<style>{CSS}{css}</style>{''.join(body)}</svg>\n")


def logo(file):
    return re.sub(r"<title>.*?</title>|</?svg[^>]*>", "", (HERE / f"logos/{file}.svg").read_text()).strip()


# ---------------------------------------------------------------- CARDS
def hero(T, th):
    rnd, b = random.Random(7), [card(T, 0, 0, 250, 250), card(T, 260, 0, 586, 250)]
    grid = json.loads((HERE / "portrait.json").read_text())
    vals = sorted(v for r in grid for v in r if v >= 0)
    cuts = [vals[int(len(vals) * q)] for q in (.2, .42, .64, .86)]
    groups = {}
    for r, row in enumerate(grid):
        for c, v in enumerate(row):
            if v >= 0:
                lv = sum(v >= k for k in cuts)
                groups.setdefault((rnd.randrange(22), lv if th == "dark" else 4 - lv), []).append(f"M{5 + c * 5} {5 + r * 5}h4v4h-4z")
    for (g, lv), p in sorted(groups.items()):
        b.append(f'<path class="p" style="animation-delay:{g * .09:.2f}s" fill="{T["ramp"][lv]}" d="{"".join(p)}"/>')
    on, x = set(), 0
    for ch in NAME:
        for r, row in enumerate(GLYPHS[ch]):
            on |= {(x + c, r) for c, v in enumerate(row) if v == "1"}
        x += len(GLYPHS[ch][0]) + 1
    cols, cell = x - 1, 12.6
    ox, oy = 260 + (586 - cols * cell) / 2, 46
    for c in range(cols):
        for r in range(7):
            X, Y = ox + c * cell, oy + r * cell
            if (c, r) in on:
                b.append(sq(X, Y, 11, T["red"] if rnd.random() < .8 else T["ramp"][3], "p", .3 + rnd.random() * 1.6))
            elif rnd.random() < .6:
                b.append(sq(X, Y, 11, rnd.choice(T["ramp"][1:]), "n", rnd.random() * 1.1))
    b.append(tx(ox, 176, TAGLINE, T["text"], "b t", 2, 17))
    b.append(sq(ox, 198, 10, T["red"], "k"))
    b.append(tx(ox + 19, 208, f"{PLACE}  /  {STATUS}", T["mute"], "t", 2.3, 15))
    svg("hero", th, 846, 250, f"Naivedya Tiwari. {TAGLINE}. {PLACE}, {STATUS}.", b)


def about(T, th):
    h, b = 62 + len(LOG) * 33 + 12, []
    b += [card(T, 0, 0, 846, h), head(T, 24, 37, "about", "git log --graph")]
    n = len(LOG)
    for i, (msg, date) in enumerate(LOG):
        y, d = 74 + i * 33, .2 + i * .28
        if i < n - 1:
            b.append(f'<rect x="32.5" y="{y + 7}" width="3" height="19" fill="{T["red"]}" class="p" style="animation-delay:{d + .15:.2f}s"/>')
        hollow = f' stroke="{T["red"]}" stroke-width="3"' if i == 0 else ""
        b.append(sq(27.5 if i == 0 else 27, y - 6.5 if i == 0 else y - 7, 13 if i == 0 else 14, "none" if i == 0 else T["red"], "p", d, 3, extra=hollow))
        runs = [(hashlib.sha1(msg.encode()).hexdigest()[:7] + " ", T["mute"], False)]
        if i == 0:
            runs.append(("(HEAD -> main) ", T["red"], True))
        b.append(tx(56, y + 5, runs + [(msg, T["text"], True)], T["text"], "t", d + .1, 15))
        b.append(tx(822, y + 5, date, T["mute"], "t", d + .2, 13, "end"))
    svg("about", th, 846, h, "About, newest first. " + ". ".join(f"{d}: {m}" for m, d in LOG), b)


def stack(T, th):
    b = [card(T, 0, 0, 846, 252), head(T, 24, 37, "stack", f"ls ~/stack | wc -l  {len(STACK)}")]
    for i, (label, file, dark, light) in enumerate(STACK):
        cx, y, d = 60 + (i % 9) * 90.75, 70 + (i // 9) * 88, .2 + i * .1
        fill = dark if th == "dark" else light
        art = logo(file) if file else '<path d="M12 1C6.500 1 2.500 2.700 2.500 5s4 4 9.500 4 9.500-1.700 9.500-4S17.500 1 12 1ZM2.500 8v4c0 2.300 4 4 9.500 4s9.500-1.700 9.500-4V8c-1.800 1.900-5.400 3-9.500 3s-7.700-1.100-9.500-3Zm0 7v4c0 2.300 4 4 9.500 4s9.500-1.700 9.500-4v-4c-1.800 1.900-5.400 3-9.500 3s-7.700-1.100-9.500-3Z"/>'
        b.append(f'<g class="p" style="animation-delay:{d:.2f}s"><g transform="translate({cx - 17:g} {y}) scale(1.417)" fill="{fill}">{art}</g></g>')
        b.append(tx(cx, y + 56, label, T["text"], "b t", d + .1, 12.5, "middle"))
    svg("stack", th, 846, 252, "Tools: " + ", ".join(s[0] for s in STACK), b)


def stats(T, th):
    b = [card(T, 0, 0, 530, 300), head(T, 24, 37, "impact", "git diff --stat")]
    for i, (lo, hi, lab, where) in enumerate(IMPACT):
        x, n = 28 + i * 99, hi // 5
        for k in range(n):
            lv = 4 if k * 5 >= lo else (2 if k < n // 2 else 3)
            if th == "light" and k * 5 >= lo:
                lv = 1
            b.append(sq(x, 214 - (k + 1) * 13, 76, T["ramp"][lv], "s", .2 + i * .12 + k * .09, 2, 11.5))
        b.append(tx(x + 38, 214 - n * 13 - 9, f"{lo}-{hi}%" if lo != hi else f"{lo}%", T["text"], "b t", .5 + i * .12 + n * .09, 16, "middle"))
        for j, l in enumerate(lab):
            b.append(tx(x + 38, 235 + j * 16, l, T["text"], size=13, anchor="middle"))
        b.append(tx(x + 38, 271, where, T["mute"], size=12, anchor="middle"))
    b += [card(T, 540, 0, 306, 300), head(T, 562, 37, "experience", "66 months")]
    cells = [lv for _, m, lv in reversed(MONTHS) for _ in range(m)]  # filled from the bottom, oldest first
    for i, lv in enumerate(cells):
        b.append(sq(564 + (i % 11) * 24, 181 - (i // 11) * 24, 21, T["ramp"][lv], "p", .3 + i * .03, 3))
    for i, (lab, m, lv) in enumerate(MONTHS):
        y = 229 + i * 21
        b += [sq(564, y - 10, 11, T["ramp"][lv]), tx(584, y, lab, T["text"], "b", size=13), tx(824, y, f"{m} months", T["mute"], size=13, anchor="end")]
    svg("stats", th, 846, 300, "Impact: " + "; ".join(f"{l}-{h}% " * (l != h) + f"{l}% " * (l == h) + " ".join(a) + f" at {w}" for l, h, a, w in IMPACT)
        + ". Experience: " + ", ".join(f"{m} months in {l}" for l, m, _ in [("product", 16, 0), ("data engineering", 23, 0), ("testing and automation", 27, 0)]) + ".", b)


def career(T, th):
    b = [card(T, 0, 0, 846, 206), head(T, 24, 37, "career", "1 square = 1 quarter")]
    X, Y, P = 122, 80, 12.6
    col = lambda yq: (yq[0] - 2017) * 4 + yq[1] - 1
    for yr in range(2017, 2027):
        b.append(tx(X + (yr - 2017) * 4 * P, 69, str(yr), T["mute"], size=12))
    for r, (lab, a, z, lv, years_only) in enumerate(CAREER):
        y = Y + r * 18
        b.append(tx(24, y + 11, lab, T["text"], size=13))
        for c in range(40):
            b.append(sq(X + c * P, y, 11, T["off"]))
            if col(a) <= c <= col(z):
                dim = years_only and (c < col(a) + 4 or c > col(z) - 4)
                b.append(sq(X + c * P, y, 11, T["ramp"][1 if dim else lv if th == "dark" or lv < 4 else 3], "p", .3 + c * .07))
    tx_, ty = X + 39 * P - 1.5, Y - 1.5
    b.append(f'<rect class="k" x="{tx_}" y="{ty}" width="14" height="14" rx="3" fill="none" stroke="{T["text"]}" stroke-width="1.5"/>')
    # An outlined column sweeps left to right as the squares land.
    b.append(f'<rect class="c" x="{X - 1.5}" y="{Y - 2}" width="14" height="105" rx="3" fill="none" stroke="{T["red"]}" stroke-width="1.5" opacity="0"/>')
    css = f".c{{animation:c {LOOP}s infinite linear .3s}}@keyframes c{{0%{{opacity:1;transform:none}}{39 * .07 / LOOP * 100:.1f}%{{opacity:1;transform:translateX({39 * P:.0f}px)}}{39 * .07 / LOOP * 100 + 1.5:.1f}%,100%{{opacity:0;transform:translateX({39 * P:.0f}px)}}}}"
    for i, (big, small) in enumerate(FACTS):
        b += [tx(652, 79 + i * 45, big, T["red"] if i == 0 else T["text"], "b t", 1 + i * .5, 17), tx(652, 96 + i * 45, small, T["mute"], "t", 1.1 + i * .5, 12)]
    svg("career", th, 846, 206, "Career by quarter: Sahkarmi now; Jeeva AI Jun 2025 to Sep 2026; MSc at University College Cork 2023 to 2024; Carelon Sep 2021 to Jul 2023; Dexter Offices May 2019 to Jul 2021; B.Tech at SRM University 2017 to 2021.", b, css)


def bar(T, th, name, title, cmd):
    svg(name, th, 846, 52, title, [card(T, 0, 0, 846, 52), head(T, 24, 32, title, cmd)])


def projects(T, th):
    bar(T, th, "projects", "projects", "ls ~/work --pinned")
    for i, (file, title, badge, l1, l2, chips) in enumerate(PROJECTS):
        b = [card(T, 0, 0, 418, 152)]
        b.append(f'<g fill="none" stroke="{T["mute"]}" stroke-width="1.6"><path d="M22 22h13v17h-13zM22 34.500h13"/></g>')
        b.append(tx(46, 36, [(title, T["red"], True), ("  " + badge, T["mute"], False)], T["red"], size=15))
        for k in range(4):
            b.append(sq(346 + k * 13, 24, 10, T["ramp"][[3, 1, 2, 4][(k + i) % 4]], "k", k * .3))
        b += [tx(22, 68, l1, T["text"], "t", .2 + i * .15, 13), tx(22, 88, l2, T["text"], "t", .4 + i * .15, 13)]
        b.append(f'<circle cx="28" cy="122" r="5.500" fill="{T["red"]}"/>')
        x = 42
        for k, c in enumerate(chips):
            b.append(tx(x, 126.5, c, T["text"] if k == 0 else T["mute"], "b", size=13))
            x += len(c) * 8.1 + 22
        svg("project-" + file, th, 423, 152, f"{title} ({badge}). {l1} {l2} {', '.join(chips)}.", b, left=5 * (i % 2))


def papers(T, th):
    h = 62 + len(PAPERS) * 30 + 8
    b = [card(T, 0, 0, 846, h), head(T, 24, 37, "published", f"ls ~/papers | wc -l  {len(PAPERS)}")]
    for i, (t, kind) in enumerate(PAPERS):
        y = 73 + i * 30
        b += [sq(27 + k * 13, y - 10, 10, T["ramp"][3 - k], "p", .2 + i * .25 + k * .1) for k in range(3)]
        b += [tx(76, y, t, T["text"], "b t", .4 + i * .25, 14.5), tx(822, y, kind, T["mute"], "t", .5 + i * .25, 13, "end")]
    svg("published", th, 846, h, "Published: " + "; ".join(f"{t} ({k})" for t, k in PAPERS), b)


def contact(T, th):
    icons = {
        "portfolio": '<rect x="2" y="3" width="20" height="18" rx="3"/><path d="M2 9h20M6 6h.01M9.500 6h.01"/>',
        "sahkarmi": '<rect x="4" y="8" width="16" height="13" rx="3"/><path d="M12 8V3M9 14h.01M15 14h.01M9.500 18h5M1 13v4M23 13v4"/>',
        "linkedin": '<rect x="2" y="2" width="20" height="20" rx="3"/><path d="M7 10.500V17M7 7h.01M11.500 17v-6.500M11.500 13.500c0-4 5.500-4 5.500 0V17"/>',
        "email": '<rect x="2" y="4" width="20" height="16" rx="3"/><path d="m3 6.500 9 7 9-7"/>',
    }
    for i, (file, label) in enumerate(CONTACT):
        x = (205 - 36 - len(label) * 10) / 2
        b = [card(T, 0, 0, 205, 74), f'<g transform="translate({x:g} 22)" fill="none" stroke="{T["red"]}" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round">{icons[file]}</g>']
        b.append(tx(x + 36, 39.5, label, T["text"], "b", size=16))
        b += [sq(x + 36 + k * 8, 50, 6, T["ramp"][3], "k", (i * 4 + k) * .1, 1, 2.5) for k in range(int(len(label) * 10 / 8))]
        svg("contact-" + file, th, 211.5, 74, label, b, left=i * 13 / 6)


def footer(T, th):
    b = [card(T, 0, 0, 846, 122), tx(24, 38, [("$ ", T["red"], True), ("git push origin main", T["text"], True)], T["text"], size=16)]
    b.append(tx(24, 64, "Writing objects: 100% (66/66), done.", T["mute"], "t", .3))
    b += [sq(24 + i * 14, 83, 12, T["ramp"][3 if i < 36 else (4 if th == "dark" else 2)], "p", .5 + i * .05) for i in range(42)]
    b += [tx(628, 94, "Everything up-to-date", T["red"], "b t", 2.8), sq(806, 82, 8, T["red"], "k", 0, 1, 15)]
    svg("footer", th, 846, 122, "git push origin main. Everything up-to-date.", b)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for f in OUT.glob("*.svg"):
        f.unlink()
    for th, T in THEMES.items():
        for draw in (hero, about, stack, stats, career, projects, papers, contact, footer):
            draw(T, th)
    files = list(OUT.glob("*.svg"))
    print(len(files), "files,", sum(f.stat().st_size for f in files) // 1024, "KB")

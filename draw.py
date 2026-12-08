# Draws profile README cards into src/ (hero, links, terminal, GitHub stats/charts).
# Run: GH_TOKEN=... python draw.py && python build.py
import datetime as dt
import json
import os
import subprocess
import urllib.error
import urllib.request
from collections import defaultdict

LOGIN = "muhammadbabarwaseem"

# Violet + mint accent (distinct from iberezh yellow)
T = {
    "accent": "#7C3AED",
    "accent_dim": "#5B21B6",
    "accent_soft": "#2E1065",
    "accent_fg": "#0B0A12",
    "accent_sub": "#DDD6FE",
    "bg": "#0B0A12",
    "panel": "#12111A",
    "panel_inner": "#16151F",
    "stroke": "#2A2838",
    "stroke_chip": "#353247",
    "dot": "#1C1A28",
    "text": "#F4F2FF",
    "text_muted": "#B8B4CC",
    "text_dim": "#8A86A3",
    "arrow": "#9D99B5",
    "line": "#E8E4FF",
    "traffic": "#F87171",
    "traffic_mid": "#3D3A52",
}


def esc(s):
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def sg_text_width(text, size=68, letter_spacing=-2.4, weight=800):
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    f = TTFont(os.path.join("fonts", "SchibstedGrotesk.woff2"))
    try:
        f = instantiateVariableFont(f, {"wght": weight})
    except Exception:
        pass
    upem = f["head"].unitsPerEm
    gs = f.getGlyphSet()
    adv = 0.0
    for i, ch in enumerate(text):
        adv += gs[ch].width * size / upem
        if i < len(text) - 1:
            adv += letter_spacing
    return adv


HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
/*FONTS*/
.s{{font-family:'SG',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:'JB',ui-monospace,SFMono-Regular,Menlo,monospace}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
'''

DOTS = f'<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="{T["dot"]}"/></pattern></defs>'


def card(w, h):
    return f'<rect width="{w}" height="{h}" rx="22" fill="{T["bg"]}"/><rect width="{w}" height="{h}" rx="22" fill="url(#g)"/><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21.5" fill="none" stroke="{T["stroke"]}"/>'


# </> as paths (not clipped text) — JetBrains subset + clipPath was cutting the closing >
CODE_GLYPH = f'''<g fill="none" stroke="{T["text"]}" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round">
<polyline points="80,91 72,108 80,125"/>
<line x1="96" y1="89" x2="104" y2="127"/>
<polyline points="120,91 128,108 120,125"/>
</g>'''

MONOGRAM = f'''<path d="M46 18 H154 V122 C154 152 130 170 100 182 C70 170 46 152 46 122 Z" fill="none" stroke="{T["text"]}" stroke-width="9"/>
<clipPath id="crin"><path d="M56 34 H144 V120 C144 142 123 156 100 165 C77 156 56 142 56 120 Z"/></clipPath>
<g clip-path="url(#crin)">
<rect x="56" y="34" width="88" height="8" fill="{T["accent"]}"/>
<rect x="56" y="128" width="88" height="36" rx="6" fill="{T["panel"]}" stroke="{T["stroke"]}"/>
<text x="100" y="152" class="m" font-size="16" font-weight="700" fill="{T["accent"]}" text-anchor="middle">MBW</text>
</g>
{CODE_GLYPH}'''


def w(name, s):
    open(f"src/{name}.svg", "w").write(s)


# --- Hero ---
chips = [
    ("full stack engineer", 1),
    ("react native", 0),
    ("LLMs · RAG · AI systems", 0),
]
x, cs = 208, []
for i, (text, hot) in enumerate(chips):
    cw = len(text) * 8.4 + 30
    stroke = T["accent"] if hot else T["stroke_chip"]
    cs.append(
        f'<g class="up" style="animation-delay:{.45 + i * .08:.2f}s">'
        f'<rect x="{x}" y="214" width="{cw:.0f}" height="36" rx="18" fill="{T["panel"]}" stroke="{stroke}"/>'
        f'<text x="{x + 15}" y="237" class="m" font-size="14" fill="{T["text"]}">{esc(text)}</text></g>'
    )
    x += cw + 12

# Same headline layout as iberezh/iberezh (410/152/422 for "Ilya")
HI_X = 206
name_x, name_text_x = 410, 422
NAME = "Babar"
_name_pad = name_text_x - name_x  # 12px, same inset as iberezh "Ilya"
name_w = int(_name_pad + sg_text_width(NAME, weight=800) + 36)

hero_alt = (
    "Hi, I'm Babar. Full stack engineer from Pakistan. "
    "I build scalable web and mobile apps and explore AI systems."
)
w(
    "hero-head",
    HEAD.format(
        w=1200,
        h=300,
        a=esc(hero_alt),
        css="",
    )
    + DOTS
    + card(1200, 300)
    + f"""
<g class="up" transform="translate(40,52) scale(.72)">{MONOGRAM}</g>
<text x="{HI_X}" y="118" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="{T["text"]}" style="animation-delay:.1s">Hi, I'm</text>
<defs><clipPath id="namePill"><rect x="{name_x}" y="60" width="{name_w}" height="76" rx="12"/></clipPath></defs>
<rect x="{name_x}" y="60" width="{name_w}" height="76" rx="12" fill="{T["accent"]}" class="up" style="animation-delay:.2s"/>
<text x="{name_text_x}" y="118" class="s up" font-size="68" font-weight="800" letter-spacing="-2.4" fill="{T["text"]}" style="animation-delay:.2s">{NAME}</text>
<g clip-path="url(#namePill)" class="up" style="animation-delay:.2s"><text x="{name_text_x}" y="118" class="s" font-size="68" font-weight="800" letter-spacing="-2.4" fill="{T["accent_fg"]}">{NAME}</text></g>
<text x="208" y="176" class="s up" font-size="23" fill="{T["text_muted"]}" style="animation-delay:.3s">Full stack engineer from Pakistan. Web, mobile, and AI-powered products end to end.</text>
{''.join(cs)}
</svg>""",
)

# --- GitHub profile photo (512×512; upload img/profile-avatar.png in Settings → Profile) ---
AV = 512
w(
    "profile-avatar",
    HEAD.format(
        w=AV,
        h=AV,
        a=esc("Muhammad Babar Waseem. MBW monogram on violet profile theme."),
        css="",
    )
    + DOTS
    + f'<rect width="{AV}" height="{AV}" fill="{T["bg"]}"/>'
    + f'<rect width="{AV}" height="{AV}" fill="url(#g)"/>'
    + f'<circle cx="{AV // 2}" cy="{AV // 2 + 8}" r="158" fill="{T["accent_soft"]}" opacity=".45"/>'
    + f'<g transform="translate({AV // 2},{AV // 2 + 10}) scale(2.75) translate(-100,-100)">{MONOGRAM}</g>'
    + f'<rect x="0" y="{AV - 6}" width="{AV}" height="6" fill="{T["accent"]}"/>'
    + "</svg>",
)

# --- Link buttons ---
for name, label, sub, hot in [
    ("btn-site", "mbabarwaseem.vercel.app", "", 1),
    ("btn-linkedin", "LinkedIn", "", 0),
    ("btn-gmail", "Email", "mbabarwaseem@gmail.com", 0),
    ("btn-hackerrank", "HackerRank", "mbabarwaseem", 0),
]:
    bw = int(len(label) * 10.2 + (len(sub) * 8.4 + 14 if sub else 0) + 44)
    if hot:
        fg, bg, bd = T["accent_fg"], T["accent"], T["accent"]
    else:
        fg, bg, bd = T["text"], T["panel"], T["stroke_chip"]
    sub_color = T["accent_sub"] if hot else T["text_dim"]
    sub_tspan = (
        f'<tspan font-weight="400" fill="{sub_color}" font-size="14" dx="14">{esc(sub)}</tspan>'
        if sub
        else ""
    )
    w(
        name,
        HEAD.format(w=bw, h=46, a=esc(label), css="")
        + f'<rect x="1" y="1" width="{bw-2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>'
        f'<text x="22" y="29" class="m" font-size="17" font-weight="700" fill="{fg}">{esc(label)}{sub_tspan}</text>'
        "</svg>",
    )

# --- Terminal ---
lines = [
    ("$", "whoami", "p"),
    ("", "babar  ·  full stack engineer  ·  Pakistan", "b"),
    ("", "I ship React Native apps, Next.js products, and NestJS APIs.", "o"),
    ("$", "cat now.txt", "p"),
    ("→", "building full stack web and mobile products for clients", "n"),
    ("→", "learning LLMs, RAG pipelines, and system architecture", "n"),
    ("→", "stack: React Native · Next.js · NestJS · Node · AWS", "n"),
    ("→", "open to collaborate — let's build something useful", "n"),
]
y, out = 112, []
for i, (prefix, text, kind) in enumerate(lines):
    if kind == "p" and i:
        y += 12
    delay = 0.4 + i * 0.35
    pcolor = T["accent"] if prefix == "$" else T["text_dim"]
    tcolor = {
        "p": T["text"],
        "b": T["text"],
        "o": T["text_muted"],
        "n": T["line"],
    }[kind]
    fw = "700" if kind in "pb" else "400"
    prefix_el = (
        f'<text x="64" y="{y}" class="m" font-size="18" font-weight="700" fill="{pcolor}">{prefix}</text>'
        if prefix
        else ""
    )
    tx = 90 if prefix else 64
    out.append(
        f'<g class="ty" style="animation-delay:{delay:.2f}s">{prefix_el}'
        f'<text x="{tx}" y="{y}" class="m" font-size="18" font-weight="{fw}" fill="{tcolor}">{esc(text)}</text></g>'
    )
    y += 34
H = y + 52
out.append(
    f'<g class="ty" style="animation-delay:{0.4 + len(lines) * 0.35:.2f}s">'
    f'<text x="64" y="{y + 12}" class="m" font-size="18" font-weight="700" fill="{T["accent"]}">$</text>'
    f'<rect x="90" y="{y - 3}" width="11" height="20" fill="{T["accent"]}" class="bl"/></g>'
)
term_alt = (
    "whoami: Babar, full stack engineer from Pakistan. "
    "Now: full stack products, LLMs and RAG, React Native and NestJS."
)
w(
    "terminal",
    HEAD.format(
        w=1200,
        h=H + 20,
        a=esc(term_alt),
        css='.ty{animation:ty .5s steps(18) both}@keyframes ty{from{clip-path:inset(0 100% 0 0)}}.bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}',
    )
    + DOTS
    + card(1200, H + 20)
    + f"""
<rect x="24" y="24" width="1152" height="{H - 28}" rx="14" fill="{T["panel_inner"]}" stroke="{T["stroke"]}"/>
<circle cx="50" cy="52" r="6" fill="{T["traffic"]}"/><circle cx="70" cy="52" r="6" fill="{T["traffic_mid"]}"/><circle cx="90" cy="52" r="6" fill="{T["accent"]}"/>
<text x="600" y="57" class="m" font-size="14" fill="{T["text_dim"]}" text-anchor="middle">babar@muhammadbabarwaseem: ~</text>
<line x1="24" y1="76" x2="1176" y2="76" stroke="{T["stroke"]}"/>
{''.join(out)}
</svg>""",
)

# --- Focus cards (replace social follower widgets) ---
for key, eyebrow, title, body, pct in [
    (
        "stack",
        "MOBILE & WEB",
        "Product engineering",
        "React Native · Next.js · NestJS · Node.js",
        0.78,
    ),
    (
        "ai",
        "AI & PLATFORM",
        "Systems & intelligence",
        "LLMs · RAG · AWS · Docker · PostgreSQL",
        0.62,
    ),
]:
    bw = max(8, 484 * pct)
    w(
        f"focus-{key}",
        HEAD.format(
            w=580,
            h=230,
            a=esc(f"{title}: {body}"),
            css='.bar{transform-box:fill-box;transform-origin:left;animation:gr 1.2s cubic-bezier(.2,.8,.2,1) .4s both}@keyframes gr{from{transform:scaleX(0)}}',
        )
        + DOTS
        + card(580, 230)
        + f"""
<text x="48" y="60" class="m up" font-size="14" font-weight="600" fill="{T["text_dim"]}" letter-spacing=".5">{esc(eyebrow)}</text>
<text x="46" y="118" class="s up" font-size="36" font-weight="800" letter-spacing="-1.2" fill="{T["text"]}" style="animation-delay:.1s">{esc(title)}</text>
<text x="48" y="156" class="m up" font-size="15" fill="{T["text_muted"]}" style="animation-delay:.15s">{esc(body)}</text>
<rect x="48" y="172" width="484" height="10" rx="5" fill="#1A1828"/><rect x="48" y="172" width="{bw:.1f}" height="10" rx="5" fill="{T["accent"]}" class="bar"/>
<text x="48" y="210" class="m" font-size="13" fill="{T["text_dim"]}">current focus area</text>
</svg>""",
    )

# --- What I build (bottom spotlight) ---
steps = [
    ("01", "Discover", "problem & users"),
    ("02", "Design", "API + UI flow"),
    ("03", "Build", "web / mobile / backend"),
    ("04", "Ship", "test, deploy, iterate"),
    ("05", "Scale", "perf & architecture"),
]
step_svgs = []
for i, (num, title, sub) in enumerate(steps):
    sx = 48 + i * 222
    step_svgs.append(
        f'<g class="up" style="animation-delay:{0.55 + i * 0.08:.2f}s">'
        f'<rect x="{sx}" y="292" width="196" height="78" rx="12" fill="{T["panel"]}" stroke="{T["stroke"]}"/>'
        f'<rect x="{sx}" y="292" width="196" height="78" rx="12" fill="none" stroke="{T["accent"]}" stroke-width="2" class="hl" style="animation-delay:{1.2 + i * 1:.1f}s"/>'
        f'<text x="{sx + 16}" y="323" class="m" font-size="12" fill="{T["text_dim"]}">{num}</text>'
        f'<text x="{sx + 44}" y="323" class="m" font-size="16" font-weight="700" fill="{T["text"]}">{esc(title)}</text>'
        f'<text x="{sx + 16}" y="352" class="m" font-size="12" fill="{T["text_muted"]}">{esc(sub)}</text></g>'
    )

w(
    "spotlight",
    HEAD.format(
        w=1200,
        h=400,
        a=esc("How I build: discover, design, build, ship, and scale full stack products."),
        css='.hl{opacity:0;animation:hl 6s linear infinite both}@keyframes hl{0%{opacity:0}3%,15%{opacity:1}19%,100%{opacity:0}}',
    )
    + f'<rect width="1200" height="400" rx="22" fill="{T["bg"]}"/>'
    + f'<rect x=".5" y=".5" width="1199" height="399" rx="21.5" fill="none" stroke="{T["stroke"]}"/>'
    + f"""
<text x="48" y="68" class="m up" font-size="15" font-weight="600" fill="{T["accent"]}" letter-spacing=".5">HOW I BUILD · FULL STACK</text>
<text x="46" y="132" class="s up" font-size="48" font-weight="800" letter-spacing="-1.5" fill="{T["text"]}" style="animation-delay:.1s">Web, mobile, and APIs in one loop</text>
<g class="s up" font-size="19" fill="{T["text_muted"]}" style="animation-delay:.2s">
<text x="48" y="178">From React Native screens to NestJS services — I like owning the full path from idea to production.</text>
<text x="48" y="206">Recently diving deeper into LLMs, retrieval, and architecture for systems that stay fast as they grow.</text>
</g>
{''.join(step_svgs)}
</svg>""",
)


def gh_token():
    token = os.environ.get("GH_TOKEN", "").strip()
    if token:
        return token
    try:
        out = subprocess.run(
            ["gh", "auth", "token"], capture_output=True, text=True, timeout=10
        )
        if out.returncode == 0:
            return out.stdout.strip()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    return ""


def fetch_calendar(login, token):
    q = (
        '{ user(login:"'
        + login
        + '"){ contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } } }'
    )
    headers = {"User-Agent": "profile-readme", "Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"bearer {token}"
    req = urllib.request.Request(
        "https://api.github.com/graphql", json.dumps({"query": q}).encode(), headers
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


try:
    cal = fetch_calendar(LOGIN, gh_token())
except (urllib.error.URLError, RuntimeError, KeyError, TypeError) as e:
    print("GitHub data unavailable, using placeholder calendar:", e)
    cal = {"totalContributions": 0, "weeks": []}

weeks = (
    [
        [(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for d in w["contributionDays"]]
        for w in cal["weeks"]
    ]
    if cal.get("weeks")
    else []
)

if not weeks:
    today = dt.date.today()
    days = [(today - dt.timedelta(days=i), 0) for i in range(364, -1, -1)]
    weeks = [days[i : i + 7] for i in range(0, len(days), 7)]
else:
    days = [d for w in weeks for d in w]

today = days[-1][0]
fmt = lambda n: f"{n:,}"
mon = lambda d: d.strftime("%b")

months = defaultdict(int)
for d, n in days:
    months[(d.year, d.month)] += n
full = {k: v for k, v in months.items() if k != (today.year, today.month)}
bk = max(full, key=full.get) if full else (today.year, today.month)
yr = [(d, n) for d, n in days if d > today - dt.timedelta(days=365)]
bd_day, bd_n = max(yr, key=lambda x: x[1]) if yr else (today, 0)

tiles = [
    (fmt(cal.get("totalContributions", 0)), ["contributions in", "the last year"], 1),
    (
        fmt(full.get(bk, 0)),
        ["my most productive month,", dt.date(bk[0], bk[1], 1).strftime("%B %Y")],
        0,
    ),
    (fmt(bd_n), ["my record for a single day,", f"{bd_day.day} {bd_day.strftime('%b %Y')}"], 0),
]
ts = []
for i, (big, small, hot) in enumerate(tiles):
    x = 48 + i * 376
    if hot:
        fg, sub, bg, stroke = T["accent_fg"], T["accent_sub"], T["accent"], T["accent"]
    else:
        fg, sub, bg, stroke = T["text"], T["text_dim"], T["panel"], T["stroke"]
    ts.append(
        f'<g class="up" style="animation-delay:{.15 + i * .1:.2f}s">'
        f'<rect x="{x}" y="108" width="352" height="168" rx="16" fill="{bg}" stroke="{stroke}"/>'
        f'<text x="{x + 22}" y="182" class="s" font-size="66" font-weight="800" letter-spacing="-2.4" fill="{fg}">{big}</text>'
        f'<text x="{x + 22}" y="220" class="m" font-size="14" fill="{sub}">{esc(small[0])}</text>'
        f'<text x="{x + 22}" y="242" class="m" font-size="14" fill="{sub}">{esc(small[1])}</text></g>'
    )

w(
    "stats",
    HEAD.format(
        w=1200,
        h=316,
        a=esc(f"On GitHub: {tiles[0][0]} contributions in the last year."),
        css="",
    )
    + DOTS
    + card(1200, 316)
    + f"""
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{T["text"]}">On GitHub</text>
{''.join(ts)}
</svg>""",
)

last = weeks[-26:] if len(weeks) >= 26 else weeks
vals = sorted(n for w_ in last for _, n in w_ if n)
cut = [vals[int(len(vals) * f)] for f in (0.25, 0.5, 0.75)] if vals else [1, 2, 3]


def shade(n):
    if not n:
        return "#171525", T["stroke_chip"]
    lv = sum(n > c for c in cut)
    return [
        (T["accent_soft"], T["accent_sub"]),
        ("#4C1D95", T["text"]),
        (T["accent_dim"], T["text"]),
        (T["accent"], T["accent_fg"]),
    ][lv]


cells, labels, seen = [], [], set()
for ci, w_ in enumerate(last):
    x = 48 + ci * 42.4
    for d, n in w_:
        if d.month not in seen and (d.day <= 7 or ci == 0):
            seen.add(d.month)
            labels.append(
                f'<text x="{x:.1f}" y="112" class="m" font-size="14" fill="{T["text_dim"]}">{mon(d)}</text>'
            )
        y = 128 + ((d.weekday() + 1) % 7) * 42.4
        bg, fg = shade(n)
        num = (
            f'<text x="{x + 19:.1f}" y="{y + 24:.1f}" class="m" font-size="{12 if n < 100 else 11}" font-weight="600" fill="{fg}" text-anchor="middle">{n}</text>'
            if n
            else ""
        )
        cells.append(
            f'<g class="pop" style="animation-delay:{ci * 0.025:.3f}s">'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="38" height="38" rx="7" fill="{bg}"/>{num}</g>'
        )

six = sum(n for w_ in last for _, n in w_)
legend_colors = ["#171525", T["accent_soft"], "#4C1D95", T["accent_dim"], T["accent"]]
legend = "".join(
    f'<rect x="{1000 + k * 22}" y="453" width="16" height="16" rx="4" fill="{c}"/>'
    for k, c in enumerate(legend_colors)
)

w(
    "heatmap",
    HEAD.format(
        w=1200,
        h=490,
        a=esc(f"{fmt(six)} contributions in the last 6 months, shown per day."),
        css='.pop{transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.34,1.56,.64,1) both}@keyframes pop{from{opacity:0;transform:scale(.4)}}',
    )
    + DOTS
    + card(1200, 490)
    + f"""
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{T["accent"]}">{fmt(six)}<tspan fill="{T["text"]}" font-size="22" font-weight="600" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>
{''.join(labels)}{''.join(cells)}
<text x="48" y="466" class="m" font-size="14" fill="{T["text_dim"]}">contributions per day</text>
<text x="990" y="466" class="m" font-size="14" fill="{T["text_dim"]}" text-anchor="end">less</text>{legend}<text x="1112" y="466" class="m" font-size="14" fill="{T["text_dim"]}">more</text>
</svg>""",
)

keys = sorted(months)[-12:] or [(today.year, today.month)]
top = max(months[k] for k in keys) or 1
bars = []
for i, k in enumerate(keys):
    n = months[k]
    h = max(3, 190 * n / top)
    x = 48 + i * 92.5
    y = 300 - h
    hot = k == bk
    bar_fill = T["accent"] if hot else "#2A2838"
    label_fill = T["accent"] if hot else T["line"]
    bars.append(
        f'<rect x="{x + 12:.1f}" y="{y:.1f}" width="66" height="{h:.1f}" rx="6" fill="{bar_fill}" class="bar" style="animation-delay:{.1 + i * .06:.2f}s"/>'
        f'<text x="{x + 45:.1f}" y="{y - 10:.1f}" class="m up" font-size="14" font-weight="600" fill="{label_fill}" text-anchor="middle" style="animation-delay:{.5 + i * .06:.2f}s">{fmt(n)}</text>'
        f'<text x="{x + 45:.1f}" y="326" class="m" font-size="14" fill="{T["text_dim"]}" text-anchor="middle">{dt.date(k[0], k[1], 1).strftime("%b")}</text>'
        + (
            f'<text x="{x + 45:.1f}" y="346" class="m" font-size="12" fill="{T["text_dim"]}" text-anchor="middle">so far</text>'
            if k == (today.year, today.month)
            else ""
        )
    )

first = next(months[k] for k in keys if months[k]) if any(months[k] for k in keys) else 0

w(
    "months",
    HEAD.format(
        w=1200,
        h=370,
        a=esc("Contributions per month over the last 12 months."),
        css='.bar{transform-box:fill-box;transform-origin:bottom;animation:gr .9s cubic-bezier(.2,.8,.2,1) both}@keyframes gr{from{transform:scaleY(0)}}',
    )
    + DOTS
    + card(1200, 370)
    + f"""
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="{T["text"]}">From {fmt(first)} to <tspan fill="{T["accent"]}">{fmt(full.get(bk, 0))}</tspan> a month</text>
<line x1="48" y1="300.5" x2="1152" y2="300.5" stroke="{T["stroke"]}"/>
{''.join(bars)}
</svg>""",
)

print(
    "drawn",
    today,
    "| last year:",
    cal.get("totalContributions", 0),
    "| top month:",
    full.get(bk, 0),
)
"""Draws assets/header-{light,dark}.svg from the last year of GitHub contributions."""
import base64
import datetime as dt
import json
import os
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
LOGIN = "kimly888"

THEMES = {
    "light": dict(bg="#f1f1ee", ink="#141414", muted="#55554d", chip="#ffffff", line="#141414", bar="#4338f5"),
    "dark": dict(bg="#17171c", ink="#f3f3ef", muted="#a3a39a", chip="#26262e", line="#f3f3ef", bar="#7d74ff"),
}

# Text widths measured in a browser with the embedded Noto Sans JP subsets.
W_IBUILD, W_KEN, W_TAG, W_HI = 137.2, 77.4, 243.4, 76.1


def fetch_days():
    query = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}' % LOGIN
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    return cal["totalContributions"], days


def monthly(days):
    totals = {}
    for d in days:
        totals[d["date"][:7]] = totals.get(d["date"][:7], 0) + d["contributionCount"]
    return [totals[k] for k in sorted(totals)][-12:]


def b64(name):
    return base64.b64encode((ASSETS / name).read_bytes()).decode()


def svg(theme, total, months):
    t = THEMES[theme]
    fonts = "".join(
        f"@font-face{{font-family:N;font-weight:{w};src:url(data:font/woff2;base64,{b64(f'noto-{w}.woff2')}) format('woff2')}}"
        for w in (600, 800, 900)
    )
    peak = max(months) or 1
    bars = []
    for i, m in enumerate(months):
        h = max(3, round(28 * m / peak))
        colour = "#ff5ca8" if m == peak else t["bar"]
        bars.append(
            f'<rect class="bar" style="animation-delay:{1.0 + i * 0.05:.2f}s" x="{40 + i * 15}" y="{276 - h}" width="10" height="{h}" rx="3" fill="{colour}"/>'
        )
    pill_x = 40 + W_IBUILD + 2
    pill_w = W_KEN + 28
    chips, x = [], 636
    for label, w in (("LLMs", 50), ("RAG", 44), ("AI agents", 82)):
        chips.append(
            f'<g class="rise" style="animation-delay:1.4s"><rect x="{x}" y="252" width="{w}" height="26" rx="13" fill="none" stroke="{t["line"]}" stroke-width="1.5"/>'
            f'<text x="{x + w / 2}" y="270" text-anchor="middle" font-size="12" font-weight="800">{label}</text></g>'
        )
        x += w + 8
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 300" width="880" height="300" role="img" aria-label="Kim Ly. I build Ken, an AI career partner for university students in Japan.">
<style>{fonts}
text{{font-family:N,-apple-system,'Segoe UI',sans-serif;fill:{t["ink"]}}}
.muted{{fill:{t["muted"]}}}
.rise{{opacity:0;animation:rise .7s cubic-bezier(.2,.8,.2,1) forwards}}
.pop{{transform-box:fill-box;transform-origin:center;transform:scale(.4);opacity:0;animation:pop .6s cubic-bezier(.3,1.6,.5,1) .55s forwards}}
.bar{{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .55s cubic-bezier(.2,.8,.2,1) forwards}}
.ken{{animation:bob 3.2s ease-in-out 1.2s infinite}}
.hi{{transform-box:fill-box;transform-origin:100% 100%;opacity:0;animation:hi 6s ease 1.6s infinite}}
@keyframes rise{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
@keyframes pop{{to{{opacity:1;transform:scale(1)}}}}
@keyframes grow{{to{{transform:scaleY(1)}}}}
@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-6px)}}}}
@keyframes hi{{0%{{opacity:0;transform:scale(.5)}}8%,62%{{opacity:1;transform:scale(1)}}70%,100%{{opacity:0;transform:scale(.85)}}}}
@media (prefers-reduced-motion:reduce){{.rise,.pop,.bar,.ken,.hi{{animation:none;opacity:1;transform:none}}}}
</style>
<rect width="880" height="300" rx="24" fill="{t["bg"]}"/>
<g class="rise"><rect x="40" y="34" width="{W_TAG + 44:.0f}" height="30" rx="15" fill="{t["chip"]}"/><circle cx="57" cy="49" r="5" fill="#ff5ca8"/>
<text x="69" y="54" font-size="14" font-weight="800">CPO &amp; founding engineer · BaseMe</text></g>
<g class="rise" style="animation-delay:.15s"><text x="40" y="118" font-size="40" font-weight="900">I build</text>
<text x="{pill_x + pill_w + 3:.1f}" y="118" font-size="40" font-weight="900">,</text></g>
<g class="pop"><rect x="{pill_x:.1f}" y="82" width="{pill_w:.1f}" height="48" rx="24" fill="#4338f5"/>
<text x="{pill_x + 14:.1f}" y="118" font-size="40" font-weight="900" style="fill:#fff">Ken</text></g>
<g class="rise" style="animation-delay:.3s"><text x="40" y="168" font-size="40" font-weight="900">an AI career partner</text></g>
<g class="rise" style="animation-delay:.5s"><text class="muted" x="40" y="204" font-size="16" font-weight="600">for university students in Japan.</text>
<text class="muted" x="40" y="227" font-size="16" font-weight="600">I lead product and still ship the code.</text></g>
{"".join(bars)}
<g class="rise" style="animation-delay:1.3s"><text x="232" y="268" font-size="13" font-weight="800">{total:,} contributions in the last year</text>
<text class="muted" x="232" y="286" font-size="11" font-weight="600">monthly, redrawn daily</text></g>
<g class="rise" style="animation-delay:.7s"><g class="ken"><clipPath id="c"><rect x="636" y="40" width="210" height="188" rx="22"/></clipPath>
<image href="data:image/webp;base64,{b64("ken.webp")}" x="636" y="40" width="210" height="188" clip-path="url(#c)"/></g></g>
<g class="hi"><rect x="{622 - W_HI - 24:.1f}" y="52" width="{W_HI + 24:.1f}" height="30" rx="15" fill="{t["chip"]}"/>
<path d="M614 72 l12 8 -2 -12z" fill="{t["chip"]}"/>
<text x="{622 - W_HI - 12:.1f}" y="72" font-size="14" font-weight="800">Hi, I'm Ken</text></g>
{"".join(chips)}
</svg>
"""


def main():
    total, days = fetch_days()
    months = monthly(days)
    for theme in THEMES:
        (ASSETS / f"header-{theme}.svg").write_text(svg(theme, total, months))
    print(f"total={total} months={months}")


if __name__ == "__main__":
    main()

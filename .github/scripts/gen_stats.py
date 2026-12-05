"""Generate assets/stats.svg from the GitHub API (runs inside GitHub Actions)."""
import collections
import datetime
import json
import os
import urllib.request

USER = "radoon05"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "stats.svg")

LANG_COLORS = {
    "Go": "#00ADD8", "JavaScript": "#F7DF1E", "TypeScript": "#3178C6", "Lua": "#818cf8",
    "HTML": "#E34F26", "CSS": "#1572B6", "PHP": "#777BB4", "Python": "#3776AB",
    "Java": "#b07219", "Kotlin": "#A97BFF", "Shell": "#89e051",
}


def get(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {TOKEN}",
        "User-Agent": "profile-stats",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch_repos():
    repos, page = [], 1
    while True:
        batch = get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&page={page}")
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    return [r for r in repos if not r["fork"]]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main():
    user = get(f"https://api.github.com/users/{USER}")
    repos = fetch_repos()
    stars = sum(r["stargazers_count"] for r in repos)
    langs = collections.Counter(r["language"] for r in repos if r["language"])
    top = langs.most_common(5)
    peak = max([c for _, c in top] or [1])
    today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

    bars = []
    for i, (name, count) in enumerate(top):
        y = 92 + i * 30
        width = int(360 * count / peak)
        color = LANG_COLORS.get(name, "#94a3b8")
        bars.append(
            f'<text x="572" y="{y+12}" font-size="15" fill="#e2e8f0" style="{FONT}">{esc(name)}</text>'
            f'<rect x="690" y="{y}" width="360" height="14" rx="7" fill="#1e293b"/>'
            f'<rect x="690" y="{y}" width="{width}" height="14" rx="7" fill="{color}"/>'
            f'<text x="1062" y="{y+12}" text-anchor="end" font-size="14" fill="#94a3b8" style="{FONT}">{count}</text>')

    def stat(x, value, label):
        return (f'<text x="{x}" y="128" font-size="44" font-weight="700" fill="#00ADD8" style="{FONT}">{value}</text>'
                f'<text x="{x}" y="156" font-size="14" fill="#94a3b8" style="{FONT}">{label}</text>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="220" viewBox="0 0 1180 220" role="img" aria-label="GitHub stats">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#00ADD8"/><stop offset="1" stop-color="#7dd3fc"/></linearGradient></defs>
<rect x="0" y="0" width="1180" height="220" rx="18" fill="#0f172a" stroke="#1e293b" stroke-width="1.5"/>
<rect x="0" y="0" width="520" height="220" rx="18" fill="#0b1426"/>
<line x1="520" y1="24" x2="520" y2="196" stroke="#1e293b" stroke-width="1.5"/>
<text x="28" y="50" font-size="20" font-weight="700" fill="url(#g)" style="{FONT}">GitHub profile</text>
{stat(28, user["followers"], "Followers")}
{stat(200, user["public_repos"], "Public repos")}
{stat(372, stars, "Total stars")}
<text x="572" y="50" font-size="20" font-weight="700" fill="url(#g)" style="{FONT}">Top languages</text>
<text x="572" y="72" font-size="13" fill="#64748b" style="{FONT}">by number of repositories</text>
{"".join(bars)}
<text x="28" y="196" font-size="12" fill="#64748b" style="{FONT}">Updated {today} (UTC)</text>
</svg>
'''
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", os.path.normpath(OUT))


FONT = "font-family:'Segoe UI',Inter,Arial,sans-serif"

if __name__ == "__main__":
    main()

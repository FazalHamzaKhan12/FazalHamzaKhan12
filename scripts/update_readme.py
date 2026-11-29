"""Refreshes the auto-generated blocks in README.md (stdlib only).
Blocks: <!--START_SECTION:name--> ... <!--END_SECTION:name-->
  projects : live stars/forks for flagship repos (GitHub API)
  videos   : latest 3 from @FazalHamzaKhan + 3 famous from @FazalTechWorld
  numbers  : live GitHub totals (followers, public repos, stars)
"""
import json, os, re, urllib.request, xml.etree.ElementTree as ET, pathlib

USER = "FazalHamzaKhan12"
CHANNEL_FAZAL_ID = "UCpaFyS07Slhq_pP4vT98Hcw"  # Fazal Hamza Khan (Personal / Cloud & DevOps)
CHANNEL_TECH_ID = "UC2dVZU2FEe-JEXr7L8grk6Q"   # Fazal TechWorld (24K+ Channel)

# 3 Most Famous / Top Viewed Videos from Fazal TechWorld
FAMOUS_TECH_VIDEOS = [
    {
        "id": "AR0rTjRFnDk",
        "title": "Best Free Live Wallpapers for Windows 10 & 11 | PC Ko Premium Look Do",
        "badge": "228K+ views"
    },
    {
        "id": "qtA7kg0Z1KY",
        "title": "Top 8 Best IDEs for C/C++ Programming | IDE & Text Editors Compared",
        "badge": "112K+ views"
    },
    {
        "id": "1DffTvxBpPg",
        "title": "How to Install Eclipse IDE for C/C++ on Windows 10 & 11 | Complete Guide",
        "badge": "110K+ views"
    }
]

FLAGSHIP = [
    ("FazalHamzaKhan12/Devops-Lifetime", "Structured DevOps learning challenge: daily hands-on practice, scripts, and production notes"),
    ("FazalHamzaKhan12/dockerfile_flaskapp", "Multi-stage Dockerized Flask application with container best practices"),
    ("FazalHamzaKhan12/flixaura_movie_app", "Mobile streaming catalog app in Flutter with REST API integration"),
    ("FazalHamzaKhan12/Personal-Portfolio-Page", "Personal portfolio website showcasing interactive web projects"),
    ("FazalHamzaKhan12/Desktop-UI", "Desktop application user interface design experiments"),
    ("FazalHamzaKhan12/Tasbeeh_CounterApp", "Object-oriented utility counter application"),
]

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATS = ROOT / "stats.json"
README = ROOT / "README.md"

def get(url, json_=False):
    h = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) profile-updater"}
    if os.environ.get("GITHUB_TOKEN") and "api.github.com" in url:
        h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        data = r.read()
    return json.loads(data) if json_ else data

def fmt(n):
    return f"{n/1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)

def projects():
    rows = ["| Project | What it is | ⭐ Stars | 🍴 Forks |", "| --- | --- | ---: | ---: |"]
    for full, pitch in FLAGSHIP:
        try:
            d = get(f"https://api.github.com/repos/{full}", True)
            rows.append(f"| [**{d['name']}**]({d['html_url']}) | {pitch} | {fmt(d['stargazers_count'])} | {fmt(d['forks_count'])} |")
        except Exception as e:
            print("skip repo", full, e)
    if len(rows) == 2:
        raise RuntimeError("no repos fetched")
    return "\n".join(rows)

def videos():
    # 1. Fetch Latest 3 Videos from Fazal Hamza Khan (Personal / Cloud & DevOps)
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
    root = ET.fromstring(get(f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_FAZAL_ID}"))
    fazal_cells = []
    for e in root.findall("a:entry", ns)[:3]:
        vid = e.find("yt:videoId", ns).text
        title = e.find("a:title", ns).text.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
        short = title if len(title) <= 65 else title[:62] + "..."
        url = f"https://www.youtube.com/watch?v={vid}"
        fazal_cells.append(
            f'<td align="center" valign="top" width="33%">'
            f'<a href="{url}"><img src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" width="250" alt="{title}"></a><br>'
            f'<a href="{url}"><sub><b>{short}</b></sub></a><br>'
            f'<sub>🆕 Latest Upload</sub></td>'
        )

    # 2. Render 3 Famous Videos from Fazal TechWorld
    tech_cells = []
    for item in FAMOUS_TECH_VIDEOS:
        vid = item["id"]
        title = item["title"].replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
        short = title if len(title) <= 65 else title[:62] + "..."
        badge = item["badge"]
        url = f"https://www.youtube.com/watch?v={vid}"
        tech_cells.append(
            f'<td align="center" valign="top" width="33%">'
            f'<a href="{url}"><img src="https://i.ytimg.com/vi/{vid}/mqdefault.jpg" width="250" alt="{title}"></a><br>'
            f'<a href="{url}"><sub><b>{short}</b></sub></a><br>'
            f'<sub>🔥 {badge}</sub></td>'
        )

    table_html = (
        "<h4>☁️ Latest on @FazalHamzaKhan (Cloud & DevOps)</h4>\n"
        "<table>\n<tr>" + "".join(fazal_cells) + "</tr>\n</table>\n\n"
        "<h4>🔥 Most Popular on @FazalTechWorld (24K+ Tech Channel)</h4>\n"
        "<table>\n<tr>" + "".join(tech_cells) + "</tr>\n</table>"
    )
    return table_html

def numbers():
    u = get(f"https://api.github.com/users/{USER}", True)
    repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100", True)
    stars = sum(r.get("stargazers_count", 0) for r in repos)
    forks = sum(r.get("forks_count", 0) for r in repos)
    return (f"**{fmt(u.get('followers', 0))}** GitHub followers · **{u.get('public_repos', len(repos))}** public repos · "
            f"**{fmt(stars)}** stars · **{fmt(forks)}** forks")

def yt_subs():
    """Scrape the channel's subscriber count from its public page or fallback gracefully."""
    try:
        html = get("https://www.youtube.com/@FazalTechWorld").decode("utf8", "ignore")
        m = re.search(r"@FazalTechWorld\u2069 \u2022 \u2068([\d.,]+)([KMkm]?) subscribers", html) \
            or re.search(r'"label":"Fazal TechWorld[^"]*?([\d.,]+) (thousand|million) subscribers', html)
        if m:
            num, unit = m.group(1), m.group(2).lower()
            unit = {"thousand": "k", "million": "m"}.get(unit, unit)
            return f"{num}{unit.upper()}"
    except Exception as e:
        print("Scrape failed:", e)
    return "24K"

def apply_subs(text, subs):
    label = subs + "+"
    text = re.sub(r"(YouTube-Fazal_TechWorld_\()[\d.,]+[KM]?(?:\+|%2B)?(\)\-FF0000)", rf"\g<1>{subs}%2B\2", text)
    text = re.sub(r"(<h2>)[\d.,]+[KM]?\+?(</h2>YouTube<br>Subscribers)", rf"\g<1>{label}\2", text)
    return text

def replace(text, name, body):
    pat = re.compile(rf"(<!--START_SECTION:{name}-->)(.*?)(<!--END_SECTION:{name}-->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"marker {name} missing")
    return pat.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(3)}", text)

if __name__ == "__main__":
    t = README.read_text(encoding="utf-8")
    try:
        subs = yt_subs()
        STATS.write_text(json.dumps({"youtube": subs + "+"}) + "\n", encoding="utf-8")
        t = apply_subs(t, subs)
        print("YouTube subscribers:", subs)
    except Exception as e:
        print(f"YouTube subs check: keeping current value ({e})")
    for name, fn in [("projects", projects), ("videos", videos), ("numbers", numbers)]:
        try:
            t = replace(t, name, fn())
            print(f"Section {name} refreshed.")
        except SystemExit:
            raise
        except Exception as e:
            print(f"{name} failed, keeping old block: {e}")
    README.write_text(t, encoding="utf-8")
    print("README updated successfully.")

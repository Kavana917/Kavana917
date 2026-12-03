import html
import json
import os
import urllib.request

USERNAME = os.environ.get("GH_USERNAME") or os.environ.get("GITHUB_REPOSITORY_OWNER")
TOKEN = os.environ.get("GITHUB_TOKEN")

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    login
    bio
    location
    company
    followers { totalCount }
    repositories(first: 20, ownerAffiliations: OWNER, isFork: false, orderBy: {field: STARGAZERS, direction: DESC}) {
      nodes {
        name
        description
        stargazerCount
        primaryLanguage { name }
        languages(first: 5, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""


def fetch_github_data():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "Retro-TV-README-Generator",
        },
    )
    with urllib.request.urlopen(req) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if "errors" in payload:
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]


def esc(text, max_len=None):
    text = str(text or "").strip()
    if max_len and len(text) > max_len:
        text = text[: max_len - 1].rstrip() + "…"
    return html.escape(text)


def tv_shell(channel_num, title, username, inner_svg, ch_angle=-90, vol_angle=0):
    return f'''<svg width="800" height="430" viewBox="0 0 800 430" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#000000" fill-opacity="0.28"/>
    </pattern>
    <radialGradient id="crtGlow" cx="50%" cy="50%" r="65%">
      <stop offset="0%" stop-color="#193322"/>
      <stop offset="75%" stop-color="#0d1a12"/>
      <stop offset="100%" stop-color="#060c08"/>
    </radialGradient>
    <filter id="phosphor" x="-10%" y="-10%" width="120%" height="120%">
      <feGaussianBlur stdDeviation="1.4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="screenClip">
      <rect x="44" y="42" width="564" height="346" rx="28"/>
    </clipPath>
  </defs>

  <!-- Outer Wooden TV Cabinet -->
  <rect x="8" y="8" width="784" height="414" rx="34" fill="#6b442a" stroke="#3d2414" stroke-width="5"/>
  <rect x="18" y="18" width="764" height="394" rx="26" fill="#593720" stroke="#7d5235" stroke-width="2"/>

  <!-- Screen Bezel -->
  <rect x="34" y="32" width="584" height="366" rx="34" fill="#1c1917" stroke="#2e2925" stroke-width="3"/>

  <!-- CRT Screen -->
  <g clip-path="url(#screenClip)">
    <rect x="44" y="42" width="564" height="346" fill="url(#crtGlow)"/>

    <!-- Header Bar -->
    <text x="74" y="82" fill="#4ade80" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="20" font-weight="700" letter-spacing="3" filter="url(#phosphor)">{esc(title)}</text>
    <text x="576" y="82" text-anchor="end" fill="#4ade80" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="16" font-weight="700" letter-spacing="2" opacity="0.85">CH {channel_num}</text>
    <line x1="74" y1="96" x2="576" y2="96" stroke="#22c55e" stroke-opacity="0.25" stroke-width="1"/>

    <!-- Channel Content -->
    {inner_svg}

    <!-- LIVE Indicator -->
    <circle cx="534" cy="364" r="4" fill="#ef4444" opacity="0.85"/>
    <text x="544" y="368" fill="#4ade80" font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="11" letter-spacing="1.5" opacity="0.55">LIVE</text>

    <!-- CRT Scanlines & Glass Reflection -->
    <rect x="44" y="42" width="564" height="346" fill="url(#scanlines)"/>
    <path d="M54 52 Q326 68 598 52 L598 92 Q326 78 54 92 Z" fill="#ffffff" fill-opacity="0.03"/>
  </g>

  <!-- Right Control Panel -->
  <!-- CH Dial -->
  <g transform="translate(694, 108)">
    <circle r="32" fill="#262322" stroke="#141211" stroke-width="4"/>
    <circle r="24" fill="#332f2d"/>
    <g transform="rotate({ch_angle})">
      <rect x="-3" y="-21" width="6" height="14" rx="2" fill="#e7e5e4"/>
    </g>
    <text y="50" text-anchor="middle" fill="#d6c7b2" font-family="ui-monospace, monospace" font-size="11" font-weight="700" letter-spacing="1.5">CH</text>
  </g>

  <!-- VOL Dial -->
  <g transform="translate(694, 212)">
    <circle r="32" fill="#262322" stroke="#141211" stroke-width="4"/>
    <circle r="24" fill="#332f2d"/>
    <g transform="rotate({vol_angle})">
      <rect x="-3" y="-21" width="6" height="14" rx="2" fill="#e7e5e4"/>
    </g>
    <text y="50" text-anchor="middle" fill="#d6c7b2" font-family="ui-monospace, monospace" font-size="11" font-weight="700" letter-spacing="1.5">VOL</text>
  </g>

  <!-- Speaker Grille -->
  <g fill="#2b190e">
    <rect x="656" y="282" width="76" height="5" rx="2.5"/>
    <rect x="656" y="294" width="76" height="5" rx="2.5"/>
    <rect x="656" y="306" width="76" height="5" rx="2.5"/>
    <rect x="656" y="318" width="76" height="5" rx="2.5"/>
    <rect x="656" y="330" width="76" height="5" rx="2.5"/>
    <rect x="656" y="342" width="76" height="5" rx="2.5"/>
  </g>

  <!-- Handle Stamp -->
  <text x="694" y="378" text-anchor="middle" fill="#d6c7b2" font-family="ui-monospace, monospace" font-size="11" font-weight="700" letter-spacing="1.5">@{esc(username.upper(), 14)}</text>
</svg>'''


def build_ch01_intro(user):
    name = esc(user.get("name") or user["login"], 24)
    bio = user.get("bio") or "Building software, shipping experiments, and exploring new tech."
    words = bio.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= 44:
            cur = f"{cur} {w}".strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    bio_lines = lines[:3]

    location = esc(user.get("location") or "Earth", 26)
    company = esc(user.get("company") or f"@{user['login']}", 26)
    followers = user["followers"]["totalCount"]

    bio_svg = ""
    for i, line in enumerate(bio_lines):
        bio_svg += f'<text x="74" y="{198 + i * 24}" fill="#86efac" font-family="ui-monospace, monospace" font-size="15">{esc(line)}</text>\n'

    inner = f'''
    <text x="74" y="152" fill="#4ade80" font-family="ui-monospace, monospace" font-size="30" font-weight="700" filter="url(#phosphor)">{name}</text>
    {bio_svg}

    <!-- Retro Avatar Monitor Box -->
    <rect x="444" y="118" width="132" height="132" rx="10" fill="#091f12" stroke="#4ade80" stroke-width="3"/>
    <rect x="454" y="128" width="112" height="112" rx="6" fill="#14532d" opacity="0.45"/>
    <text x="510" y="182" text-anchor="middle" fill="#4ade80" font-family="ui-monospace, monospace" font-size="34" font-weight="700">&gt;_&lt;</text>
    <text x="510" y="212" text-anchor="middle" fill="#86efac" font-family="ui-monospace, monospace" font-size="11" letter-spacing="1">SIGNAL LOCKED</text>

    <!-- Status Footer -->
    <line x1="74" y1="296" x2="576" y2="296" stroke="#22c55e" stroke-opacity="0.2" stroke-width="1"/>
    <text x="74" y="324" fill="#4ade80" font-family="ui-monospace, monospace" font-size="13">LOC: {location}</text>
    <text x="74" y="346" fill="#4ade80" font-family="ui-monospace, monospace" font-size="13">ORG: {company}</text>
    <text x="74" y="368" fill="#86efac" font-family="ui-monospace, monospace" font-size="13" opacity="0.8">FOLLOWERS: {followers:,} · STATUS: ONLINE</text>
    '''
    return tv_shell("01", "NOW SHOWING", user["login"], inner, ch_angle=-60, vol_angle=-30)


def build_ch02_projects(user):
    repos = user["repositories"]["nodes"][:4]
    rows = ""
    for idx, repo in enumerate(repos):
        y = 132 + idx * 58
        r_name = esc(repo["name"], 24)
        desc = esc(repo.get("description") or "No description provided.", 46)
        lang = esc((repo.get("primaryLanguage") or {}).get("name") or "Code", 14)
        stars = repo["stargazerCount"]

        rows += f'''
        <g transform="translate(74, {y})">
          <text x="0" y="0" fill="#4ade80" font-family="ui-monospace, monospace" font-size="16" font-weight="700">0{idx+1}. {r_name}</text>
          <text x="502" y="0" text-anchor="end" fill="#86efac" font-family="ui-monospace, monospace" font-size="14">[{lang}] ★ {stars}</text>
          <text x="0" y="21" fill="#86efac" font-family="ui-monospace, monospace" font-size="13" opacity="0.8">{desc}</text>
        </g>
        '''

    inner = f'''
    {rows}
    <text x="74" y="368" fill="#86efac" font-family="ui-monospace, monospace" font-size="13" opacity="0.8">top repositories · sorted by stars</text>
    '''
    return tv_shell("02", "PROJECTS", user["login"], inner, ch_angle=-20, vol_angle=15)


def build_ch03_skills(user):
    lang_sizes = {}
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_sizes[name] = lang_sizes.get(name, 0) + edge["size"]

    sorted_langs = sorted(lang_sizes.items(), key=lambda x: x[1], reverse=True)[:5]
    total = sum(s for _, s in sorted_langs) or 1

    bars = ""
    for idx, (lang, size) in enumerate(sorted_langs):
        y = 138 + idx * 42
        pct = round((size / total) * 100, 1)
        filled_blocks = max(1, round((pct / 100) * 20))
        bar_str = "█" * filled_blocks + "░" * (20 - filled_blocks)

        bars += f'''
        <text x="74" y="{y}" fill="#4ade80" font-family="ui-monospace, monospace" font-size="15" font-weight="700">{esc(lang, 14):<14}</text>
        <text x="225" y="{y}" fill="#4ade80" font-family="ui-monospace, monospace" font-size="15" letter-spacing="1">{bar_str}</text>
        <text x="576" y="{y}" text-anchor="end" fill="#86efac" font-family="ui-monospace, monospace" font-size="14">{pct:>5.1f}%</text>
        '''

    inner = f'''
    {bars}
    <text x="74" y="368" fill="#86efac" font-family="ui-monospace, monospace" font-size="13" opacity="0.8">language telemetry · top {len(sorted_langs)} detected</text>
    '''
    return tv_shell("03", "SKILLS", user["login"], inner, ch_angle=25, vol_angle=45)


def build_ch04_activity(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-26:]  # Last 26 weeks
    total_year = cal["totalContributions"]

    level_colors = {
        "NONE": ("#1b3324", 0.45),
        "FIRST_QUARTILE": ("#226b3d", 0.85),
        "SECOND_QUARTILE": ("#2ea057", 0.95),
        "THIRD_QUARTILE": ("#4ade80", 1.0),
        "FOURTH_QUARTILE": ("#86efac", 1.0),
    }

    grid = ""
    recent_26_total = 0
    cell_w, cell_h, gap = 15, 22, 4
    start_x, start_y = 74, 126

    for w_idx, week in enumerate(weeks):
        for d_idx, day in enumerate(week["contributionDays"]):
            recent_26_total += day["contributionCount"]
            color, opacity = level_colors.get(day["contributionLevel"], ("#1b3324", 0.45))
            x = start_x + w_idx * (cell_w + gap)
            y = start_y + d_idx * (cell_h + gap)
            grid += f'<rect x="{x}" y="{y}" width="{cell_w}" height="{cell_h}" rx="2" fill="{color}" fill-opacity="{opacity}"/>\n'

    inner = f'''
    {grid}
    <text x="74" y="368" fill="#86efac" font-family="ui-monospace, monospace" font-size="13" opacity="0.9">last 26 weeks · {recent_26_total:,} contributions ({total_year:,} this year)</text>
    '''
    return tv_shell("04", "ACTIVITY", user["login"], inner, ch_angle=-90, vol_angle=0)


def main():
    os.makedirs("assets", exist_ok=True)
    user = fetch_github_data()

    outputs = {
        "assets/ch01-intro.svg": build_ch01_intro(user),
        "assets/ch02-projects.svg": build_ch02_projects(user),
        "assets/ch03-skills.svg": build_ch03_skills(user),
        "assets/ch04-activity.svg": build_ch04_activity(user),
    }
    for path, content in outputs.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()

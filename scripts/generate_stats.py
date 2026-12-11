
import os
import json
from pathlib import Path
from collections import Counter
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

# ==========================================
# GITHUB CONFIGURATION
# ==========================================

USERNAME = os.environ.get(
    "GITHUB_USERNAME", "deepikachintala1994"
)

TOKEN = os.environ.get("GITHUB_TOKEN", "")

API = "https://api.github.com"

OUTPUT = Path("assets/github-stats.svg")

# ==========================================
# RETRIEVE GITHUB DATA
# ==========================================

def github_api(endpoint):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "GitHub-Profile-Dashboard",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    request = Request(
        f"{API}{endpoint}",
        headers=headers
    )

    with urlopen(request, timeout=30) as response:
        return json.load(response)


user = github_api(f"/users/{USERNAME}")

repositories = []
page = 1

while True:
    batch = github_api(
        f"/users/{USERNAME}/repos"
        f"?per_page=100&page={page}&type=owner"
    )

    repositories.extend(batch)

    if len(batch) < 100:
        break

    page += 1

# Include public repositories only

repositories = [
    repo for repo in repositories
    if not repo["private"]
]

total_repos = user["public_repos"]

total_stars = sum(
    repo["stargazers_count"]
    for repo in repositories
)

total_forks = sum(
    repo["forks_count"]
    for repo in repositories
)

followers = user["followers"]

# ==========================================
# PROGRAMMING LANGUAGE STATISTICS
# ==========================================

languages = Counter()

for repo in repositories:

    if repo["fork"]:
        continue

    language_data = github_api(
        f"/repos/{USERNAME}/{repo['name']}/languages"
    )

    languages.update(language_data)

total_bytes = sum(languages.values())

top_languages = languages.most_common(5)

# ==========================================
# EDITABLE DESIGN COLORS
# ==========================================

BACKGROUND = "#030207"
CARD = "#10091C"
BORDER = "#7C3AED"
TITLE = "#D8B4FE"
TEXT = "#F3E8FF"
MUTED = "#A78BFA"

LANGUAGE_COLORS = {
    "Python": "#3776AB",
    "SQL": "#38BDF8",
    "Jupyter Notebook": "#F37626",
    "JavaScript": "#F7DF1E",
    "HTML": "#E34F26",
    "CSS": "#A855F7",
    "Java": "#F89820",
    "PHP": "#777BB4",
    "Shell": "#89E051"
}

# ==========================================
# STATISTICS CARDS
# ==========================================

def stat_card(x, y, label, value, symbol):

    return f"""
    <g transform="translate({x},{y})">

      <rect width="448" height="110"
            rx="15"
            fill="{CARD}"
            stroke="{BORDER}"
            stroke-width="1.4"/>

      <rect x="18" y="20"
            width="65" height="65"
            rx="12"
            fill="#210A38"
            stroke="#6D28D9"/>

      <text x="50" y="62"
            text-anchor="middle"
            font-size="29"
            fill="{TITLE}">{symbol}</text>

      <text x="105" y="43"
            font-size="19"
            fill="{MUTED}">{label}</text>

      <text x="105" y="82"
            font-size="34"
            font-weight="bold"
            fill="{TEXT}">{value:,}</text>

    </g>
    """


cards = ""

cards += stat_card(
    38, 105,
    "Public Repositories",
    total_repos,
    "&#9638;"
)

cards += stat_card(
    514, 105,
    "Total Stars",
    total_stars,
    "&#9733;"
)

cards += stat_card(
    38, 235,
    "Total Forks",
    total_forks,
    "&#8644;"
)

cards += stat_card(
    514, 235,
    "Followers",
    followers,
    "&#9673;"
)

# ==========================================
# LANGUAGE PROGRESS BARS
# ==========================================

language_bars = ""

for index, (language, count) in enumerate(top_languages):

    percentage = (
        count / total_bytes * 100
        if total_bytes else 0
    )

    y = 430 + index * 49

    color = LANGUAGE_COLORS.get(
        language, "#A855F7"
    )

    bar_width = 900 * percentage / 100

    language_bars += f"""

    <text x="48" y="{y}"
          font-size="18"
          fill="{TEXT}">
          {escape(language)}
    </text>

    <text x="948" y="{y}"
          text-anchor="end"
          font-size="17"
          fill="{MUTED}">
          {percentage:.1f}%
    </text>

    <rect x="48" y="{y + 10}"
          width="900" height="9"
          rx="4.5"
          fill="#211432"/>

    <rect x="48" y="{y + 10}"
          width="{bar_width:.2f}"
          height="9"
          rx="4.5"
          fill="{color}"/>

    """

if not top_languages:
    language_bars = f"""
    <text x="48" y="440"
          font-size="19"
          fill="{MUTED}">
          No language data available yet.
    </text>
    """

# ==========================================
# GENERATE PREMIUM SVG DASHBOARD
# ==========================================

svg = f"""<svg
xmlns="http://www.w3.org/2000/svg"
width="1000"
height="790"
viewBox="0 0 1000 790">

<title>Deepika Chintala - GitHub Statistics</title>

<defs>

  <linearGradient id="background"
                  x2="100%" y2="100%">
    <stop stop-color="#030207"/>
    <stop offset="1" stop-color="#10051F"/>
  </linearGradient>

  <linearGradient id="neon">
    <stop stop-color="#E879F9"/>
    <stop offset=".5" stop-color="#7C3AED"/>
    <stop offset="1" stop-color="#A855F7"/>
  </linearGradient>

</defs>

<rect width="1000" height="790"
      rx="24" fill="{BACKGROUND}"/>

<rect x="9" y="9"
      width="982" height="772"
      rx="22"
      fill="url(#background)"
      stroke="url(#neon)"
      stroke-width="2"/>

<g font-family="Arial, sans-serif">

  <!-- DASHBOARD TITLE -->

  <rect x="38" y="34"
        width="52" height="52"
        rx="13"
        fill="#210A38"
        stroke="#C084FC"/>

  <g fill="#C084FC">
    <rect x="49" y="62"
          width="7" height="13" rx="2"/>
    <rect x="60" y="53"
          width="7" height="22" rx="2"/>
    <rect x="71" y="44"
          width="7" height="31" rx="2"/>
  </g>

  <text x="110" y="72"
        font-size="34"
        font-weight="bold"
        fill="{TITLE}">
        GitHub Statistics
  </text>

  <path d="M460 61 H950"
        stroke="url(#neon)"
        stroke-width="2"/>

  <!-- STATISTICS CARDS -->

  {cards}

  <!-- LANGUAGE SECTION -->

  <text x="40" y="393"
        font-size="27"
        font-weight="bold"
        fill="{TITLE}">
        Most Used Languages
  </text>

  <path d="M370 384 H950"
        stroke="#7C3AED"
        stroke-width="2"/>

  {language_bars}

  <!-- DASHBOARD FOOTER -->

  <path d="M38 680 H962"
        stroke="#4C1D95"
        stroke-width="1"/>

  <circle cx="288" cy="710"
          r="5" fill="#22C55E"/>

  <text x="510" y="716"
        text-anchor="middle"
        font-size="17"
        fill="{MUTED}">
        Automatically updated via GitHub Actions
  </text>

  <text x="500" y="742"
        text-anchor="middle"
        font-size="13"
        fill="#8B7BA8">
        Public repository statistics
  </text>

</g>

<!-- DECORATIVE PURPLE WAVES -->

<path d="M25 760 Q150 730 280 760
         T550 760 T800 760 T975 760"
      fill="none"
      stroke="#7C3AED"
      stroke-width="1.4"
      opacity=".6"/>

<path d="M25 768 Q150 738 280 768
         T550 768 T800 768 T975 768"
      fill="none"
      stroke="#C084FC"
      stroke-width="1"
      opacity=".4"/>

</svg>
"""

# ==========================================
# SAVE DASHBOARD
# ==========================================

OUTPUT.parent.mkdir(
    parents=True,
    exist_ok=True
)

OUTPUT.write_text(
    svg,
    encoding="utf-8"
)

print("GitHub statistics generated successfully.")
print(f"Output: {OUTPUT}")
print(f"Public repositories: {total_repos}")
print(f"Total stars: {total_stars}")
print(f"Total forks: {total_forks}")
print(f"Followers: {followers}")

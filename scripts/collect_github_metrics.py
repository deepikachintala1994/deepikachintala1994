
import os
import json
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict
from urllib.request import Request, urlopen
from urllib.parse import quote

# Repository configuration
ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"
OUTPUT = CONFIG / "metrics.json"

USERNAME = os.getenv(
    "GITHUB_USERNAME",
    "deepikachintala1994"
)

TOKEN = os.getenv("GITHUB_TOKEN")

REST_API = "https://api.github.com"
GRAPHQL_API = "https://api.github.com/graphql"


# GitHub API request handler
def github_request(url, payload=None):

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "GitHub-Profile-Dashboard",
        "X-GitHub-Api-Version": "2022-11-28"
    }

    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    data = None

    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = Request(
        url,
        data=data,
        headers=headers
    )

    with urlopen(request, timeout=60) as response:
        return json.loads(
            response.read().decode("utf-8")
        )


# Retrieve public profile information
def get_profile():

    return github_request(
        f"{REST_API}/users/{USERNAME}"
    )


# Retrieve all public repositories
def get_repositories():

    repositories = []
    page = 1

    while True:

        batch = github_request(
            f"{REST_API}/users/{USERNAME}/repos"
            f"?per_page=100&page={page}&type=owner"
        )

        if not batch:
            break

        repositories.extend(batch)

        if len(batch) < 100:
            break

        page += 1

    return repositories


# Calculate programming language percentages
def get_languages(repositories):

    language_bytes = defaultdict(int)

    for repo in repositories:

        # Exclude forked repositories
        if repo.get("fork", False):
            continue

        name = quote(repo["name"], safe="")

        languages = github_request(
            f"{REST_API}/repos/"
            f"{USERNAME}/{name}/languages"
        )

        for language, count in languages.items():
            language_bytes[language] += count

    total = sum(language_bytes.values())

    if total == 0:
        return []

    colors = {
        "Python": "#3572A5",
        "Jupyter Notebook": "#DA5B0B",
        "SQL": "#00BFFF",
        "JavaScript": "#F1E05A",
        "HTML": "#E34C26",
        "CSS": "#563D7C",
        "Shell": "#89E051",
        "Java": "#B07219",
        "Hack": "#878787",
        "PHP": "#4F5D95"
    }

    result = []

    for language, count in sorted(
        language_bytes.items(),
        key=lambda item: item[1],
        reverse=True
    ):

        result.append({
            "name": language,
            "percentage": round(
                count / total * 100, 2
            ),
            "color": colors.get(
                language, "#A855F7"
            )
        })

    return result


# Retrieve contribution activity
def get_contributions():

    if not TOKEN:
        raise RuntimeError(
            "GITHUB_TOKEN is required for GraphQL."
        )

    query = """
    query($username: String!) {
      user(login: $username) {
        contributionsCollection {
          totalCommitContributions
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                color
                weekday
              }
            }
          }
        }
      }
    }
    """

    response = github_request(
        GRAPHQL_API,
        {
            "query": query,
            "variables": {
                "username": USERNAME
            }
        }
    )

    if response.get("errors"):
        raise RuntimeError(
            str(response["errors"])
        )

    collection = response["data"]["user"][
        "contributionsCollection"
    ]

    calendar = collection[
        "contributionCalendar"
    ]

    days = []

    for week in calendar["weeks"]:

        for day in week["contributionDays"]:

            days.append({
                "date": day["date"],
                "count": day["contributionCount"],
                "color": day["color"],
                "weekday": day["weekday"]
            })

    return {
        "commits": collection[
            "totalCommitContributions"
        ],
        "total": calendar[
            "totalContributions"
        ],
        "days": days
    }


# Main data collection process
def main():

    print("Collecting GitHub profile metrics...")

    profile = get_profile()
    repositories = get_repositories()

    stars = sum(
        repo.get("stargazers_count", 0)
        for repo in repositories
    )

    forks = sum(
        repo.get("forks_count", 0)
        for repo in repositories
    )

    languages = get_languages(repositories)

    try:
        contributions = get_contributions()

    except Exception as error:

        print(
            f"Contribution collection unavailable: {error}"
        )

        contributions = {
            "commits": None,
            "total": None,
            "days": []
        }

    metrics = {
        "username": USERNAME,

        "last_updated": datetime.now(
            timezone.utc
        ).isoformat(),

        "stats": {
            "repositories": profile.get(
                "public_repos", 0
            ),
            "commits": contributions["commits"],
            "stars": stars,
            "forks": forks,
            "followers": profile.get(
                "followers", 0
            ),
            "following": profile.get(
                "following", 0
            )
        },

        "languages": languages,

        "contributions": {
            "total": contributions["total"],
            "days": contributions["days"]
        }
    }

    CONFIG.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary = OUTPUT.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(metrics, indent=2),
        encoding="utf-8"
    )

    temporary.replace(OUTPUT)

    print("GitHub metrics collected successfully.")
    print(f"Output file: {OUTPUT}")


if __name__ == "__main__":
    main()

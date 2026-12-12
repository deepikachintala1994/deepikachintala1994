
import os
import json
import time

from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import defaultdict
from urllib.request import Request, urlopen
from urllib.parse import quote
from urllib.error import HTTPError, URLError


# ==================================================
# 1. LOAD CONFIGURATION
# ==================================================

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"

SETTINGS_FILE = CONFIG / "metrics.json"
OUTPUT_FILE = CONFIG / "metrics-data.json"

with SETTINGS_FILE.open(encoding="utf-8") as file:
    settings = json.load(file)

G = settings["github"]
S = settings["statistics"]
L = settings["languages"]
C = settings["contributions"]
E = settings["error_handling"]

USERNAME = G["username"]

TOKEN = os.getenv(
    G["token_environment_variable"]
)

REST_API = G["rest_api"].rstrip("/")
GRAPHQL_API = G["graphql_api"]

TIMEOUT = G["request_timeout_seconds"]
MAX_RETRIES = G["max_retries"]


# ==================================================
# 2. GITHUB API REQUEST HANDLER
# ==================================================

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

    for attempt in range(MAX_RETRIES + 1):

        try:

            request = Request(
                url,
                data=data,
                headers=headers
            )

            with urlopen(
                request,
                timeout=TIMEOUT
            ) as response:

                return json.loads(
                    response.read().decode("utf-8")
                )

        except HTTPError as error:

            retryable = error.code in (
                429, 500, 502, 503, 504
            )

            if error.code == 403:
                retryable = bool(
                    error.headers.get("Retry-After")
                )

            if not retryable or attempt == MAX_RETRIES:
                raise

            delay = error.headers.get("Retry-After")

            wait = (
                int(delay)
                if delay and delay.isdigit()
                else 2 ** attempt
            )

            time.sleep(wait)

        except (URLError, TimeoutError):

            if attempt == MAX_RETRIES:
                raise

            time.sleep(2 ** attempt)


# ==================================================
# 3. COLLECT PROFILE INFORMATION
# ==================================================

def get_profile():

    return github_request(
        f"{REST_API}/users/{USERNAME}"
    )


# ==================================================
# 4. COLLECT AND FILTER REPOSITORIES
# ==================================================

def get_repositories():

    repositories = []
    page = 1

    excluded = {
        name.lower()
        for name in G["exclude_repositories"]
    }

    while True:

        batch = github_request(
            f"{REST_API}/users/{USERNAME}/repos"
            f"?per_page=100&page={page}&type=owner"
        )

        if not batch:
            break

        for repo in batch:

            if (
                G["public_repositories_only"]
                and repo.get("private", False)
            ):
                continue

            if (
                not G["include_forks"]
                and repo.get("fork", False)
            ):
                continue

            if (
                not G["include_archived"]
                and repo.get("archived", False)
            ):
                continue

            if repo["name"].lower() in excluded:
                continue

            repositories.append(repo)

        if len(batch) < 100:
            break

        page += 1

    return repositories


# ==================================================
# 5. CALCULATE LANGUAGE PERCENTAGES
# ==================================================

def get_languages(repositories):

    if not L["enabled"]:
        return []

    language_bytes = defaultdict(int)

    excluded = set(
        L["excluded_languages"]
    )

    for repo in repositories:

        name = quote(
            repo["name"],
            safe=""
        )

        result = github_request(
            f"{REST_API}/repos/"
            f"{USERNAME}/{name}/languages"
        )

        for language, count in result.items():

            if language not in excluded:
                language_bytes[language] += count

    total = sum(language_bytes.values())

    if total == 0:
        return []

    ranked = sorted(
        language_bytes.items(),
        key=lambda item: item[1],
        reverse=True
    )

    max_languages = max(
        1, L["max_languages"]
    )

    if (
        L["group_remaining_as_others"]
        and len(ranked) > max_languages
    ):

        selected = ranked[:max_languages - 1]

        remaining = sum(
            count
            for _, count
            in ranked[max_languages - 1:]
        )

        selected.append(
            (L["others_label"], remaining)
        )

    else:

        selected = ranked[:max_languages]

    colors = L["colors"]
    fallback = L["fallback_colors"]

    result = []

    for index, (language, count) in enumerate(
        selected
    ):

        default_color = (
            fallback[index % len(fallback)]
            if fallback else "#A855F7"
        )

        result.append({

            "name": language,

            "bytes": count,

            "percentage": round(
                count / total * 100,
                L["decimal_places"]
            ),

            "color": colors.get(
                language,
                default_color
            )
        })

    return result


# ==================================================
# 6. CONTRIBUTION HEATMAP COLORS
# ==================================================

def contribution_color(level):

    mapping = {
        "NONE": "none",
        "FIRST_QUARTILE": "low",
        "SECOND_QUARTILE": "medium",
        "THIRD_QUARTILE": "high",
        "FOURTH_QUARTILE": "very_high"
    }

    key = mapping.get(
        level, "none"
    )

    return C["colors"][key]


# ==================================================
# 7. COLLECT GRAPHQL CONTRIBUTIONS
# ==================================================

def get_contributions(period_days):

    if not TOKEN:

        raise RuntimeError(
            "GITHUB_TOKEN is unavailable."
        )

    end = datetime.now(timezone.utc)

    start = end - timedelta(
        days=period_days
    )

    query = """
    query(
      $username: String!,
      $from: DateTime!,
      $to: DateTime!
    ) {
      user(login: $username) {
        contributionsCollection(
          from: $from,
          to: $to
        ) {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions

          contributionCalendar {
            totalContributions

            weeks {
              contributionDays {
                date
                weekday
                contributionCount
                contributionLevel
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
                "username": USERNAME,
                "from": start.isoformat(),
                "to": end.isoformat()
            }
        }
    )

    if response.get("errors"):

        raise RuntimeError(
            str(response["errors"])
        )

    user = response["data"]["user"]

    if user is None:

        raise RuntimeError(
            "GitHub user not found."
        )

    collection = user[
        "contributionsCollection"
    ]

    calendar = collection[
        "contributionCalendar"
    ]

    days = []
    weeks = []

    for week in calendar["weeks"]:

        week_days = []

        for day in week["contributionDays"]:

            record = {

                "date": day["date"],

                "weekday": day["weekday"],

                "count": day[
                    "contributionCount"
                ],

                "level": day[
                    "contributionLevel"
                ],

                "color": contribution_color(
                    day["contributionLevel"]
                )
            }

            days.append(record)
            week_days.append(record)

        weeks.append(week_days)

    return {

        "commits": collection[
            "totalCommitContributions"
        ],

        "pull_requests": collection[
            "totalPullRequestContributions"
        ],

        "issues": collection[
            "totalIssueContributions"
        ],

        "total": calendar[
            "totalContributions"
        ],

        "days": days,

        "weeks": weeks,

        "period_days": period_days
    }


# ==================================================
# 8. LOAD PREVIOUS SUCCESSFUL DATA
# ==================================================

def load_previous_data():

    if not OUTPUT_FILE.exists():
        return {}

    try:

        return json.loads(
            OUTPUT_FILE.read_text(
                encoding="utf-8"
            )
        )

    except (OSError, ValueError):

        return {}


# ==================================================
# 9. MAIN DATA COLLECTION PIPELINE
# ==================================================

def main():

    print("Starting GitHub metrics collection...")

    previous = load_previous_data()

    profile = get_profile()

    repositories = get_repositories()

    print(
        f"Eligible repositories: "
        f"{len(repositories)}"
    )

    stars = sum(
        repo["stargazers_count"]
        for repo in repositories
    )

    forks = sum(
        repo["forks_count"]
        for repo in repositories
    )

    languages = get_languages(
        repositories
    )

    contributions = {

        "commits": None,
        "pull_requests": None,
        "issues": None,
        "total": None,
        "days": [],
        "weeks": [],
        "period_days": C["period_days"]
    }

    contribution_status = "disabled"

    commit_count = None
    pull_requests = None
    issues = None

    needs_statistics = (
        S["enabled"]
        and any([
            S["show_commits"],
            S["show_pull_requests"],
            S["show_issues"]
        ])
    )

    if C["enabled"] or needs_statistics:

        try:

            if C["enabled"]:

                contributions = get_contributions(
                    C["period_days"]
                )

            if needs_statistics:

                if (
                    C["enabled"]
                    and S["commit_period_days"]
                    == C["period_days"]
                ):

                    stat_data = contributions

                else:

                    stat_data = get_contributions(
                        S["commit_period_days"]
                    )

                commit_count = stat_data["commits"]
                pull_requests = stat_data["pull_requests"]
                issues = stat_data["issues"]

            contribution_status = "success"

        except Exception as error:

            if E["log_api_errors"]:

                print(
                    "Contribution API unavailable:",
                    str(error)
                )

            contribution_status = "unavailable"

            if E["preserve_last_successful_dashboard"]:

                if previous:

                    print(
                        "Preserving previous metrics."
                    )

                    raise RuntimeError(
                        "Contribution refresh failed."
                    ) from error

    metrics = {

        "username": USERNAME,

        "stats": {

            "repositories": len(repositories),

            "commits": commit_count,

            "stars": stars,

            "forks": forks,

            "followers": profile.get("followers"),

            "following": profile.get("following"),

            "pull_requests": pull_requests,

            "issues": issues,

            "commit_period_days": S[
                "commit_period_days"
            ]
        },

        "languages": languages,

        "contributions": contributions,

        "collection_status": {
            "repositories": "success",
            "languages": "success",
            "contributions": contribution_status
        }
    }

    previous_values = {
        key: value
        for key, value in previous.items()
        if key != "last_updated"
    }

    if (
        settings["refresh"]["update_only_when_changed"]
        and previous_values == metrics
    ):

        print("No metric changes detected.")
        return

    metrics["last_updated"] = datetime.now(
        timezone.utc
    ).isoformat()

    CONFIG.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary = OUTPUT_FILE.with_suffix(".tmp")

    temporary.write_text(

        json.dumps(
            metrics,
            indent=2,
            ensure_ascii=False
        ),

        encoding="utf-8"
    )

    temporary.replace(OUTPUT_FILE)

    print("GitHub metrics collected successfully.")
    print(f"Output: {OUTPUT_FILE}")


# ==================================================
# 10. EXECUTE SCRIPT
# ==================================================

if __name__ == "__main__":
    main()

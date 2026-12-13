import json
import base64
import io
import textwrap
from pathlib import Path
from html import escape
from PIL import Image
from dashboard_icons import render_icon
ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"
ASSETS = ROOT / "assets"


def load_config(filename):
    with (CONFIG / filename).open(
        encoding="utf-8"
    ) as file:
        return json.load(file)


profile = load_config("profile.json")
theme = load_config("theme.json")
technologies = load_config("technologies.json")
about = load_config("about-me.json")
projects = load_config("projects.json")
graphics = load_config("graphics.json")
metrics = load_config("metrics.json")
metrics_data = load_config("metrics-data.json")

C = theme["colors"]
T = theme["typography"]
L = theme["layout"]

WIDTH = theme["canvas"]["width"]
HEIGHT = theme["canvas"]["height"]

svg = []


def add(value):
    svg.append(value)


def rect(x, y, w, h, fill, stroke="none", radius=8):
    add(
        f'<rect x="{x}" y="{y}" width="{w}" '
        f'height="{h}" rx="{radius}" '
        f'fill="{fill}" stroke="{stroke}"/>'
    )


def text(x, y, value, size=14, color=None,
         bold=False, anchor="start", terminal=False):

    color = color or C["text_primary"]

    font = (
        T["terminal_font"] if terminal
        else T["primary_font"]
    )

    weight = 700 if bold else 400

    add(
        f'<text x="{x}" y="{y}" '
        f'font-family="{escape(font)}" '
        f'font-size="{size}" '
        f'font-weight="{weight}" '
        f'text-anchor="{anchor}" '
        f'fill="{color}">'
        f'{escape(str(value))}</text>'
    )


def circle(x, y, radius, color):
    add(
        f'<circle cx="{x}" cy="{y}" '
        f'r="{radius}" fill="{color}"/>'
    )


def line(x1, y1, x2, y2, color):
    add(
        f'<line x1="{x1}" y1="{y1}" '
        f'x2="{x2}" y2="{y2}" '
        f'stroke="{color}"/>'
    )


def wrapped_text(x, y, value, width,
                 size=14, line_height=19,
                 max_lines=4, color=None,
                 bold=False):

    characters = max(1, int(width / (size * 0.56)))

    lines = textwrap.wrap(
        str(value),
        width=characters
    )

    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][:-1] + "…"

    for index, value in enumerate(lines):
        text(
            x, y + index * line_height,
            value, size, color, bold
        )

    return y + len(lines) * line_height


def panel(name, title=None):
    p = L[name]

    rect(
        p["x"], p["y"],
        p["width"], p["height"],
        C["panel_background"],
        C["border_subtle"],
        10
    )

    if title:
        text(
            p["x"] + 15,
            p["y"] + 27,
            title,
            T["section_heading_size"],
            C["heading"],
            True
        )

    return p


def render_artwork():
    cfg = graphics["header_artwork"]

    if not cfg["enabled"]:
        return

    source = ROOT / cfg["source"]

    with Image.open(source) as image:
        image = image.convert("RGBA")

        w, h = image.size
        crop = cfg["crop"]

        image = image.crop((
            round(w * crop["left"]),
            round(h * crop["top"]),
            round(w * crop["right"]),
            round(h * crop["bottom"])
        ))

        buffer = io.BytesIO()
        image.save(buffer, format="PNG")

    encoded = base64.b64encode(
        buffer.getvalue()
    ).decode("ascii")

    p = cfg["placement"]

    add(
        f'<image x="{p["x"]}" y="{p["y"]}" '
        f'width="{p["width"]}" '
        f'height="{p["height"]}" '
        f'preserveAspectRatio="xMidYMid meet" '
        f'href="data:image/png;base64,{encoded}"/>'
    )


def render_header(include_technologies=True):
    p = panel("header")

    x = p["x"] + 18
    y = p["y"]

    render_artwork()

    terminal = graphics["terminal"]

    for index, color in enumerate(
        terminal["dot_colors"]
    ):
        circle(
            x + index * terminal["dot_spacing"],
            y + 18,
            terminal["dot_radius"],
            color
        )

    text(
        x + 50, y + 23,
        profile["terminal_title"],
        T["terminal_title_size"],
        C["heading"],
        terminal=True
    )

    line(
        x, y + 35,
        p["x"] + 700, y + 35,
        C["border_subtle"]
    )

    text(
        x, y + 82,
        profile["terminal_symbol"],
        terminal["symbol_font_size"],
        C["primary"],
        True,
        terminal=True
    )

    text(
        x + 60, y + 82,
        profile["name"],
        T["name_size"],
        C["text_primary"],
        True,
        terminal=True
    )

    text(
        x, y + 114,
        " | ".join(profile["roles"]),
        T["role_size"],
        C["heading"]
    )

    text(
        x, y + 145,
        profile["tagline"] + "_",
        T["tagline_size"],
        C["typing_text"],
        True,
        terminal=True
    )

    if include_technologies:
        render_technologies()



def render_technologies():
    cfg = technologies["display"]

    items = [
        item for item in technologies["technologies"]
        if item["enabled"]
    ]

    if not items or not cfg["enabled"]:
        return

    p = L["header"]

    gap = cfg["badge_gap"]
    available = p["width"] - 24

    width = (
        available - gap * (len(items) - 1)
    ) / len(items)

    height = cfg["badge_height"]
    y = p["y"] + p["height"] - 54

    for index, item in enumerate(items):

        x = p["x"] + 12 + index * (width + gap)

        rect(
            x, y, width, height,
            C["card_background"],
            C["border_subtle"],
            cfg["badge_radius"]
        )

        icon_size = min(22, height - 10)

        add(
            render_icon(
                item["name"],
                x + 9,
                y + (height - icon_size) / 2,
                icon_size
            )
        )

        label = item["name"]

        font_size = min(
            cfg["font_size"],
            (width - icon_size - 24)
            / max(1, len(label) * 0.62)
        )

        text(
            x + icon_size + 16,
            y + height / 2 + font_size * 0.35,
            label,
            font_size,
            C["text_primary"],
            True
        )


def render_about():
    p = panel(
        "about_me",
        about["about_me"]["title"]
    )

    x = p["x"] + 15
    y = p["y"]

    wrapped_text(
        x, y + 48,
        about["about_me"]["description"],
        p["width"] - 30,
        T["body_size"] - 1,
        14,
        8,
        C["text_secondary"]
    )

    line(
        x, y + 155,
        p["x"] + p["width"] - 15,
        y + 155,
        C["border_subtle"]
    )

    text(
        x, y + 176,
        about["focus_areas"]["title"],
        T["section_heading_size"],
        C["heading"],
        True
    )

    for index, item in enumerate(
        about["focus_areas"]["items"][:5]
    ):
        item_y = y + 195 + index * 17

        circle(
            x + 5, item_y - 4,
            5, C["primary"]
        )

        text(
            x + 17, item_y,
            item,
            T["focus_area_size"]
        )

def render_projects(export_cards=False):
    p = panel(
        "featured_projects",
        projects["section"]["title"]
    )

    items = [
        item for item in projects["projects"]
        if item["enabled"]
    ][:3]

    if not items:
        return

    gap = 10
    width = (
        p["width"] - 26
        - gap * (len(items) - 1)
    ) / len(items)

    for index, item in enumerate(items):
        x = p["x"] + 13 + index * (width + gap)
        y = p["y"] + 40

        card_start = len(svg)

        rect(
            x, y, width, 226,
            C["card_background"],
            C["border_subtle"],
            8
        )

        rect(
            x + 12, y + 12,
            30, 30,
            C["technology_badge"],
            item["icon_color"],
            6
        )

        project_icons = [
            "ecommerce",
            "healthcare",
            "autonomous-driving"
        ]

        add(
            render_icon(
                project_icons[index],
                x + 16,
                y + 16,
                22
            )
        )

        title = item["title"]

        if item.get("subtitle"):
            title += " – " + item["subtitle"]

        wrapped_text(
            x + 12, y + 61,
            title, width - 24,
            T["project_title_size"],
            17, 3,
            C["text_primary"], True
        )

        wrapped_text(
            x + 12, y + 117,
            item["description"],
            width - 24,
            T["project_description_size"],
            16, 3,
            C["text_secondary"]
        )

        wrapped_text(
            x + 12, y + 170,
            " · ".join(item["technologies"]),
            width - 24,
            T["project_badge_size"],
            14, 3,
            C["heading"]
        )

        status = item["status"]

        status_color = projects[
            "status_colors"
        ].get(status, C["text_muted"])

        circle(
            x + 16, y + 210,
            4, status_color
        )

        text(
            x + 27, y + 214,
            status,
            T["project_status_size"],
            status_color
        )

        if export_cards:
            card_content = "\n".join(
                svg[card_start:]
            )

            card_width = width + 2
            card_height = 282
            export_y = y - 55

            heading_content = ""

            if index == 0:
                heading_start = len(svg)

                text(
                    x + 4,
                    export_y + 32,
                    projects["section"]["title"],
                    T["section_heading_size"],
                    C["heading"],
                    True
                )

                heading_content = "\n".join(
                    svg[heading_start:]
                )

                del svg[heading_start:]

            section = (
                f'<svg xmlns="http://www.w3.org/2000/svg" '
                f'width="{card_width}" '
                f'height="{card_height}" '
                f'viewBox="{x - 1} {export_y} '
                f'{card_width} {card_height}">\n'
                f'<rect x="{x - 1}" y="{export_y}" '
                f'width="{card_width}" '
                f'height="{card_height}" '
                f'fill="{C["background"]}"/>\n'
                f'{heading_content}\n'
                f'{card_content}\n'
                '</svg>'
            )

            filename = f'project-{item["id"]}.svg'

            output = ASSETS / filename

            output.write_text(
                section,
                encoding="utf-8"
            )

            print(
                f"Project card generated: {filename} "
                f"({output.stat().st_size} bytes)"
            )






def render_statistics():
    p = panel(
        "github_stats",
        metrics["statistics"]["title"]
    )

    stats = metrics_data["stats"]

    # Statistics cards
    stat_items = [
        ("Project Repos", "repositories", "repository"),
        ("Commits (1Y)", "commits", "commit"),
        ("Stars", "stars", "star"),
        ("Forks", "forks", "fork")
    ]

    left_width = p["width"] * 0.51
    card_gap = 8
    card_width = (left_width - 30 - card_gap) / 2
    card_height = 58

    for index, (label, key, icon_name) in enumerate(stat_items):

        x = p["x"] + 14 + (index % 2) * (
            card_width + card_gap
        )

        y = p["y"] + 39 + (index // 2) * (
            card_height + card_gap
        )

        rect(
            x, y,
            card_width, card_height,
            C["card_background"],
            C["border_subtle"],
            7
        )

        add(
            render_icon(
                icon_name,
                x + 8,
                y + 9,
                14
            )
        )

        text(
            x + 27,
            y + 20,
            label,
            10,
            C["text_muted"]
        )

        value = stats.get(key)

        text(
            x + 10,
            y + 46,
            value if value is not None else "N/A",
            25,
            C["text_primary"],
            True
        )

    # Vertical separator
    separator_x = p["x"] + left_width

    line(
        separator_x,
        p["y"] + 40,
        separator_x,
        p["y"] + p["height"] - 15,
        C["border_subtle"]
    )

    # Language distribution
    languages = metrics_data.get("languages") or []

    right_x = separator_x + 10
    right_width = p["width"] - left_width - 20

    cx = right_x + right_width / 2
    cy = p["y"] + 83

    text(
        cx,
        p["y"] + 43,
        "Most Used Languages",
        12,
        C["heading"],
        True,
        "middle"
    )

    radius = 26
    circumference = 2 * 3.141592653589793 * radius

    total = sum(
        max(0, item["bytes"])
        for item in languages
    )

    add(
        f'<circle cx="{cx}" cy="{cy}" '
        f'r="{radius}" fill="none" '
        f'stroke="{C["border_subtle"]}" '
        f'stroke-width="9"/>'
    )

    offset = 0

    if total:
        for item in languages:

            length = (
                circumference
                * max(0, item["bytes"])
                / total
            )

            if length:
                add(
                    f'<circle cx="{cx}" cy="{cy}" '
                    f'r="{radius}" fill="none" '
                    f'stroke="{escape(item["color"])}" '
                    f'stroke-width="9" '
                    f'stroke-dasharray="{length} {circumference}" '
                    f'stroke-dashoffset="{-offset}" '
                    f'transform="rotate(-90 {cx} {cy})"/>'
                )

            offset += length

    dominant = (
        max(languages, key=lambda item: item["bytes"])
        if languages and total else None
    )

    center_label = (
        f'{dominant["percentage"]:.1f}%'
        if dominant else "N/A"
    )

    text(
        cx,
        cy + 4,
        center_label,
        12,
        C["text_primary"],
        True,
        "middle"
    )

    # Language legend
    for index, item in enumerate(languages[:4]):

        x = right_x
        y = p["y"] + 124 + index * 12

        circle(
            x + 3,
            y - 3,
            3,
            item["color"]
        )

        text(
            x + 11,
            y,
            item["name"],
            10,
            C["text_secondary"]
        )

        text(
            p["x"] + p["width"] - 12,
            y,
            f'{item["percentage"]:.1f}%',
            10,
            C["text_primary"],
            anchor="end"
        )



def render_contributions():
    from datetime import date, timedelta
    from collections import defaultdict
    from math import ceil

    p = panel(
        "contribution_activity",
        metrics["contributions"]["title"]
    )

    data = metrics_data["contributions"]

    days = sorted(
        data.get("days") or [],
        key=lambda item: item["date"]
    )

    # Chart configuration
    chart_x = p["x"] + 34
    chart_y = p["y"] + 65
    chart_width = p["width"] - 49
    chart_height = 65
    baseline = chart_y + chart_height

    display_weeks = int(metrics["contributions"].get("display_weeks", 12))
    display_weeks = max(1, min(display_weeks, 53))

    # Subtitle
    text(
        p["x"] + 15,
        p["y"] + 43,
        f"Weekly activity | Last {display_weeks} weeks",
        11,
        C["text_muted"]
    )

    if not days:
        text(
            p["x"] + p["width"] / 2,
            p["y"] + 100,
            "Contribution data unavailable",
            12,
            C["text_muted"],
            False,
            "middle"
        )
        return

    # Aggregate daily contributions into calendar weeks
    weekly_counts = defaultdict(int)

    for item in days:
        current = date.fromisoformat(item["date"])

        week_start = current - timedelta(
            days=current.weekday()
        )

        weekly_counts[week_start] += int(
            item["count"]
        )

    # Identify the configured number of calendar weeks
    latest = date.fromisoformat(days[-1]["date"])

    current_week = latest - timedelta(
        days=latest.weekday()
    )

    weeks = [
        current_week - timedelta(weeks=display_weeks - 1 - index)
        for index in range(display_weeks)
    ]

    values = [
        weekly_counts.get(week, 0)
        for week in weeks
    ]

    # Dynamic Y-axis scale
    maximum = max(values)

    tick_step = max(
        1,
        ceil(maximum / 3)
    )

    axis_max = tick_step * 3

    # Horizontal grid lines and Y-axis labels
    for index in range(4):

        value = index * tick_step

        y = baseline - (
            value / axis_max
        ) * chart_height

        add(
            f'<line x1="{chart_x}" y1="{y}" '
            f'x2="{chart_x + chart_width}" y2="{y}" '
            f'stroke="{C["border_subtle"]}" '
            f'stroke-width="0.7" '
            f'stroke-dasharray="3 4"/>'
        )

        text(
            chart_x - 7,
            y + 3,
            str(value),
            9,
            C["text_muted"],
            anchor="end"
        )

    # Premium purple gradient
    add(
        '<defs>'
        '<linearGradient id="weeklyContributionGradient" '
        'x1="0%" y1="100%" x2="0%" y2="0%">'
        '<stop offset="0%" stop-color="#5521A0"/>'
        '<stop offset="100%" stop-color="#C084FC"/>'
        '</linearGradient>'
        '</defs>'
    )

    slot_width = chart_width / display_weeks
    bar_width = slot_width * 0.60

    # Draw weekly contribution bars
    for index, (week, value) in enumerate(
        zip(weeks, values)
    ):

        x = (
            chart_x
            + index * slot_width
            + (slot_width - bar_width) / 2
        )

        height = (
            value / axis_max
        ) * chart_height

        if value > 0:

            add(
                f'<rect x="{x}" '
                f'y="{baseline - height}" '
                f'width="{bar_width}" '
                f'height="{height}" '
                f'rx="3" '
                f'fill="url(#weeklyContributionGradient)"/>'
            )

            # Actual weekly contribution count
            text(
                x + bar_width / 2,
                baseline - height - 5,
                str(value),
                10,
                "#E9D5FF",
                True,
                "middle"
            )

        else:

            # Zero-activity baseline marker
            rect(
                x,
                baseline - 1,
                bar_width,
                1,
                "#39205F",
                radius=0
            )

        # Week starting date
        label_interval = max(1, ceil(display_weeks / 12))

        if index % label_interval == 0:
            text(
                x + bar_width / 2,
                baseline + 14,
                week.strftime("%m/%d"),
                8,
                C["text_muted"],
                False,
                "middle"
            )

    # Total contributions during the configured display period
    total = sum(values)

    text(
        p["x"] + 15,
        p["y"] + 166,
        f"{total:,} contributions",
        11,
        C["text_secondary"],
        True
    )

    # Footer message
    text(
        p["x"] + p["width"] - 15,
        p["y"] + 166,
        metrics["contributions"]["footer_text"],
        11,
        C["heading"],
        True,
        "end"
    )






def render_connect(export_cards=False):
    p = panel("connect", "Let's Connect")

    contacts = {
        "linkedin": (
            "LinkedIn",
            "Professional Network",
            "#0A66C2"
        ),
        "github": (
            "GitHub",
            "Projects & Repositories",
            "#A78BFA"
        )
    }

    card_x = p["x"] + 14
    card_width = p["width"] - 28
    card_height = 45

    active_links = [
        (name.lower(), url)
        for name, url in profile["social_links"].items()
        if url and name.lower() in contacts
    ]

    for index, (name, url) in enumerate(active_links):

        label, description, accent = contacts[name]

        x = card_x
        y = p["y"] + 36 + index * 52

        card_start = len(svg)

        # Contact card background
        rect(
            x,
            y,
            card_width,
            card_height,
            C["card_background"],
            C["border_subtle"],
            7
        )

        # Icon background
        rect(
            x + 9,
            y + 9,
            27,
            27,
            "#171126",
            accent,
            6
        )

        # LinkedIn icon
        if name == "linkedin":
            text(
                x + 22.5,
                y + 28,
                "in",
                17,
                "#60A5FA",
                True,
                "middle"
            )

        # GitHub icon
        elif name == "github":
            add(
                f'<g transform="translate({x + 12.5} {y + 12.5}) '
                'scale(0.833333)" fill="#E9D5FF">'
                '<path d="M12 0 '
                'C5.373 0 0 5.373 0 12 '
                'c0 5.302 3.438 9.8 8.205 11.385 '
                '.6.113.82-.258.82-.577 '
                '0-.285-.01-1.04-.015-2.04 '
                '-3.338.724-4.043-1.61-4.043-1.61 '
                '-.546-1.387-1.333-1.756-1.333-1.756 '
                '-1.09-.745.083-.729.083-.729 '
                '1.205.084 1.838 1.236 1.838 1.236 '
                '1.07 1.835 2.809 1.305 3.495.998 '
                '.108-.776.418-1.305.762-1.605 '
                '-2.665-.3-5.466-1.334-5.466-5.931 '
                '0-1.31.469-2.381 1.236-3.221 '
                '-.124-.303-.536-1.524.117-3.176 '
                '0 0 1.008-.322 3.301 1.23 '
                'a11.52 11.52 0 0 1 3.003-.404 '
                'c1.02.005 2.045.138 3.003.404 '
                '2.291-1.552 3.297-1.23 3.297-1.23 '
                '.655 1.653.243 2.874.119 3.176 '
                '.77.84 1.235 1.911 1.235 3.221 '
                '0 4.609-2.804 5.628-5.475 5.921 '
                '.429.372.823 1.102.823 2.222 '
                '0 1.606-.015 2.896-.015 3.286 '
                '0 .321.216.694.825.576 '
                'C20.565 21.795 24 17.3 24 12 '
                'c0-6.627-5.373-12-12-12z"/>'
                '</g>'
            )
        text(
            x + 45,
            y + 18,
            label,
            14,
            C["heading"],
            True
        )

        # Contact description
        text(
            x + 45,
            y + 33,
            description,
            11,
            C["text_muted"]
        )

        # Decorative external-link arrow
        arrow_x = x + card_width - 19
        arrow_y = y + 16

        add(
            f'<path d="M{arrow_x - 4} {arrow_y + 8} '
            f'L{arrow_x + 4} {arrow_y} '
            f'M{arrow_x - 3} {arrow_y} '
            f'H{arrow_x + 4} V{arrow_y + 7}" '
            'fill="none" stroke="#C084FC" '
            'stroke-width="1.5" '
            'stroke-linecap="round" '
            'stroke-linejoin="round"/>'
        )

        # Export independent social card
        if export_cards:
            card_content = "\n".join(
                svg[card_start:]
            )

            export_width = card_width + 2
            export_height = card_height + 2

            section = (
                f'<svg xmlns="http://www.w3.org/2000/svg" '
                f'width="{export_width}" '
                f'height="{export_height}" '
                f'viewBox="{x - 1} {y - 1} '
                f'{export_width} {export_height}">\n'
                f'<rect x="{x - 1}" y="{y - 1}" '
                f'width="{export_width}" '
                f'height="{export_height}" '
                f'fill="{C["background"]}"/>\n'
                f'{card_content}\n'
                '</svg>'
            )

            filename = f"social-{name}.svg"

            output = ASSETS / filename

            output.write_text(
                section,
                encoding="utf-8"
            )

            print(
                f"Social card generated: {filename} "
                f"({output.stat().st_size} bytes)"
            )

    # Location
    location_x = p["x"] + 20
    location_y = p["y"] + 155

    add(
        f'<g transform="translate({location_x} '
        f'{location_y - 12})" '
        'fill="none" stroke="#C084FC" '
        'stroke-width="1.5">'
        '<path d="M7 0C3.1 0 0 3.1 0 7'
        'C0 12 7 18 7 18'
        'S14 12 14 7C14 3.1 10.9 0 7 0Z"/>'
        '<circle cx="7" cy="7" r="2.5"/>'
        '</g>'
    )

    text(
        location_x + 23,
        location_y + 2,
        profile["location"],
        12,
        C["text_secondary"]
    )







def render_footer():
    p = L["footer"]
    cfg = graphics["footer_wave"]

    if not cfg["enabled"]:
        return

    rect(
        p["x"], p["y"],
        p["width"], p["height"],
        C["background"]
    )

    for index in range(cfg["wave_count"]):
        y = p["y"] + 20 + index * 1.2

        color = cfg["colors"][
            index % len(cfg["colors"])
        ]

        add(
            f'<path d="M8 {y} '
            f'Q150 {y-24} 300 {y} '
            f'T600 {y} T900 {y} T1192 {y}" '
            f'fill="none" stroke="{color}" '
            f'stroke-width="{cfg["stroke_width"]}" '
            f'opacity="{cfg["opacity"]}"/>'
        )

    rect(
        380, p["y"] + 10,
        440, 26,
        C["background"]
    )

    text(
        WIDTH / 2,
        p["y"] + 28,
        profile["footer"]["text"],
        T["footer_size"],
        C["heading"],
        True, "middle"
    )
def export_svg_section(filename, x, y, width, height):
    output = ASSETS / filename

    content = "\n".join(svg[1:-1])

    section = (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" '
        f'viewBox="{x} {y} {width} {height}">\n'
        f'{content}\n'
        '</svg>'
    )

    output.write_text(
        section,
        encoding="utf-8"
    )
def export_technology_cards():
    cfg = technologies["display"]

    items = [
        item for item in technologies["technologies"]
        if item["enabled"]
    ]

    if not items or not cfg["enabled"]:
        return

    p = L["header"]
    gap = cfg["badge_gap"]
    available = p["width"] - 24

    width = (
        available - gap * (len(items) - 1)
    ) / len(items)

    height = cfg["badge_height"]

    for item in items:

        start = len(svg)

        rect(
            0, 0, width + 2, height + 2,
            C["background"],
            radius=0
        )

        rect(
            1, 1, width, height,
            C["card_background"],
            C["border_subtle"],
            cfg["badge_radius"]
        )

        icon_size = min(22, height - 10)

        add(
            render_icon(
                item["name"],
                10,
                1 + (height - icon_size) / 2,
                icon_size
            )
        )

        label = item["name"]

        font_size = min(
            cfg["font_size"],
            (width - icon_size - 24)
            / max(1, len(label) * 0.62)
        )

        text(
            icon_size + 17,
            1 + height / 2 + font_size * 0.35,
            label,
            font_size,
            C["text_primary"],
            True
        )

        content = "\n".join(svg[start:])
        del svg[start:]

        filename = (
            item["name"].lower().replace(" ", "-")
            + ".svg"
        )

        section = (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{width + 2}" height="{height + 2}" '
            f'viewBox="0 0 {width + 2} {height + 2}">\n'
            f'{content}\n'
            '</svg>'
        )

        output = ASSETS / filename

        output.write_text(
            section,
            encoding="utf-8"
        )

        print(
            f"Technology card generated: {filename} "
            f"({output.stat().st_size} bytes)"
        )

def export_panel(filename, panel_name, render_function):
    p = L[panel_name]

    x = p["x"] - 1
    y = p["y"] - 1

    width = p["width"] + 2
    height = p["height"] + 2

    start = len(svg)

    try:
        rect(
            x, y, width, height,
            C["background"],
            radius=0
        )

        render_function()

        content = "\n".join(svg[start:])

    finally:
        del svg[start:]

    section = (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" '
        f'viewBox="{x} {y} {width} {height}">\n'
        f'{content}\n'
        '</svg>'
    )

    output = ASSETS / filename

    output.write_text(
        section,
        encoding="utf-8"
    )

    print(
        f"Panel generated: {filename} "
        f"({output.stat().st_size} bytes)"
    )



def export_profile_header():
    p = L["header"]

    original_height = p["height"]
    start = len(svg)

    header_height = 170

    try:
        p["height"] = header_height

        render_header(
            include_technologies=False
        )

        content = "\n".join(svg[start:])

    finally:
        p["height"] = original_height
        del svg[start:]

    x = p["x"] - 1
    y = p["y"] - 1

    width = p["width"] + 2
    height = header_height + 2

    section = (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{width}" height="{height}" '
        f'viewBox="{x} {y} {width} {height}">\n'
        f'{content}\n'
        '</svg>'
    )

    output = ASSETS / "profile-header.svg"

    output.write_text(
        section,
        encoding="utf-8"
    )

    print(
        f"Profile header generated: {output.name} "
        f"({output.stat().st_size} bytes)"
    )




def main():
    add(
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{WIDTH}" height="{HEIGHT}" '
        f'viewBox="0 0 {WIDTH} {HEIGHT}">'
    )

    rect(
        0, 0, WIDTH, HEIGHT,
        C["background"],
        radius=12
    )

    render_header()
    render_about()
    render_projects(export_cards=True)
    render_statistics()
    render_contributions()
    render_connect(export_cards=True)
    render_footer()

    add("</svg>")

    output = ASSETS / "dashboard-preview.svg"

    output.write_text(
        "\n".join(svg),
        encoding="utf-8"
    )
    
    export_technology_cards()
    export_profile_header()

    export_panel(
        "profile-about.svg",
        "about_me",
        render_about
    )

    export_panel(
        "profile-statistics.svg",
        "github_stats",
        render_statistics
    )

    export_panel(
        "profile-contributions.svg",
        "contribution_activity",
        render_contributions
    )

    export_panel(
        "profile-footer.svg",
        "footer",
        render_footer
    )

    print(f"Dashboard generated: {output}")



if __name__ == "__main__":
    main()

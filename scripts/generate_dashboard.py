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


def render_header():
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
        x, y + 51,
        about["about_me"]["description"],
        p["width"] - 30,
        T["body_size"],
        18,
        5,
        C["text_secondary"]
    )

    line(
        x, y + 137,
        p["x"] + p["width"] - 15,
        y + 137,
        C["border_subtle"]
    )

    text(
        x, y + 160,
        about["focus_areas"]["title"],
        T["section_heading_size"],
        C["heading"],
        True
    )

    for index, item in enumerate(
        about["focus_areas"]["items"][:5]
    ):
        item_y = y + 181 + index * 20

        circle(
            x + 5, item_y - 4,
            5, C["primary"]
        )

        text(
            x + 17, item_y,
            item,
            T["focus_area_size"]
        )


def render_projects():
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



def render_statistics():
    p = panel(
        "github_stats",
        metrics["statistics"]["title"]
    )

    stats = metrics_data["stats"]

    # Statistics cards
    stat_items = [
        ("Repositories", "repositories", "repository"),
        ("Commits", "commits", "commit"),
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

    p = panel(
        "contribution_activity",
        metrics["contributions"]["title"]
    )

    data = metrics_data["contributions"]

    days = sorted(
        data.get("days") or [],
        key=lambda item: item["date"]
    )

    # Premium purple heatmap palette
    palette = [
        "#191326",
        "#39205F",
        "#6435A5",
        "#9254DE",
        "#C084FC"
    ]

    # Subtitle
    text(
        p["x"] + 15,
        p["y"] + 43,
        "Last 12 months",
        11,
        C["text_muted"]
    )

    if days:
        first = date.fromisoformat(days[0]["date"])
        last = date.fromisoformat(days[-1]["date"])

        start = first - timedelta(
            days=(first.weekday() + 1) % 7
        )

        columns = (last - start).days // 7 + 1

        pitch = min(
            7.0,
            (p["width"] - 30) / columns
        )

        grid_x = p["x"] + 15
        grid_y = p["y"] + 70

        # Preserve contribution intensity levels
        active_colors = sorted({
            item["color"]
            for item in days
            if item.get("count", 0) > 0
        })

        color_map = {}

        for index, color in enumerate(active_colors):
            level = min(
                4,
                1 + index * 4 // max(1, len(active_colors))
            )
            color_map[color] = palette[level]

        # Dynamic month labels
        previous_month = None
        previous_label_x = grid_x - 40

        for item in days:
            current = date.fromisoformat(item["date"])

            delta = (current - start).days
            week, day = divmod(delta, 7)

            x = grid_x + week * pitch
            y = grid_y + day * 7.5

            month_key = (current.year, current.month)

            if month_key != previous_month:
                if (
                    x - previous_label_x >= 23
                    and x + 20 <= p["x"] + p["width"] - 10
                ):
                    text(
                        x,
                        grid_y - 8,
                        current.strftime("%b"),
                        9,
                        C["text_muted"]
                    )

                    previous_label_x = x

                previous_month = month_key

            count = item.get("count")

            if count == 0:
                color = palette[0]
            elif count is None:
                color = item["color"]
            else:
                color = color_map.get(
                    item["color"],
                    palette[2]
                )

            rect(
                x,
                y,
                max(1, pitch - 1.2),
                6.2,
                color,
                radius=1
            )

    else:
        text(
            p["x"] + p["width"] / 2,
            p["y"] + 95,
            "Contribution data unavailable",
            11,
            C["text_muted"],
            False,
            "middle"
        )

    # Actual contribution count
    total = data.get("total")

    total_label = (
        f"{total:,} contributions"
        if total is not None
        else "Contributions unavailable"
    )

    text(
        p["x"] + 15,
        p["y"] + 137,
        total_label,
        11,
        C["text_secondary"],
        True
    )

    # Contribution intensity legend
    legend_x = p["x"] + p["width"] - 112
    legend_y = p["y"] + 129

    text(
        legend_x - 5,
        legend_y + 7,
        "Less",
        9,
        C["text_muted"],
        anchor="end"
    )

    for index, color in enumerate(palette):
        rect(
            legend_x + index * 12,
            legend_y,
            9,
            9,
            color,
            radius=2
        )

    text(
        legend_x + 63,
        legend_y + 7,
        "More",
        9,
        C["text_muted"]
    )

    # Footer
    text(
        p["x"] + p["width"] / 2,
        p["y"] + 162,
        metrics["contributions"]["footer_text"],
        12,
        C["heading"],
        True,
        "middle"
    )




def render_connect():
    p = panel("connect", "Let's Connect")

    for index, (name, url) in enumerate(
        profile["social_links"].items()
    ):
        if not url:
            continue

        text(
            p["x"] + 17,
            p["y"] + 62 + index * 27,
            name.capitalize(),
            T["contact_size"] + 2,
            C["heading"],
            True
        )

    text(
        p["x"] + 17,
        p["y"] + 137,
        profile["location"],
        12, C["text_muted"]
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
    render_projects()
    render_statistics()
    render_contributions()
    render_connect()
    render_footer()

    add("</svg>")

    output = ASSETS / "dashboard-preview.svg"

    output.write_text(
        "\n".join(svg),
        encoding="utf-8"
    )

    print(f"Dashboard generated: {output}")


if __name__ == "__main__":
    main()

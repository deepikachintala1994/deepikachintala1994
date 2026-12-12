
"""
Reusable SVG icon library for Deepika Chintala's
Machine Learning portfolio dashboard.

All icons use a 24 x 24 coordinate system.
No external Python packages are required.
"""

from html import escape


# ==========================================
# TECHNOLOGY ICONS
# ==========================================

ICONS = {

    "python": """
        <path fill="#3776AB"
          d="M12 2C6 2 6 5 6 7v3h7v1H4
          C1 11 1 14 1 16s1 4 4 4h2v-4
          c0-3 2-4 5-4h5c3 0 4-2 4-5
          V6c0-3-3-4-9-4z"/>
        <circle cx="9" cy="5" r="1" fill="white"/>
        <path fill="#FFD343"
          d="M17 4v4c0 3-2 4-5 4H7
          c-3 0-4 2-4 5v1c0 3 3 4 9 4
          s6-3 6-5v-3h-7v-1h9
          c3 0 3-3 3-5s-1-4-4-4z"
          transform="rotate(180 12 13)"/>
        <circle cx="15" cy="19" r="1" fill="white"/>
    """,

    "sql": """
        <ellipse cx="12" cy="5" rx="9" ry="3"
          fill="#38BDF8"/>
        <path d="M3 5v14c0 4 18 4 18 0V5"
          fill="#075985" stroke="#38BDF8"/>
        <path d="M3 10c0 4 18 4 18 0
                 M3 15c0 4 18 4 18 0"
          fill="none" stroke="#7DD3FC"
          stroke-width="1.5"/>
    """,

    "scikit-learn": """
        <ellipse cx="7" cy="14" rx="6" ry="7"
          fill="#29ABE2"/>
        <ellipse cx="16" cy="10" rx="8" ry="8"
          fill="#F89939"/>
        <text x="16" y="12" text-anchor="middle"
          font-family="Arial" font-size="6"
          font-weight="bold" fill="#111827">ML</text>
    """,

    "tensorflow": """
        <path fill="#FF6F00"
          d="M12 1L1 7v5l8-5v15l5-3V7l8 5V7z"/>
        <path fill="#FFA800"
          d="M14 12l6 3v5l-6-3z"/>
    """,

    "tableau": """
        <g stroke-width="2" stroke-linecap="round">
          <path d="M12 7v10M7 12h10"
            stroke="#E97627"/>
          <path d="M4 2v6M1 5h6"
            stroke="#5B8DB8"/>
          <path d="M20 2v6M17 5h6"
            stroke="#5B8DB8"/>
          <path d="M4 16v6M1 19h6"
            stroke="#E8762C"/>
          <path d="M20 16v6M17 19h6"
            stroke="#5B8DB8"/>
        </g>
    """,

    "aws": """
        <text x="12" y="13" text-anchor="middle"
          font-family="Arial" font-size="11"
          font-weight="bold" fill="#F8FAFC">aws</text>
        <path d="M3 17Q12 23 21 16"
          stroke="#FF9900" stroke-width="2"
          fill="none" stroke-linecap="round"/>
        <path d="M17 16l5-1-1 5"
          fill="none" stroke="#FF9900"
          stroke-width="1.5"/>
    """,

    "pyspark": """
        <path d="M12 1l3 7 8 1-6 5 2 8
                 -7-4-7 4 2-8-6-5 8-1z"
          fill="none" stroke="#F97316"
          stroke-width="2" stroke-linejoin="round"/>
        <path d="M4 12h9M2 16h9M1 20h7"
          stroke="#F8FAFC" stroke-width="1.5"
          stroke-linecap="round"/>
    """,

    "apache-kafka": """
        <g stroke="#E5E7EB" stroke-width="1.8"
          fill="none">
          <path d="M8 5v14M8 12l9-7M8 12l9 7"/>
          <circle cx="8" cy="4" r="3"/>
          <circle cx="8" cy="12" r="3"/>
          <circle cx="8" cy="20" r="3"/>
          <circle cx="19" cy="4" r="3"/>
          <circle cx="19" cy="20" r="3"/>
        </g>
    """,


    # ======================================
    # FEATURED PROJECT ICONS
    # ======================================

    "ecommerce": """
        <g fill="none" stroke="#38BDF8"
          stroke-width="1.8" stroke-linecap="round"
          stroke-linejoin="round">
          <path d="M2 3h3l3 13h12l3-10H6"/>
          <circle cx="10" cy="21" r="1.5"/>
          <circle cx="19" cy="21" r="1.5"/>
          <path d="M11 10h7M14.5 7v6"/>
        </g>
    """,

    "healthcare": """
        <path d="M12 21L3 12C-3 5 7-2 12 5
                 C17-2 27 5 21 12Z"
          fill="none" stroke="#E879F9"
          stroke-width="1.8"/>
        <path d="M2 12h5l2-4 4 8 2-4h7"
          fill="none" stroke="#E879F9"
          stroke-width="1.5"
          stroke-linejoin="round"/>
    """,

    "autonomous-driving": """
        <g fill="none" stroke="#818CF8"
          stroke-width="1.7"
          stroke-linecap="round"
          stroke-linejoin="round">
          <path d="M4 10l3-6h10l3 6"/>
          <rect x="2" y="10" width="20"
            height="9" rx="3"/>
          <path d="M5 19v3M19 19v3"/>
          <path d="M6 14h3M15 14h3"/>
          <path d="M9 2Q12 0 15 2"/>
        </g>
    """,


    # ======================================
    # GITHUB STATISTICS ICONS
    # ======================================

    "repository": """
        <g fill="none" stroke="#A855F7"
          stroke-width="1.7">
          <rect x="4" y="2" width="16"
            height="20" rx="2"/>
          <path d="M8 2v20M11 7h6M11 11h6"/>
        </g>
    """,

    "star": """
        <path d="M12 2l3 7 8 1-6 5 2 7
                 -7-4-7 4 2-7-6-5 8-1z"
          fill="none" stroke="#FBBF24"
          stroke-width="1.7"
          stroke-linejoin="round"/>
    """,

    "commit": """
        <g fill="none" stroke="#38BDF8"
          stroke-width="1.8">
          <path d="M1 12h6M17 12h6"/>
          <circle cx="12" cy="12" r="5"/>
        </g>
    """,

    "fork": """
        <g fill="none" stroke="#C084FC"
          stroke-width="1.7">
          <circle cx="5" cy="4" r="3"/>
          <circle cx="19" cy="4" r="3"/>
          <circle cx="12" cy="20" r="3"/>
          <path d="M5 7v3q0 4 7 4t7-4V7
                   M12 14v3"/>
        </g>
    """,

    "activity": """
        <path d="M1 12h5l4-9 4 18 4-9h5"
          fill="none" stroke="#A855F7"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round"/>
    """,


    # ======================================
    # SOCIAL AND SECTION ICONS
    # ======================================

    "linkedin": """
        <rect width="24" height="24" rx="4"
          fill="#0A66C2"/>
        <text x="12" y="18"
          text-anchor="middle"
          font-family="Arial"
          font-size="17"
          font-weight="bold"
          fill="#FFFFFF">in</text>
    """,

    "github": """
        <path fill="#F8FAFC"
          d="M12 0a12 12 0 0 0-3.8 23.4
          c.6.1.8-.3.8-.6v-2.3
          c-3.3.7-4-1.4-4-1.4
          -.5-1.4-1.3-1.8-1.3-1.8
          -1.1-.8.1-.8.1-.8
          1.2.1 1.8 1.2 1.8 1.2
          1.1 1.8 2.8 1.3 3.5 1
          .1-.8.4-1.3.8-1.6
          -2.7-.3-5.5-1.3-5.5-5.9
          0-1.3.5-2.4 1.2-3.2
          -.1-.3-.5-1.5.1-3.2
          0 0 1-.3 3.3 1.2
          a11.5 11.5 0 0 1 6 0
          c2.3-1.5 3.3-1.2 3.3-1.2
          .6 1.7.2 2.9.1 3.2
          .8.8 1.2 1.9 1.2 3.2
          0 4.6-2.8 5.6-5.5 5.9
          .4.4.8 1.1.8 2.2v3.5
          c0 .3.2.7.8.6A12 12 0 0 0 12 0z"/>
    """,

    "location": """
        <path d="M12 23S3 14 3 9a9 9 0 0 1
                 18 0c0 5-9 14-9 14z"
          fill="none" stroke="#C084FC"
          stroke-width="1.7"/>
        <circle cx="12" cy="9" r="3"
          fill="none" stroke="#C084FC"
          stroke-width="1.7"/>
    """,

    "email": """
        <rect x="2" y="4" width="20"
          height="16" rx="3"
          fill="none" stroke="#38BDF8"
          stroke-width="1.7"/>
        <path d="M2 6l10 8L22 6"
          fill="none" stroke="#38BDF8"
          stroke-width="1.7"/>
    """,

    "user": """
        <circle cx="12" cy="7" r="4"
          fill="none" stroke="#C084FC"
          stroke-width="1.7"/>
        <path d="M3 23v-3a9 9 0 0 1 18 0v3"
          fill="none" stroke="#C084FC"
          stroke-width="1.7"/>
    """,

    "target": """
        <g fill="none" stroke="#A855F7"
          stroke-width="1.7">
          <circle cx="12" cy="12" r="10"/>
          <circle cx="12" cy="12" r="6"/>
          <circle cx="12" cy="12" r="2"/>
        </g>
    """,

    "code": """
        <g fill="none" stroke="#38BDF8"
          stroke-width="1.8"
          stroke-linecap="round"
          stroke-linejoin="round">
          <path d="M7 5L1 12l6 7
                   M17 5l6 7-6 7
                   M14 2l-4 20"/>
        </g>
    """,

    "default": """
        <circle cx="12" cy="12" r="5"
          fill="#A855F7"/>
    """
}


# ==========================================
# ICON NAME ALIASES
# ==========================================

ALIASES = {
    "sklearn": "scikit-learn",
    "scikit learn": "scikit-learn",
    "apache kafka": "apache-kafka",
    "kafka": "apache-kafka",
    "apache spark": "pyspark",
    "spark": "pyspark",
    "database": "sql",
    "e-commerce": "ecommerce",
    "recommendation": "ecommerce",
    "medical": "healthcare",
    "heart-pulse": "healthcare",
    "ev": "autonomous-driving",
    "car": "autonomous-driving",
    "computer-vision": "autonomous-driving",
    "repos": "repository",
    "repositories": "repository",
    "stars": "star",
    "commits": "commit",
    "forks": "fork",
    "contributions": "activity",
    "about-me": "user",
    "focus": "target"
}


# ==========================================
# REUSABLE SVG RENDERING FUNCTION
# ==========================================

def render_icon(name, x=0, y=0, size=24):
    """
    Render an SVG icon at a given position.

    Parameters
    ----------
    name : str
        Technology or icon name.
    x : float
        Horizontal position.
    y : float
        Vertical position.
    size : float
        Icon width and height in SVG units.

    Returns
    -------
    str
        SVG markup ready for the dashboard.
    """

    key = str(name).strip().lower()
    key = ALIASES.get(key, key)

    content = ICONS.get(key, ICONS["default"])

    x = float(x)
    y = float(y)
    size = float(size)

    if size <= 0:
        raise ValueError("Icon size must be positive.")

    scale = size / 24

    return (
        f'<g transform="translate({x:g} {y:g}) '
        f'scale({scale:g})">'
        f'<title>{escape(str(name))}</title>'
        f'{content}'
        f'</g>'
    )


def get_icon(name, x=0, y=0, size=24):
    """Convenience alias for render_icon."""
    return render_icon(name, x, y, size)

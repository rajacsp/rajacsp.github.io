AUTHOR = 'Raja CSP Raman'
SITENAME = 'RajaCSP'
SITETITLE = 'RajaCSP'
SITEURL = ""
PATH = "content"
TIMEZONE = 'America/Moncton'
DEFAULT_LANG = 'en'
# Switch themes by changing this one line: 'theme' or 'theme-james'
THEME = 'theme-james'

# theme-james settings (ignored by the default theme)
SITE_TAGLINE = 'GenAI, LLMs, SpaceTech, FinTech & Python notes'
SITE_DESCRIPTION = 'Notes on GenAI, LLMs, machine learning, Python, and tech education.'
BRAND_MARK = 'CSP'
if THEME == 'theme-james':
    DIRECT_TEMPLATES = ['index', 'categories', 'tags', 'archives', 'search']
    THEME_STATIC_DIR = 'theme'

import re


def wrap_tables(html):
    """Wrap each <table> in a scroll container so tables keep full width."""
    html = re.sub(r'<table\b', '<div class="table-scroll"><table', html)
    return html.replace('</table>', '</table></div>')

JINJA_FILTERS = {'wrap_tables': wrap_tables}

# Disable URL hash fragments in article links
DISABLE_URL_HASH = True

# Copyright
COPYRIGHT_YEAR = 2026
COPYRIGHT_NAME = 'Raja CSP Raman'

# Dark mode support
THEME_COLOR_AUTO_DETECT_BROWSER_PREFERENCE = True
THEME_COLOR_ENABLE_USER_OVERRIDE = True

# Syntax highlighting
PYGMENTS_STYLE = 'github'  # Light mode
PYGMENTS_STYLE_DARK = 'native'  # Dark mode

# Static files
STATIC_PATHS = ['images', 'image']
SITELOGO = '/images/csp.jpeg'

# Feed generation is usually not desired when developing
FEED_ALL_ATOM = None
CATEGORY_FEED_ATOM = None
TRANSLATION_FEED_ATOM = None
AUTHOR_FEED_ATOM = None
AUTHOR_FEED_RSS = None

# Pages
DISPLAY_PAGES_ON_MENU = True

# Menu links (rendered in the left sidebar, not the top nav)
MAIN_MENU = False
MENUITEMS = (
    ('Archives', '/archives.html'),
    ('Categories', '/categories.html'),
)

# Social widget
SOCIAL = (
    ("github", "https://github.com/rajacsp"),
    ("linkedin", "https://www.linkedin.com/in/raja-csp-raman/"),
    ("substack", "https://articlevil.substack.com/"),
    ("python", "https://rajacsp.github.io/mlnotes/"),
)

DEFAULT_PAGINATION = 10

# Uncomment following line if you want document-relative URLs when developing
# RELATIVE_URLS = True

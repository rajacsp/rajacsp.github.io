AUTHOR = 'Raja CSP Raman'
SITENAME = 'RajaCSP'
SITETITLE = 'RajaCSP'
SITEURL = ""
PATH = "content"
TIMEZONE = 'America/Moncton'
DEFAULT_LANG = 'en'
# Switch themes by changing this one line: 'theme', 'theme-james' or 'theme-jumanji'
THEME = 'theme-jumanji'

# theme-james settings (ignored by the default theme)
SITE_TAGLINE = 'GenAI, LLMs, SpaceTech, FinTech & Python notes'
SITE_DESCRIPTION = 'Notes on GenAI, LLMs, machine learning, Python, and tech education.'
BRAND_MARK = 'CSP'
if THEME in ('theme-james', 'theme-jumanji'):
    DIRECT_TEMPLATES = ['index', 'categories', 'tags', 'archives', 'archives-advanced', 'search']
    THEME_STATIC_DIR = 'theme'

import re


def wrap_tables(html):
    """Wrap each <table> in a scroll container so tables keep full width."""
    html = re.sub(r'<table\b', '<div class="table-scroll"><table', html)
    return html.replace('</table>', '</table></div>')

import html as _html
_STOPWORDS = set("""
a about above after again against all also am an and any are aren't as at be because been before being below
between both but by can can't cannot could couldn't did didn't do does doesn't doing don't down during each even
few for from further get gets had hadn't has hasn't have haven't having he he'd he'll he's her here here's hers
herself him himself his how how's i i'd i'll i'm i've if in into is isn't it it's its itself just let's like
make makes many may me more most much must mustn't my myself new no nor not now of off on once one only or other
ought our ours ourselves out over own per same shan't she she'd she'll she's should shouldn't so some still such
than that that's the their theirs them themselves then there there's these they they'd they'll they're they've
this those through to too under until up use used uses using very was wasn't we we'd we'll we're we've were
weren't what what's when when's where where's which while who who's whom why why's will with won't would
wouldn't you you'd you'll you're you've your yours yourself yourselves via vs etc ie eg every takes take way
without within across whether either neither however instead rather already always never often really
""".split())

def top_words(articles, n=10):
    """Most frequent words across article bodies, split by calendar quarter of the post date.

    Code blocks, tags, URLs and common English stopwords are ignored. A plural is
    merged into its singular when the singular also appears (models -> model).
    """
    counts = {}
    for a in articles:
        text = re.sub(r'(?is)<(pre|code|script|style)\b.*?</\1>', ' ', a.content)
        text = re.sub(r'(?s)<[^>]+>', ' ', text)
        text = _html.unescape(text).replace('\u2019', "'").lower()
        text = re.sub(r'https?://\S+', ' ', text)
        quarter = (a.date.month - 1) // 3
        for w in re.findall(r"[a-z]+(?:'[a-z]+)?", text):
            if w.endswith("'s"):
                w = w[:-2]
            if len(w) < 3 or w in _STOPWORDS:
                continue
            counts.setdefault(w, [0, 0, 0, 0])[quarter] += 1
    for w in list(counts):
        if w.endswith('s') and not w.endswith('ss') and len(w) > 3 and w[:-1] in counts:
            single = counts[w[:-1]]
            for i, v in enumerate(counts.pop(w)):
                single[i] += v
    ranked = sorted(counts.items(), key=lambda kv: (-sum(kv[1]), kv[0]))[:n]
    return [{'word': w, 'total': sum(q), 'q': q} for w, q in ranked]

JINJA_FILTERS = {'wrap_tables': wrap_tables, 'top_words': top_words}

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

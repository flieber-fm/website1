"""Navigation and footer shared by every page (Option 2 brief, sections 3 and 4).

Navigation (positioning rebuild, Nov 28): Product (menu: All features with the four modules nested under it, then Prompt ideas, Integrations, MCP and AI agents and
Security & data) · Solutions (menu: the pages by type of business) · How it works · Pricing · Who we are · /agents, then Log in · Talk to a specialist.
One call to action (Fabricio, Nov 28): no free trial, no second button.
build-content.py writes these into every page listed in PAGE_FILES.
"""
import html
import re

import site_content as C
import work_content as W


def esc(text: str) -> str:
    return html.escape(text, quote=False).replace("'", "’")


PAGE_FILES = {  # file: (path prefix to the site root, current nav item)
    # "index.html" is V16 on the positioning branch; it carries its own nav and footer (build-positioning-v16.py)
    "features/index.html": ("../", "product"),
    "pricing/index.html": ("../", "services"),
    "managed-systems/index.html": ("../", "services"),
    "managed-planning/index.html": ("../", "services"),
    "managed-operations/index.html": ("../", "services"),
    "how-it-works/index.html": ("../", "how"),
    "security/index.html": ("../", "product"),
    "contact/index.html": ("../", None),
    "agents/index.html": ("../", "agents"),
}
for _m in C.MODULES:
    PAGE_FILES[f"product/{_m['slug']}/index.html"] = ("../../", "product")
for _s in C.SOLUTIONS:
    PAGE_FILES[f"{_s['slug']}/index.html"] = ("../", "solutions")
PAGE_FILES[f"{C.BYC['slug']}/index.html"] = ("../", "solutions")
PAGE_FILES[f"{C.MCP_PAGE['slug']}/index.html"] = ("../", "product")
PAGE_FILES[f"{C.BWA['slug']}/index.html"] = ("../", "solutions")
PAGE_FILES["integrations/index.html"] = ("../", "product")
for _x in C.INTEGRATIONS:
    PAGE_FILES[f"integrations/{_x['slug']}/index.html"] = ("../../", "product")
for _u in C.USE_CASES:  # not in any menu (brief 7)
    PAGE_FILES[f"use-cases/{_u['slug']}/index.html"] = ("../../", None)
PAGE_FILES[f"{C.MS['slug']}/index.html"] = ("../", "services")
PAGE_FILES[f"{C.WHO['slug']}/index.html"] = ("../", "who")
PAGE_FILES[f"{C.DEVREF['slug']}/index.html"] = ("../../", "product")
PAGE_FILES[f"{W.PAGE['slug']}/index.html"] = ("../", "product")

CHEVRON = ('<svg width="10" height="10" viewBox="0 0 10 10" fill="none" aria-hidden="true">'
           '<path d="M2 3.5l3 3 3-3" stroke="currentColor" stroke-width="1.5"/></svg>')


def drop_html(key: str, label: str, cur, items: str) -> str:
    current = " is-current" if cur == key else ""
    return f"""<div class="nav-drop{current}">
          <button class="nav-drop-btn" type="button" aria-expanded="false" aria-controls="nav-{key}">{label} {CHEVRON}</button>
          <div class="nav-menu" id="nav-{key}">
{items}
          </div>
        </div>"""


def nav_html(p: str, cur) -> str:
    def a(href, label, key):
        ac = ' aria-current="page"' if key == cur else ""
        return f'<a href="{href}"{ac}>{label}</a>'
    # "All features" first, the five modules nested under it, then a divider and the other product pages.
    product = f'            <a class="nav-menu-all" href="{p}features/">All features <span aria-hidden="true">→</span></a>\n'
    product += '            <div class="nav-sub">\n'
    product += "\n".join(f'              <a href="{p}product/{m["slug"]}/">{esc(m["name"])}</a>' for m in C.MODULES if m["slug"] != "data-layer")
    product += '\n            </div>\n            <hr class="nav-menu-sep">'
    product += f'\n            <a href="{p}{W.PAGE["slug"]}/">{esc(W.PAGE["name"])}</a>'
    product += f'\n            <a href="{p}integrations/">Integrations</a>'
    product += f'\n            <a href="{p}{C.MCP_PAGE["slug"]}/">{esc(C.MCP_PAGE["name"])}</a>'
    product += f'\n            <a href="{p}security/">Security &amp; data</a>'
    sol = "\n".join(f'            <a href="{p}{x["slug"]}/">{esc(x["name"])}</a>' for x in C.SOLUTIONS)
    # Managed Services (Flieber Website Agent Brief, Dec 2026): overview first, then the foundation and the two add-ons
    svc = (f'            <a class="nav-menu-all" href="{p}managed-services/">Managed Services <span aria-hidden="true">→</span></a>\n'
           '            <div class="nav-sub">\n'
           f'              <a href="{p}managed-systems/">Managed Systems</a>\n'
           f'              <a href="{p}managed-planning/">Managed Planning</a>\n'
           f'              <a href="{p}managed-operations/">Managed Operations</a>\n'
           '            </div>\n            <hr class="nav-menu-sep">\n'
           f'            <a href="{p}pricing/">Pricing</a>')
    agents_cur = ' aria-current="page"' if cur == "agents" else ""
    return f"""  <header class="nav" id="nav">
    <div class="wrap">
      <a class="nav-logo" href="{p or './'}" aria-label="Flieber home">
        <img src="{p}assets/img/flieber-logo.svg" alt="Flieber" width="116" height="20">
      </a>
      <nav class="nav-links" aria-label="Primary">
        {drop_html("services", "Services", cur, svc)}
        {drop_html("product", "Product", cur, product)}
        {drop_html("solutions", "Solutions", cur, sol)}
        {a(p + "how-it-works/", "How it works", "how")}
        {a(p + "who-we-are/", "Who we are", "who")}
        <a class="agents-link" href="{p}agents/"{agents_cur} aria-label="For AI agents"><code>/agents</code></a>
        <a class="menu-only" href="https://app.flieber.com">Log in</a>
        <a class="menu-only" href="{C.DEMO}">Talk to our team</a>
      </nav>
      <div class="nav-cta">
        <a class="nav-login" href="https://app.flieber.com">Log in</a>
        <a class="btn btn-primary btn-sm" href="{C.DEMO}">Talk to our team</a>
        <button class="nav-toggle" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="nav"><span></span></button>
      </div>
    </div>
  </header>"""


def footer_html(p: str, mark: bool) -> str:
    sol = "\n".join(f'            <li><a href="{p}{x["slug"]}/">{esc(x["name"])}</a></li>' for x in C.SOLUTIONS)
    mark_html = ""  # the faded logo watermark looked like a mistake (Fabricio, Nov 28): off on every page
    return f"""  <footer class="footer">
    <div class="wrap">
      <div class="footer-top">
        <div class="footer-brand">
          <img src="{p}assets/img/flieber-logo-light.svg" alt="Flieber" width="132" height="23">
          <p class="tagline">Flieber: where AI meets <em>inventory experts.</em></p>
        </div>
        <div>
          <h2 class="footer-h">Product</h2>
          <ul>
            <li><a href="{p}features/">Features</a></li>
            <li><a href="{p}{W.PAGE["slug"]}/">{esc(W.PAGE["name"])}</a></li>
            <li><a href="{p}integrations/">Integrations</a></li>
            <li><a href="{p}{C.MCP_PAGE["slug"]}/">{esc(C.MCP_PAGE["name"])}</a></li>
            <li><a href="{p}security/">Security &amp; data</a></li>
          </ul>
        </div>
        <div>
          <h2 class="footer-h">Services</h2>
          <ul>
            <li><a href="{p}managed-services/">Managed Services</a></li>
            <li><a href="{p}managed-systems/">Managed Systems</a></li>
            <li><a href="{p}managed-planning/">Managed Planning</a></li>
            <li><a href="{p}managed-operations/">Managed Operations</a></li>
            <li><a href="{p}how-it-works/">How it works</a></li>
            <li><a href="{p}pricing/">Pricing</a></li>
          </ul>
        </div>
        <div>
          <h2 class="footer-h">Solutions</h2>
          <ul>
{sol}
          </ul>
        </div>
        <div>
          <h2 class="footer-h">For agents</h2>
          <ul>
            <li><a href="{p}agents/"><code>/agents</code></a></li>
            <li><a href="{p}llms.txt"><code>/llms.txt</code></a></li>
            <li><a href="{p}capabilities.json"><code>/capabilities.json</code></a></li>
            <li><a href="{p}mcp/">Install in your AI tool</a></li>
            <li><a href="{p}developers/cli/">Developer reference</a></li>
          </ul>
        </div>
        <div>
          <h2 class="footer-h">Company</h2>
          <ul>
            <li><a href="{p}who-we-are/">Who we are</a></li>
            <li><a href="https://help.flieber.com">Help center</a></li>
            <li><a href="https://www.flieber.com/blog">Blog</a></li>
            <li><a href="{p}contact/">Contact</a></li>
            <li><a href="{C.PRIVACY}">Privacy</a></li>
            <li><a href="{C.SERVICE}">Service agreement</a></li>
          </ul>
        </div>
      </div>{mark_html}
      <div class="footer-bottom">
        <span>169 Madison Avenue, New York, NY 10016</span>
        <span>© <span id="year">2026</span> Flieber</span>
      </div>
    </div>
  </footer>"""


# Review banner: tells the Option 2 preview apart from the other options open in the browser. Remove before launch.
REVIEW_BAR = ('  <div class="review-bar" role="note">Review build · <b>Positioning</b> · '
              'positioning rebuild · work in progress</div>\n')


def apply(root) -> None:
    for rel, (p, cur) in PAGE_FILES.items():
        f = root / rel
        if not f.exists():  # pages created later in the pipeline (build-managed.py) get their chrome there
            continue
        s = f.read_text(encoding="utf-8")
        s = re.sub(r'  <div class="review-bar".*?</div>\n', "", s, count=1, flags=re.S)
        s = re.sub(r'  <header class="nav" id="nav">.*?</header>', lambda m: REVIEW_BAR + nav_html(p, cur), s, count=1, flags=re.S)
        mark = 'class="footer-mark"' in s
        s = re.sub(r'  <footer class="footer">.*?</footer>', lambda m: footer_html(p, mark), s, count=1, flags=re.S)
        f.write_text(s, encoding="utf-8")

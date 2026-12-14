#!/usr/bin/env python3
"""Homepage, /managed-services, /managed-systems, /managed-planning, /managed-operations, /how-it-works and /pricing
from the Flieber Website Agent Brief (December 2026). Content lives in managed_content.py and here.

Pipeline (each step keeps the head, nav and footer of the files written before it):
  python3 scripts/build-content.py && python3 scripts/build-positioning-pages.py && python3 scripts/build-positioning-v16.py \
    && python3 scripts/build-managed.py && python3 scripts/build-agents.py && python3 scripts/build-hubspot.py \
    && python3 scripts/build-home-variants.py
The homepage is written over V16's index.html; V16 itself is frozen in scripts/home-snapshots/.
"""
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import managed_content as M  # noqa: E402
import site_chrome  # noqa: E402

spec = importlib.util.spec_from_file_location("bpp", ROOT / "scripts" / "build-positioning-pages.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

BOOK, ARROW, head, card, faq_html, write = P.BOOK, P.ARROW, P.head, P.card, P.faq_html, P.write
S = M.SERVICES
EXTRA_BANNED = ("Lite", "Core plan", "Full plan", "Talk to a specialist", "dashboard", "visibility", "clerical", "outsourc",
                "free trial", "Free trial", "Book a demo", "—", "alongside")
CHECK = ('<svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">'
         '<path d="M3 8.3l3.2 3.2L13 4.7" stroke="currentColor" stroke-width="1.7"/></svg>')


# ---------- page files ----------

def ensure_page(rel: str) -> None:
    """New pages start from an existing page's head, nav and footer; write() then sets title, description and JSON-LD."""
    f = ROOT / rel
    if f.exists():
        return
    src = (ROOT / "multichannel/index.html").read_text(encoding="utf-8")
    url = "https://www.flieber.com/" + rel.replace("/index.html", "")
    src = src.replace('href="https://www.flieber.com/multichannel"', f'href="{url}"').replace(
        'content="https://www.flieber.com/multichannel"', f'content="{url}"')
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(src, encoding="utf-8")


# ---------- shared components ----------

def btns(p: str, alt=None) -> str:
    alt_html = f'\n            <a class="pv-alt" href="{alt[0]}">{alt[1]}</a>' if alt else ""
    return f'''          <div class="pv-actions">
            <a class="btn btn-primary" href="{BOOK}">{M.CTA} {ARROW}</a>{alt_html}
          </div>'''


def arch(p: str, big=False, current=None) -> str:
    """Foundation and add-ons: Systems is the base, Planning and Operations sit on it at the same level, decisions on top."""
    def box(k, cls):
        x = S[k]
        if k == current:
            cls += " ms-current"
            return (f'<span class="ms-box {cls}" aria-current="page"><span class="ms-tag">You are here</span>'
                    f'<b>{x["name"]}</b><span class="ms-what">{x["short"]}</span></span>')
        return (f'<a class="ms-box {cls}" href="{p}{x["slug"]}/"><span class="ms-tag">{x["tag"]}</span>'
                f'<b>{x["name"]}</b><span class="ms-what">{x["short"]}</span></a>')
    return f'''<div class="ms-arch{' ms-arch-big' if big else ''}" aria-label="How the services fit together">
            <div class="ms-you"><b>You</b><span>make every business decision and approve what moves</span></div>
            <div class="ms-addons">{box("planning", "ms-addon")}{box("operations", "ms-addon")}</div>
            {box("systems", "ms-found")}
            <p class="ms-arch-note">Start with Managed Systems. Add Planning, Operations or both as your needs evolve.</p>
          </div>'''


def hero(kicker, h1, hid, lead, p, alt=None, visual="", badge="") -> str:
    badge_html = f'<span class="ms-badge">{badge}</span>' if badge else ""
    right = f"\n        <div class=\"ms-hero-visual\">\n          {visual}\n        </div>" if visual else ""
    grid = " pv-hero-grid" if visual else ""
    return f'''
    <section class="page-head pv-phead ms-hero" aria-labelledby="{hid}">
      <div class="wrap{grid}">
        <div>
          <span class="kicker">{kicker}</span>{badge_html}
          <h1 class="h1" id="{hid}">{h1}</h1>
          <p class="lead">{lead}</p>
{btns(p, alt)}
        </div>{right}
      </div>
    </section>'''


def section(sid, inner, soft=False, label=None) -> str:
    lab = f' aria-labelledby="{label}"' if label else ""
    return f'''
    <section class="section{' section-soft' if soft else ''}" id="{sid}"{lab}>
      <div class="wrap">
{inner}
      </div>
    </section>'''


def service_cards(p: str) -> str:
    cards = []
    for k in ("systems", "planning", "operations"):
        x = S[k]
        cls = " ms-card-found" if k == "systems" else ""
        cards.append(f'''          <article class="pv-card ms-card{cls}">
            <span class="ms-tag">{x["tag"]}</span>
            <h3>{x["name"]}</h3>
            <p class="ms-card-h">{x["card_h"]}</p>
            <p>{x["card"]}</p>
            <a class="link-arrow" href="{p}{x["slug"]}/">Explore {x["name"]} {ARROW}</a>
          </article>''')
    return '        <div class="pv-3 ms-cards reveal-stagger">\n' + "\n".join(cards) + "\n        </div>"


def fit_groups(groups) -> str:
    out = []
    for title, items in groups:
        lis = "".join(f"<li>{CHECK}<span>{i}</span></li>" for i in items)
        out.append(f'          <div class="ms-fit-group">\n            <h3>{title}</h3>\n            <ul>{lis}</ul>\n          </div>')
    cols = " ms-fit-3" if len(groups) == 3 else (" ms-fit-2" if len(groups) == 2 else "")
    return f'        <div class="ms-fit{cols} reveal">\n' + "\n".join(out) + "\n        </div>"


def imagine(text) -> str:
    return f'        <p class="ms-imagine reveal">{text}</p>'


def cards_grid(items, cols=3, side_nums=False) -> str:
    cls = "pv-3" if cols == 3 else "pv-2"
    if side_nums:
        cs = "\n".join(card(t, b, side=f'<span class="pv-num" aria-hidden="true">{i}</span>') for i, (t, b) in enumerate(items, 1))
    else:
        cs = "\n".join(card(t, b) for t, b in items)
    return f'        <div class="{cls} pv-row pv-span2 reveal-stagger">\n{cs}\n        </div>'


def examples(items) -> str:
    cs = "\n".join(f'''          <article class="pv-card ms-example">
            <span class="ms-tag">Illustrative example</span>
            <p>{t}</p>
          </article>''' for t in items)
    return f'        <div class="pv-3 reveal-stagger">\n{cs}\n        </div>'


def outcomes(items, note="") -> str:
    lis = "".join(f"<li>{x}</li>" for x in items)
    n = f'\n        <p class="pv-cite">{note}</p>' if note else ""
    return f'        <ul class="ms-outcomes reveal">{lis}</ul>{n}'


def table(cols, rows, cls="") -> str:
    th = "".join(f'<th scope="col">{c}</th>' for c in cols)
    trs = "\n".join("              <tr>" + "".join((f'<th scope="row">{c}</th>' if i == 0 else f"<td>{c}</td>") for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'''        <div class="ms-table-wrap reveal">
          <table class="ms-table{cls}">
            <thead><tr>{th}</tr></thead>
            <tbody>
{trs}
            </tbody>
          </table>
        </div>'''


def faq_block(items, soft=True, h2="Asked often") -> str:
    return section("faq", f'''{head("Questions", h2, "faq-title")}
        <div class="faq reveal">
{faq_html(items)}
        </div>''', soft=soft, label="faq-title")


def final(h2, body, p) -> str:
    return f'''
    <section class="section pv-final" id="talk-to-our-team" aria-labelledby="final-title">
      <div class="wrap">
        <span class="kicker">Next step</span>
        <h2 class="h2" id="final-title">{h2}</h2>
        <p class="lead ms-final-lead">{body}</p>
        <div class="pv-actions">
          <a class="btn btn-primary" href="{BOOK}">{M.CTA} {ARROW}</a>
        </div>
      </div>
    </section>'''


def related(p, keys, title="Explore the other services") -> str:
    cs = "\n".join(f'''          <a class="pv-card pv-link ms-rel" href="{p}{S[k]["slug"]}/"><span class="ms-tag">{S[k]["tag"]}</span><h3>{S[k]["name"]} {ARROW}</h3><p>{S[k]["card_h"]}</p></a>''' for k in keys)
    cs += f'''\n          <a class="pv-card pv-link ms-rel" href="{p}managed-services/"><span class="ms-tag">Overview</span><h3>How the services fit together {ARROW}</h3><p>One foundation, two optional add-ons</p></a>'''
    return section("services", f'''{head("Managed Services", title, "rel-title")}
        <div class="pv-3 reveal-stagger">
{cs}
        </div>''', label="rel-title")


# ---------- homepage ----------

def home_main() -> str:
    p = ""
    t = (ROOT / "index.html").read_text(encoding="utf-8")
    logos = re.search(r'    <section class="logos-band".*?</section>', t, re.S)
    quotes = re.search(r'    <section class="section pv-voices" id="customer-quotes".*?</section>', t, re.S)
    logos = ("\n" + logos.group(0)) if logos else ""
    quotes = ("\n" + quotes.group(0)) if quotes else ""
    decisions = ["Advertising", "Promotions", "Procurement", "Cash flow", "Growth and new channels", "Returns"]
    chips = "".join(f"<li>{d}</li>" for d in decisions)
    complexity = [
        "Important information is scattered across tools and spreadsheets.",
        "Your team knows how things work, but that knowledge isn’t captured in your systems.",
        "A purchasing decision takes hours of preparation and too much second-guessing.",
        "You know some tasks should be automated, but never find the time to make it happen.",
        "You need capabilities that are hard to afford or hire for internally.",
        "Everything seems to depend on you or a few key people.",
    ]
    clist = "".join(f"<li>{CHECK}<span>{c}</span></li>" for c in complexity)
    steps = [("Tell us how you operate", "Tell us how your business runs and where the work is harder than it should be."),
             ("We tailor your system", "We connect your data and tailor your planning system to how your business runs."),
             ("Choose your support", "Use the system with your own team, or add planning and operational support."),
             ("Keep improving", "We keep refining the system and the agreed services as your business evolves.")]
    steps_html = "\n".join(card(a, b, side=f'<span class="pv-num" aria-hidden="true">{i}</span>') for i, (a, b) in enumerate(steps, 1))
    know = [("A shared foundation", "Data infrastructure, inventory logic, reusable methods and experience from retail use cases, so you don’t solve every challenge from scratch."),
            ("AI that tailors and improves", "AI helps us tailor your system and keep improving it, and helps monitor, analyze and carry out configured tasks within boundaries you approve."),
            ("Specialists who validate", "Planning and operations specialists decide what needs to be done, validate the results and handle the exceptions that matter.")]
    return f'''  <main id="main">
{hero(M.CATEGORY, M.PROMISE, "hero-title",
      "A tailored inventory planning system, powered by AI and supported by specialists. Add expert planning and operational support when you need it, without having to build the technology or the entire team yourself.",
      p, alt=("managed-services/", "Explore our services"), visual=arch(p))}
{logos}
{section("why-now", f"""{head("Why it matters", "Retail moves fast. Inventory doesn’t", "why-title")}
        <div class="ms-why reveal">
          <div>
            <p class="ms-why-lead">Retail is fundamentally an inventory business. What you advertise, what you put on promotion, how much you buy and how you manage cash all depend on the products you have and the products you’ll need.</p>
            <p>At the same time, almost everything around inventory has become digital. Sales, advertising, payments and customer interactions can move instantly. Inventory can’t: it still has to be made, bought, shipped, stored and replenished.</p>
            <p>Managing that gap shouldn’t mean more spreadsheets, more disconnected tools and more pressure on your team. Flieber brings your data, business context, technology and expertise together, so you can make better-informed decisions without carrying all the work behind them yourself.</p>
          </div>
          <div class="ms-hub" aria-label="Decisions that depend on inventory">
            <span class="ms-hub-core">Inventory</span>
            <ul>{chips}</ul>
          </div>
        </div>""", soft=True, label="why-title")}
{section("what-we-do", f"""{head("Managed Services", "Get the capabilities your business needs", "svc-title", "Three services, one foundation. Managed Systems is where every customer starts; Planning and Operations are independent add-ons, so you choose only the support you need.")}
{service_cards(p)}
        <p class="pv-cite">Start with Managed Systems. Add Planning, Operations or both as your needs evolve. <a href="managed-services/">How the services fit together</a></p>""", label="svc-title")}
{section("complexity", f"""{head("You’re not alone", "You shouldn’t have to carry all the complexity", "cx-title", "You probably recognize some of these situations. They aren’t a sign that anyone is doing a bad job; they come from running a complex business with fragmented tools and limited resources.")}
        <ul class="ms-checks ms-checks-2 reveal">{clist}</ul>
        <p class="ms-bridge reveal">Flieber helps close the gap between the capabilities your business needs and the resources you have to build them.</p>""", soft=True, label="cx-title")}
{section("knowledge", f"""{head("How it works", "A system built for you. Knowledge built together", "kn-title", "Your business is unique, but you shouldn’t have to solve every inventory challenge from scratch. Your system is designed around your business and benefits from improvements developed across the platform, without sharing other customers’ confidential data.")}
{cards_grid(know)}
        <p class="pv-cite"><a href="how-it-works/">How Flieber works</a></p>""", label="kn-title")}
{quotes}
{section("how-flieber-gets-you-there", f"""{head("Getting started", "Start where you need help most", "start-title")}
        <div class="pv-2 pv-row pv-span2 ms-steps reveal-stagger">
{steps_html}
        </div>
        <p class="pv-cite">Scope, priorities and timelines are agreed together, based on your business and your data.</p>""", soft=True, label="start-title")}
{section("beyond", f"""{head("Where we’re headed", "Beyond inventory planning", "beyond-title", "Inventory sits at the center of retail. Better inventory intelligence can help connect decisions across the rest of the business, from marketing and promotions to cash flow and financial planning. Our ambition is to build the intelligence behind those connected decisions, starting with inventory.")}""", label="beyond-title")}
{faq_block([M.FAQ[i] for i in (0, 1, 5, 6, 9)])}
{final("Focus on the decisions that matter. We’ll help with the work behind them", "Tell us what is making inventory planning harder than it should be. We’ll explore what your business needs and which combination of services makes sense for you.", p)}
  </main>'''


# ---------- /managed-services ----------

def overview_main() -> str:
    p = "../"
    cfg = table(["Configuration", "Your planning system", "Planning work", "Operational execution"], M.CONFIGS)
    nav_rows = "\n".join(f'''          <a class="ms-nav-row" href="{p}{S[k]["slug"]}/"><span>{c}</span><b>{label} {ARROW}</b></a>''' for c, k, label in M.FIT_NAV)
    return f'''  <main id="main">
{hero("Managed Services", "The inventory planning capabilities you need, in the way you need them", "ms-title",
      "A tailored system is the foundation. Add expert planning or operational support, or both, wherever your team needs more capability. You stay in control of the decisions.",
      p, alt=("#fit", "Find the right services"), visual=arch(p))}
{section("services", f"""{head("Three services. One foundation", "Start with your system. Add what you need", "cfg-title", "Managed Systems is required for every Managed Services customer. Managed Planning and Managed Operations are independent: you can add either one without the other. In every configuration, business decisions stay with you.")}
{service_cards(p)}
{cfg}
        <p class="pv-cite">A team with an excellent planner can add Operations without Planning. A team with strong procurement can add Planning without Operations. You can keep any part of the work in-house.</p>""", soft=True, label="cfg-title")}
{section("fit", f"""{head("Where do you need the most help?", "Find the right starting point", "fit-title", "Many teams recognize themselves in more than one row. That’s fine: the services combine.")}
        <div class="ms-nav reveal">
          <div class="ms-nav-head"><span>If your biggest challenge is…</span><span>Explore</span></div>
{nav_rows}
        </div>""", label="fit-title")}
{section("how-we-work", f"""{head("How we work together", "A relationship that keeps improving", "life-title", "Not a fixed number of hours. A system and services that keep getting better as we learn your business.")}
{cards_grid(M.LIFECYCLE, side_nums=True)}
        <p class="pv-cite">Scope, timing, service cadence and approval rules are agreed with you. Major new developments may need separate scoping.</p>""", soft=True, label="life-title")}
{section("different", f"""{head("What makes Flieber different", "More than software. More than a service", "diff-title")}
{cards_grid(M.DIFFERENT, cols=2)}
        <p class="pv-cite"><a href="{p}how-it-works/">How Flieber works</a></p>""", label="diff-title")}
{faq_block(M.FAQ)}
{final("Let’s talk about your business", "Tell us where the work is getting harder than it should be. We’ll help you find the combination of services that fits.", p)}
  </main>'''


# ---------- service pages ----------

def svc_page(k, kicker_note, h1, lead, fit, imagine_text, what_lead, what, extra_sections, ex, outs, out_note, final_h2, final_body, others):
    p = "../"
    x = S[k]
    return f'''  <main id="main">
{hero(x["name"], h1, "svc-title", lead, p, alt=("#for-you", "Is this for you?"), badge=x["tag"] + (" · " + kicker_note if kicker_note else ""), visual=arch(p, current=k))}
{section("for-you", f"""{head("This is for you if…", "You’ll probably recognize some of these", "fit-title")}
{fit_groups(fit)}
{imagine(imagine_text)}""", soft=True, label="fit-title")}
{section("what-we-do", f"""{head("What we do", what_lead, "what-title")}
{cards_grid(what)}
        <p class="pv-cite">Each service is scoped with you. Specific integrations, features and automations depend on your systems, your data and what we agree.</p>""", label="what-title")}
{extra_sections}
{section("examples", f"""{head("Examples", "What this can look like", "ex-title", "Illustrative scenarios, not customer case studies.")}
{examples(ex)}""", label="ex-title")}
{section("outcomes", f"""{head("What to expect", "What changes for you", "out-title")}
{outcomes(outs, out_note)}""", soft=True, label="out-title")}
{related(p, others)}
{faq_block([M.FAQ[i] for i in (0, 1, 2, 5, 9)])}
{final(final_h2, final_body, p)}
  </main>'''


def systems_main() -> str:
    p = "../"
    fit = [("Fragmented systems and knowledge", [
                "Your data and processes are scattered across spreadsheets, software and disconnected systems.",
                "Critical business knowledge lives in people’s heads rather than in your systems, and leaves when they do.",
                "Your business has outgrown your tools, but no existing software fits how you operate.",
                "You want technology to adapt to your business, not your business to the limits of your software."]),
           ("Daily workload and decision stress", [
                "Your team spends too much time gathering, reconciling and checking information before it can use it.",
                "You’re buried in repetitive tasks you know could be automated, but never find the time to automate them.",
                "You don’t have a clear, reliable picture of your business when you need to make decisions.",
                "Making decisions feels more burdensome, stressful and time-consuming than it should."]),
           ("The budget and expertise gap", [
                "You want a system tailored to your business but don’t have the budget or technical resources to build, maintain and improve it internally.",
                "You suspect there are better ways to manage your inventory, but don’t know what they are or how to put them in place.",
                "You want the collective experience, proven methods and lessons learned by other retail brands instead of figuring everything out alone."])]
    what = [("Connect your data", "Sales, inventory, product, purchasing and supply chain information from the systems you already use, depending on available integrations and data quality."),
            ("Capture your business context", "Product relationships, constraints, supplier rules, lead times and planning policies, turned from tribal knowledge into explicit, reviewable system behavior."),
            ("Tailor the planning logic", "Forecasting, inventory and replenishment logic configured or developed for your business, on shared foundations validated across retail use cases."),
            ("Workflows and views you need", "Information that’s easier to reach, the right exceptions surfaced at the right time and unnecessary manual steps removed."),
            ("Automate repetitive work", "Rules, workflows and AI agents where they fit and are supported, with defined permissions and review points."),
            ("Keep the system evolving", "Integrations maintained, reliability monitored and logic refined as your business changes, within the agreed scope.")]
    three = [("A shared data and planning foundation", "So you don’t have to build every piece of your system from scratch."),
             ("Collective retail knowledge", "So you benefit from lessons learned well beyond your own business."),
             ("Specialists who know the work", "So your system is built around the problems that actually matter.")]
    build_rows = [
        ("Development investment", "Fund your own development and integrations", "Build on a shared technology foundation and reusable solutions"),
        ("Business knowledge", "Rely on what your team can discover and validate", "Benefit from broader planning expertise and reusable methods"),
        ("Ongoing maintenance", "Maintain integrations, code, workflows and business logic", "Maintenance and improvement included within your service scope"),
        ("Innovation", "Discover and prioritize every improvement yourself", "Benefit from patterns and improvements found across the platform"),
        ("Fit", "A strong option if you have the budget, expertise and capacity", "Tailored to your business without assembling that whole capability yourself")]
    extra = section("more-than-a-tool", f"""{head("More than a customized tool", "You could build your own tools with AI. Here’s what that leaves out", "mt-title", "Writing code is only one part of a reliable planning system. You still need to connect and maintain your data, decide the right business logic, test how it behaves in real conditions and know what to improve over time.")}
{cards_grid(three)}
        <p class="ms-bridge reveal">Your own system. The benefit of collective knowledge. Without the cost of building everything yourself.</p>""", soft=True, label="mt-title") + section("build-or-buy", f"""{head("Build internally or work with Flieber?", "An honest comparison", "bb-title", "Building internally can be the right choice. It depends on your budget, expertise, complexity and what else your team could be doing.")}
{table(["", "Building internally", "Managed Systems"], build_rows, " ms-table-compare")}""", label="bb-title") + section("scope", f"""{head("Scope", "Managed Systems on its own, or with more support", "scope-title", "Managed Systems is enough if you want your team to keep doing the planning and execution. If you also want someone to produce and improve the forecasts, analyze inventory and prepare recommendations, add Managed Planning. If you need help carrying out approved actions, add Managed Operations. Neither add-on is required.")}""", soft=True, label="scope-title")
    ex = ["A multichannel brand needs to know which inventory is available to which channel, including shared stock and transfers. We connect the data and configure the rules.",
          "A brand relies on one experienced employee to explain when to reorder, which constraints apply and which exceptions matter. We capture those rules in the system.",
          "A growing business reconciles spreadsheets before every purchase meeting. The system brings that information together and removes most of the preparation."]
    outs = ["More clarity", "Less manual work", "Less dependence on knowledge trapped in spreadsheets or people’s heads",
            "The data you need, when you need it", "A system that evolves as you grow"]
    return svc_page("systems", "Required for every Managed Services customer", "Your business. Your own inventory planning system",
                    "A system built around the way you operate, continuously improved by specialists and AI and enriched by the collective experience of other brands, without the cost and complexity of building and maintaining it yourself.",
                    fit, "Imagine a system that understands how your business operates, brings everything together and keeps evolving with you.",
                    "We build, maintain and continuously improve your planning system", what, extra, ex, outs,
                    "Intended benefits, not guaranteed savings or performance.",
                    "Stop working around the limitations of your tools",
                    "Tell us how your business operates and what you wish your planning system could do.", ["planning", "operations"])


def planning_main() -> str:
    fit = [("Uncertainty and pressure", [
                "You’re constantly reacting to inventory problems instead of anticipating them.",
                "You struggle to trust your forecasts or replenishment recommendations.",
                "You keep second-guessing your purchasing decisions.",
                "You feel stuck choosing between the risk of running out and the risk of tying up too much cash.",
                "You carry the pressure of consequential decisions without feeling informed enough."]),
           ("Capacity and expertise", [
                "You don’t have the time or expertise to judge whether your forecasting models are right, or to keep improving them.",
                "Your team spends more time preparing information than analyzing it.",
                "You see the value of an experienced planning team but don’t have the budget for one, or can’t find the right people even with it.",
                "You already have a planning team, but need more expertise, analytical capacity or a more systematic process to keep up."])]
    what = [("Produce and review demand forecasts", "Built from your data, seasonality, business context and the assumptions you share, subject to the information available."),
            ("Measure forecast quality", "Accuracy and bias tracked at the right horizons and levels of detail, knowing no forecasting method is perfect."),
            ("Keep improving the method", "Models compared, errors investigated and systematic issues fixed, with approaches adjusted when the evidence supports it."),
            ("Assess inventory positions and risks", "Potential stockouts, excess stock, coming supply constraints and exceptions that need your attention."),
            ("Prepare replenishment and transfer recommendations", "Quantities, timing and locations, weighed against supplier, lead-time and working-capital constraints."),
            ("Help you weigh trade-offs", "Scenarios with their assumptions, risks and alternatives explained, so you decide with the full picture.")]
    extra = section("capability", f"""{head("A forecast is not a planning capability", "Getting a forecast is easy. Trusting it is the hard part", "cap-title")}
        <div class="ms-prose reveal">
          <p>Knowing whether it’s the right forecast, where it’s unreliable, whether another model would do better and how it should inform the next decision is much harder.</p>
          <p>Managed Planning isn’t someone sending you a spreadsheet every month. It’s an ongoing effort to make your planning more reliable, relevant and useful, with specialists and AI finding issues, testing alternatives and improving the methods behind every recommendation. Your Flieber specialists set the planning rhythm with you: reviews, exception monitoring and recommendations on the cadence your business needs.</p>
          <p>Whether you’re missing a planner entirely or adding to a strong team, we scope the work to fit. What you gain is the capability, not just someone else doing the work.</p>
        </div>""", soft=True, label="cap-title") + section("control", f"""{head("You stay in control", "We prepare. You decide", "ctl-title", "Flieber prepares and improves the analysis, flags the risks and recommends actions. You keep authority over purchase quantities, budgets, promotions, key planning assumptions and inventory commitments. You see the reasoning behind every recommendation and can challenge it, change it or approve it. Your team carries out the plan, unless you add Managed Operations, in which case Flieber acts within the authorization you set.")}""", label="ctl-title")
    ex = ["A founder needs to approve a purchase order but isn’t sure whether recent sales are lasting demand or a temporary spike. We analyze the evidence and prepare options.",
          "A brand is growing faster than its planning team can keep up with. We add capacity with model evaluation, exception analysis and replenishment recommendations.",
          "A team has a forecast but doesn’t know where it’s consistently biased. We measure the errors and test improvements."]
    outs = ["Less second-guessing", "Risks seen earlier", "More time for judgment, less for preparation",
            "A systematic way to improve forecast and planning quality", "Confidence that important decisions were looked at from every angle"]
    return svc_page("planning", "Requires Managed Systems", "Make inventory decisions with more confidence",
                    "Get the expertise of an experienced planning team, supported by AI, without having to build that capability internally. We do the forecasting, analysis and continuous improvement behind your decisions. You decide.",
                    fit, "Imagine starting your day knowing what needs your attention, understanding your options and feeling confident about the decisions you’re about to make.",
                    "We take on the analytical work behind your decisions, and keep improving it", what, extra, ex, outs,
                    "No forecast is perfect: we don’t promise zero stockouts, fixed savings or decisions made outside the scope you approve.",
                    "You shouldn’t have to make important decisions without the support you need",
                    "Tell us what makes your planning hard today, and we’ll show you what Managed Planning would take on.", ["systems", "operations"])


def operations_main() -> str:
    fit = [("Too much to chase", [
                "Your days are consumed by purchase orders, supplier messages and shipment follow-ups.",
                "You’re constantly chasing people for information and status updates.",
                "Your processes run on emails, spreadsheets and manual coordination.",
                "Important tasks fall through the cracks when your team gets busy.",
                "Nothing moves forward unless you personally follow up."]),
           ("Growth and capacity", [
                "You spend too much time firefighting and too little growing the business.",
                "Growing seems to mean hiring more people and adding more complexity.",
                "You need dependable operational capacity, but have a limited hiring budget, struggle to find experienced people or lack the volume to justify a full-time specialist for every task.",
                "It’s hard to disconnect because something always needs your attention."])]
    what = [("Purchase order coordination", "Authorized orders prepared or issued, confirmations followed up and agreed milestones tracked."),
            ("Supplier communication", "Follow-ups with suppliers on production progress, lead times, readiness dates and missing information."),
            ("Freight and shipment coordination", "Bookings coordinated with suppliers and logistics providers where agreed, and delays followed up."),
            ("Tracking and status updates", "Order and shipment information kept current, so you no longer gather updates by hand."),
            ("Exception management", "Issues identified, material deviations escalated and resolution coordinated within the agreed scope."),
            ("Workflow automation", "Routine messages, status checks, reminders and escalations automated where supported and authorized.")]
    extra = section("action", f"""{head("Decisions only count when they happen", "A good decision is only the beginning", "act-title")}
        <div class="ms-prose reveal">
          <p>Someone has to prepare the order, coordinate with suppliers, monitor progress, follow up when something changes and make sure exceptions reach the right person. Managed Operations takes that day-to-day coordination off your plate, so you can focus on the decisions that need you.</p>
        </div>""", soft=True, label="act-title") + section("control", f"""{head("Stay in control", "Without managing every detail", "ctl-title", "You set the decisions, approval thresholds and scope of work. Flieber coordinates and carries out authorized actions, keeps progress in view and escalates exceptions or material changes that need your approval. A routine follow-up can be automated within agreed limits; a new spending commitment or material change outside them needs your authorization. Flieber is not your carrier, forwarder, customs broker or supplier, and we can’t promise third parties will always perform as expected.")}""", label="ctl-title")
    ex = ["Your team approves a replenishment plan. We coordinate the authorized purchase orders, supplier confirmations and follow-up tasks.",
          "A supplier changes its expected readiness date. We capture the change, update the plan’s information and bring the exception to the right person.",
          "A shipment milestone is missed. We follow up with the right party and coordinate the next step, escalating decisions when needed."]
    outs = ["Less chasing", "Progress you can see without asking", "More consistent follow-through",
            "More time for growth and strategic work", "Less dependence on one person remembering every open task"]
    return svc_page("operations", "Requires Managed Systems", "Get things done without having to chase everything yourself",
                    "We coordinate and carry out the agreed operational work behind your approved inventory decisions, supported by specialists and AI. You stay informed and in control without following up on every task yourself.",
                    fit, "Imagine knowing your approved decisions are being put into action, progress is monitored and exceptions reach you without chasing every update yourself.",
                    "We coordinate the operational work behind your approved decisions", what, extra, ex, outs, "",
                    "Your business shouldn’t depend on you following up on everything",
                    "Tell us where operations take the most of your time, and we’ll show you what Managed Operations would take on.", ["systems", "planning"])


# ---------- /how-it-works ----------

def how_main() -> str:
    p = "../"
    layers = f'''<div class="ms-layers" aria-label="How a Flieber system is built">
            <div class="ms-layer ms-layer-you"><b>Your decisions and approvals</b><span>Nothing consequential moves without them</span></div>
            <div class="ms-layer ms-layer-work"><b>AI agents and specialists</b><span>Analysis, recommendations and authorized actions</span></div>
            <div class="ms-layer ms-layer-sys"><b>Your tailored planning system</b></div>
            <div class="ms-layer-base"><span>Planning logic</span><span>Business context</span><span>Connected data</span></div>
          </div>'''
    agent_items = ["Monitoring inventory positions, forecast quality and exceptions",
                   "Investigating changes and surfacing potential risks with the context behind them",
                   "Preparing scenarios, forecasts and recommendations for review",
                   "Automating routine messages, status checks and follow-ups within defined rules",
                   "Carrying out approved or pre-authorized actions, and escalating anything outside that scope"]
    ag = "".join(f"<li>{CHECK}<span>{i}</span></li>" for i in agent_items)
    return f'''  <main id="main">
{hero("How it works", "What makes a tailored planning system possible", "how-title",
      "Connected data, business context, AI and specialists, working together so your system fits your business and keeps getting better. Here’s what each part does for you.",
      p, alt=("#data", "See how it fits together"), visual=layers)}
{section("data", f"""{head("Reliable data infrastructure", "AI is only as good as what it works with", "d-title", "Retail data is spread across sales channels, warehouses, products, suppliers and other systems. Flieber’s shared foundation connects and organizes the information that matters, so analysis, workflows and agents start from something reliable. <a href='{p}integrations/'>What Flieber connects to</a>.")}""", soft=True, label="d-title")}
{section("context", f"""{head("Business context and planning intelligence", "Data alone doesn’t explain how your business runs", "c-title", "Planning depends on relationships, constraints, policies and assumptions: which products share components, how stock is allocated, which lead times apply, how you prioritize risks and how decisions get approved. Flieber combines your context with shared inventory planning logic, methods and reusable solutions. Patterns that work can benefit other brands; your confidential data and rules are never shared.")}""", label="c-title")}
{section("customizer", f"""{head("AI as a customizer", "Software that fits each business, without starting over each time", "cu-title", "Standard software forces many businesses into one product, because tailoring it used to be expensive. AI coding agents change that. We capture what a solution should do in clear specifications, business rules and expected results, and agents help adapt it to each customer’s environment, with testing, review and controlled release. Shared components are still used wherever they fit. The result: a system tailored and improved more efficiently, that benefits from what works across the platform.")}""", soft=True, label="cu-title")}
{section("operator", f"""{head("AI as an operator", "From periodic and manual to continuously monitored", "op-title", "Agents help move planning and operational work toward continuous monitoring, always within the permissions you set. What runs for your account is agreed with you, and every capability is introduced as it is ready and verified.")}
        <ul class="ms-checks reveal">{ag}</ul>
        <p class="pv-cite">There’s a clear line between an agent preparing a recommendation and an agent taking a business action: actions need your approval or a pre-authorization you defined.</p>""", label="op-title")}
{section("people", f"""{head("Human expertise", "Knowing what to build, and whether it works", "pe-title", "As writing code gets cheaper, knowing what needs to be built, why it matters and whether the result actually works matters more. Your Flieber specialists are planners, data specialists, operators and engineers at the intersection of inventory planning, retail operations and technology. They capture your context, define requirements, validate planning logic, review the exceptions that matter and keep improving your system and services.")}""", soft=True, label="pe-title")}
{section("how-we-work", f"""{head("How we work together", "Built with you, then improved continuously", "life-title")}
{cards_grid(M.LIFECYCLE, side_nums=True)}""", label="life-title")}
{final("See what this would look like for your business", "Tell us how your business operates, and we’ll show you how the system and services would fit.", p)}
  </main>'''


# ---------- /pricing ----------

def pricing_main() -> str:
    p = "../"
    cfg = table(["Configuration", "Your planning system", "Planning work", "Operational execution"], M.CONFIGS)
    priced = "\n".join(card(t, b, side=f'<span class="pv-num" aria-hidden="true">{i}</span>') for i, (t, b) in enumerate(M.HOW_PRICED, 1))
    faq = [M.FAQ[9], M.FAQ[0],
           ("Can I change services later?", "Yes. Start with what fits your operation today and add or remove Planning and Operations as your needs change."),
           ("Do I pay per user?", "No. Unlimited users, on monthly contracts with no annual commitment."),
           ("How do I know it’s working?", "Every month you get a scorecard on the measures agreed with you at the start, from how your brand is doing to the work done on your account."),
           M.FAQ[11]]
    return f'''  <main id="main">
{hero("Pricing", "Pay for the capabilities you need", "pr-title",
      "Every customer starts with Managed Systems, a planning system tailored to your business. Add Managed Planning, Managed Operations or both, and your price follows your business and the services you choose. We don’t publish prices because a range that doesn’t apply to you helps no one.",
      p, alt=("#configurations", "See the options"))}
{section("configurations", f"""{head("Your options", "One foundation, two optional add-ons", "cfg-title", "In every configuration, business decisions stay with you.")}
{service_cards(p)}
{cfg}""", soft=True, label="cfg-title")}
{section("how-priced", f"""{head("How it’s priced", "Three things set your price", "hp-title")}
        <div class="pv-3 pv-row pv-span2 reveal-stagger">
{priced}
        </div>
        <p class="pv-cite">Monthly contracts, no annual commitment. Unlimited users.</p>""", label="hp-title")}
{faq_block(faq)}
{final("Get a proposal for your business", "A first conversation is enough to prepare a proposal with your services, your price and your first 90 days.", p)}
  </main>'''


# ---------- write ----------

PAGES = [
    ("index.html", "Flieber: Managed inventory planning systems and services",
     "A tailored inventory planning system with optional expert planning and operational support. You make the decisions. Flieber does the work behind them.",
     home_main, None),
    ("managed-services/index.html", "Managed inventory services | Flieber",
     "Explore Managed Systems, Managed Planning and Managed Operations. Start with a tailored system and add the support your retail business needs.",
     overview_main, M.FAQ),
    ("managed-systems/index.html", "Managed inventory planning systems | Flieber",
     "Get an inventory planning system built around your business, supported by specialists, AI and collective retail planning knowledge.",
     systems_main, None),
    ("managed-planning/index.html", "Managed demand and inventory planning | Flieber",
     "Get expert forecasting, inventory analysis and replenishment recommendations to make better-informed decisions without building a full planning team.",
     planning_main, None),
    ("managed-operations/index.html", "Managed inventory and supply chain operations | Flieber",
     "Get help coordinating approved purchase orders, supplier follow-ups, shipments and operational exceptions with Flieber's Managed Operations.",
     operations_main, None),
    ("how-it-works/index.html", "Inventory planning technology and AI | Flieber",
     "How Flieber combines connected data, business context, planning expertise and AI to tailor and continuously improve inventory planning systems.",
     how_main, None),
    ("pricing/index.html", "Pricing: Managed Systems, Planning and Operations | Flieber",
     "Start with Managed Systems and add Managed Planning, Managed Operations or both. Your price follows your business and the services you choose.",
     pricing_main, None),
]


def main() -> None:
    for rel, *_ in PAGES:
        ensure_page(rel)
    site_chrome.apply(ROOT)  # nav and footer on the new pages
    for rel, title, desc, fn, faq in PAGES:
        main_html = fn()
        if faq is None and "faq" in main_html:
            faq = [(q, a) for q, a in re.findall(r"<summary>(.*?)<span class=\"plus\".*?</summary>\s*<p>(.*?)</p>", main_html, re.S)]
        write(rel, title, desc, main_html, faq, extra_banned=EXTRA_BANNED)


if __name__ == "__main__":
    main()

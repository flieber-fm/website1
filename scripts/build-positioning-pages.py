"""Positioning rebuild (Nov 28 brief, rev 133): pages rebuilt on the brief, page by page.

So far: /pricing (the three plans as levels of one offer, no prices) and /product/demand-forecasting.
Copy, structure and design follow homepage V16 (scripts/build-positioning-v16.py); the components live in assets/css/site.css.
Head, nav and footer are kept from each page's current file, so run this after build-content.py:
  python3 scripts/build-content.py && python3 scripts/build-positioning-pages.py && python3 scripts/build-positioning-v16.py \
    && python3 scripts/build-managed.py && python3 scripts/build-agents.py \
    && python3 scripts/build-hubspot.py && python3 scripts/build-home-variants.py
The previous versions are kept in scripts/page-archive/.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK = "https://www.flieber.com/book-a-demo"
ARROW = '<span class="arrow" aria-hidden="true">→</span>'
DEMO_NOTE = "Illustration · Flieber Demo Account · fictional products and people"
NIXTLA = "Flieber’s proprietary models were developed with Nixtla and are 36% more accurate than our previous portfolio of 16 forecasting models, tested on 46,000 products."  # conservative wording (Fabricio, Nov 28)
BANNED = ("Self-Serve", "free trial", "Free trial", "Start free", "—", "alongside",
          "run by Flieber", "take over", "Flieber Studio", "Flieber Inventory", "dashboard", "single source of truth",
          "visibility", "Essentials", "Pro tier", "Max tier")


# ---------- shared pieces ----------

def head(kicker: str, h2: str, hid: str, lead: str = "") -> str:
    lead_html = f'\n          <p class="lead">{lead}</p>' if lead else ""
    return f'''        <div class="section-head reveal">
          <span class="kicker">{kicker}</span>
          <h2 class="h2" id="{hid}" style="margin-top:20px">{h2}</h2>{lead_html}
        </div>'''


def card(title: str, body: str, side: str = "", lead: str = "") -> str:
    if side:
        return f'''          <article class="pv-card">
            <div class="pv-card-h">{side}<h3>{title}</h3></div>
            <p>{body}</p>
          </article>'''
    return f'''          <article class="pv-card">{lead}
            <h3>{title}</h3>
            <p>{body}</p>
          </article>'''


def faq_html(items) -> str:
    return "\n".join(f'''          <details>
            <summary>{q}<span class="plus" aria-hidden="true"></span></summary>
            <p>{a}</p>
          </details>''' for q, a in items)


def final(h2: str, hid: str) -> str:
    return f'''
    <section class="section pv-final" id="talk-to-a-specialist" aria-labelledby="{hid}">
      <div class="wrap">
        <span class="kicker">Next step</span>
        <h2 class="h2" id="{hid}">{h2}</h2>
        <div class="pv-actions">
          <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>
        </div>
      </div>
    </section>'''


def strip_tags(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s).replace("&amp;", "&")


def write(rel: str, title: str, desc: str, main: str, faq=None, extra_banned=()) -> None:
    f = ROOT / rel
    src = f.read_text(encoding="utf-8")
    top = src[:src.index('  <main id="main">')]
    bottom = src[src.index("  </main>") + len("  </main>"):]
    if title is None:  # keep the page's own head (title, description, JSON-LD), e.g. /mcp from site_content
        page = top + main + bottom
        body = re.sub(r' id="[^"]*"', "", main)
        for bad in BANNED + tuple(extra_banned):
            assert bad not in body, f"{rel}: brief rule broken: {bad}"
        f.write_text(page, encoding="utf-8")
        print("wrote", rel)
        return
    top = re.sub(r"<title>[^<]*</title>", f"<title>{title}</title>", top, count=1)
    top = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + desc, top, count=1)
    top = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + title, top, count=1)
    top = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + desc, top, count=1)
    url = "https://www.flieber.com/" + rel.replace("index.html", "").rstrip("/")
    graph = [{"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc,
              "isPartOf": {"@id": "https://www.flieber.com/#website"}, "publisher": {"@id": "https://www.flieber.com/#organization"}}]
    if faq:
        graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": strip_tags(q),
                      "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in faq]})
    ld = '<script type="application/ld+json">\n' + json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False) + "\n  </script>"
    top = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: ld, top, count=1, flags=re.S)
    page = top + main + bottom
    body = re.sub(r' id="[^"]*"', "", main)  # anchors keep their old ids so existing links still land
    for bad in BANNED + tuple(extra_banned):
        assert bad not in body, f"{rel}: brief rule broken: {bad}"
    f.write_text(page, encoding="utf-8")
    print("wrote", rel)


# ---------- /pricing ----------

INCLUDED = [
    ("A platform tailored to you",
     "Demand forecasting, inventory forecasting and replenishment, with your logo and colors, set up around your products, channels, suppliers and rules."),
    ("Your requests, built in",
     "When your team needs something new, it becomes part of your platform instead of a spreadsheet workaround or a long wait on someone else’s roadmap."),
    ("Smarter every cycle",
     "Each new case becomes an automation, an alert or a simpler step, and the context gathered over time makes every forecast and plan sharper."),
    ("A monthly scorecard",
     "Every month, a scorecard on the measures you agree with us for your needs, from how your brand is doing to what your Flieber specialists did."),
]

PLANS = [
    ("lite", "Lite", "A second set of eyes on your data and plans",
     "Your team plans, decides and runs operations, in Flieber or by asking it from Claude. Your Flieber specialists watch everything so nothing slips.",
     ["Flieber kept current: data, SKU mappings, new products, stores, lead times and MOQs",
      "Integration issues followed until they’re fixed, not only flagged",
      "Early flags on what needs your attention and the decisions only you can make",
      "Forecast drift reviewed closely once you approve",
      "Context from your team, your documents and the web added to Flieber",
      "Reviews every two weeks, plus a monthly management meeting"]),
    ("core", "Core", "Planning, together with your team",
     "Everything in Lite, plus your Flieber specialists plan with your team every week.",
     ["A weekly working session to plan together",
      "Thorough forecast reviews",
      "Purchase and replenishment plans built with you, and approved plans turned into purchase-order files",
      "Your Flieber specialists in your S&amp;OP",
      "You approve every plan and order, send the orders and run operations"]),
    ("full", "Full", "Planning and operations, followed through",
     "Everything in Core, plus your Flieber specialists follow execution all the way to your warehouse.",
     ["Purchase orders placed on your approval, with supplier follow-up until production is done",
      "Freight quotes and bookings, with shipments and customs followed with your forwarder and broker",
      "Logistics followed to the warehouse, and received quantities reconciled",
      "Workflow automations for execution",
      "You still approve every plan and order and keep supplier terms, payments and budget"]),
]

HOW_PRICED = [
    ("Your size",
     "Your price follows your annual sales, sales orders and number of products, reviewed every month from the last 12 months."),
    ("Your plan",
     "Lite, Core or Full, set by how much your Flieber specialists take on. You can move up or down as your needs change."),
    ("Your proposal",
     "After a first conversation about your operation, you get a proposal with your plan, your price and your first 90 days."),
]

SCORE_BRAND = ["Stockouts and estimated lost sales", "Excess inventory", "Forecast accuracy and bias",
               "Whether our reviews improved the forecast", "Cash in inventory"]
SCORE_WORK = ["Data kept current", "Risks flagged and acted on", "Reviews held on schedule",
              "Automations shipped", "Context added to your platform"]

PRICING_FAQ = [
    ("Can I buy just the software?",
     "Not anymore. For years we sold Flieber that way, and we learned from more than 1,000 brands that software built to fit everyone leaves gaps, which teams fill with spreadsheets and workarounds. The value now comes from shaping the platform around each business, and that takes people who know the work. On Lite, your team still plans in Flieber itself, with specialists making sure nothing slips."),
    ("Why don’t you publish prices?",
     "Because your price depends on your size and your plan, and we would rather show you the right number than a range that doesn’t apply. A first conversation is enough to prepare your proposal."),
    ("Can I change plans later?",
     "Yes. Start with the plan that fits your operation today and move up or down as your needs change."),
    ("Do I lose control?",
     "No. In every plan, your team approves every plan and every order, and nothing moves without that approval."),
    ("Can my team still work in Flieber directly?",
     "Yes, in every plan. Your team works in Flieber or asks it in plain language from Claude or another AI tool connected to it. <a href=\"../prompt-ideas/\">See prompt ideas</a> for what that looks like."),
    ("How do I know it’s working?",
     "Every month you get a scorecard on the measures we agree on with you at the start, chosen for your needs. You also see the work directly: plans reviewed, risks flagged and routine moved onto automations."),
]

CHECK = ('<svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">'
         '<path d="M3 8.3l3.2 3.2L13 4.7" stroke="currentColor" stroke-width="1.7"/></svg>')


def plan_card(key, name, tag, intro, items) -> str:
    lis = "\n".join(f"              <li>{CHECK}<span>{x}</span></li>" for x in items)
    return f'''          <article class="pv-card pv-plan" id="plan-{key}">
            <div class="pv-plan-top"><h3>{name}</h3><p class="pv-plan-tag">{tag}</p></div>
            <p class="pv-plan-intro">{intro}</p>
            <ul class="pv-plan-list">
{lis}
            </ul>
            <p class="pv-plan-foot">Your team approves every plan and order</p>
          </article>'''


def pricing_main() -> str:
    incl = "\n".join(card(t, b) for t, b in INCLUDED)
    plans = "\n".join(plan_card(*p) for p in PLANS)
    priced = "\n".join(card(t, b, side=f'<span class="pv-num" aria-hidden="true">{i}</span>') for i, (t, b) in enumerate(HOW_PRICED, 1))
    brand = "".join(f"<li>{x}</li>" for x in SCORE_BRAND)
    work = "".join(f"<li>{x}</li>" for x in SCORE_WORK)
    return f'''  <main id="main">

    <section class="page-head" aria-labelledby="pricing-title">
      <div class="wrap">
        <div class="section-head" style="margin-bottom:0">
          <span class="kicker">Pricing</span>
          <h1 class="h1" id="pricing-title">One offer, three levels of involvement</h1>
          <p class="lead">Every plan gives you a Flieber platform tailored to your brand and specialists who work with your team. The plans differ in how much your Flieber specialists take on. In all three, your team keeps every call.</p>
          <div class="pv-actions">
            <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>
            <a class="pv-alt" href="#plans">Compare the plans</a>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-soft" id="included" aria-labelledby="incl-title">
      <div class="wrap">
{head("Every plan", "What every plan includes", "incl-title")}
        <div class="pv-2 pv-4c pv-row pv-span2 reveal-stagger">
{incl}
        </div>
      </div>
    </section>

    <section class="section" id="plans" aria-labelledby="plans-title">
      <div class="wrap">
{head("Plans", "Choose how much your Flieber specialists take on", "plans-title", "Start with the plan that fits your operation today, and move up or down as your needs change.")}
        <div class="pv-3 pv-plans reveal-stagger">
{plans}
        </div>
      </div>
    </section>

    <section class="section section-soft" id="how-pricing-works" aria-labelledby="priced-title">
      <div class="wrap">
{head("How pricing works", "Priced monthly by your size and your plan", "priced-title")}
        <div class="pv-3 pv-row pv-span2 reveal-stagger">
{priced}
        </div>
      </div>
    </section>

    <section class="section" id="scorecard" aria-labelledby="score-title">
      <div class="wrap">
{head("Monthly scorecard", "Measures you agree on with us", "score-title", "Every month you see how your brand is doing and what your Flieber specialists did. We choose the measures with you at the start, for your needs. Some examples:")}
        <div class="pv-2 reveal-stagger">
          <article class="pv-card pv-score"><h3>How your brand is doing</h3><ul>{brand}</ul></article>
          <article class="pv-card pv-score"><h3>What your Flieber specialists did</h3><ul>{work}</ul></article>
        </div>
        <p class="pv-cite">On Full, inbound timing against plan is added. Examples, not a fixed list: your scorecard follows what matters to your brand.</p>
      </div>
    </section>

    <section class="section section-soft" id="faq" aria-labelledby="faq-title">
      <div class="wrap">
{head("Questions", "The usual ones, answered plainly", "faq-title")}
        <div class="faq reveal">
{faq_html(PRICING_FAQ)}
        </div>
      </div>
    </section>
{final("See which plan fits your operation", "final-title")}
  </main>'''


# ---------- /product/demand-forecasting ----------

STEPS5 = [
    ("Bring your data together", "Sales, inventory, purchase and transfer orders, ads and promotions, from every channel and system, through native or assisted integrations."),
    ("Correct anomalies", "Stockouts and one-off spikes are corrected, so the forecast reflects real demand. The original stays visible for your review."),
    ("Compare models", "Every model in the library is tested on your own sales, and each product and store gets the one with the lowest error."),
    ("Add events", "Promotions, ad campaigns, launches and targets your team knows about go into the forecast, for the period they cover."),
    ("Monitor drift", "Once approved, the forecast is watched against what really sells and against what the models now say, so you can correct course early."),
    ("Measure performance", "Accuracy and bias are tracked against what really sold, every month, so each cycle starts from what was learned."),
]

MODELS_OWN = ["Flieber AI", "Flieber AI Blend"]
MODELS_STD = ["Amazon Chronos 2", "Google TimesFM", "Meta Prophet", "ARIMA", "Seasonal ARIMA", "Croston", "Exponential smoothing", "and more"]

TAILOR = [
    ("Your products, your structure",
     "Forecasts follow how your catalog really works, such as style, color and size in apparel. New products are forecast from the closest matches in your portfolio until they have their own history."),
    ("Each product and store on its own terms",
     "Amazon, Shopify, Walmart and wholesale each get their own forecast, product by product and store by store, rolled up into one plan, with wholesale orders on past dates reconciled."),
    ("Context without limits",
     "AI reads marketing plans, cash, past decisions and what the web says about your brand and market, and finds what really moves your demand, beyond what your systems record."),
]

DF_PLANS = [
    ("Managed Systems", "Your Flieber specialists keep products, stores and settings current, capture the context behind your forecast and flag forecasts that look wrong."),
    ("Managed Planning", "Forecasts produced and reviewed with your team every cycle, accuracy and bias measured, and models compared and improved when the evidence supports it."),
    ("Managed Operations", "Your approved forecast carried through to purchase orders, suppliers and freight, within the scope and approvals you set."),
]

FEATURES = [  # what Flieber does: software and specialists together (Fabricio, Nov 30)
    ("Your context, read by AI", "AI reads sales, inventory, promotions, plans, notes and what the web says about your brand. Your Flieber specialists add what lives in people’s heads."),
    ("History corrected, never hidden", "Stockouts, spikes and one-offs are corrected so the forecast reflects real demand, with the originals kept and flagged for your review."),
    ("The best model for each product", "Proprietary and industry-standard models tested on your own sales, store by store, and rechecked as your sales change."),
    ("Specialized tools for special cases", "New products forecast from the closest matches in your portfolio, found across 8 parameters, and wholesale orders on past dates reconciled."),
    ("Drift watched, noise cut", "Approved forecasts compared with what sells and with the models’ new view. Alerts reach you only when something needs your review."),
    ("Your knowledge, logged and reversible", "Promotions, launches and targets added by product, store, channel or group. Every change logged with who and why, and undone in one click."),
    ("Accuracy you can check", "Error and bias by month against saved forecast versions, and analyses of whether reviews improved the forecast, on request."),
    ("Specialists who keep it right", "Your Flieber specialists keep products and settings current, flag forecasts that look wrong and, with Managed Planning, review them with your team."),
]

WK = [52, 55, 50, 58, 61, 57, 63, 60, 0, 0, 0, 62, 66, 64, 128, 63, 67, 65, 70, 68]
GAPS, SPIKE = (8, 9, 10), 14


def psr_view() -> str:
    """Past sales review, as in the Demand Forecast video: a stockout filled in, a one-off spike corrected."""
    w, h, n = 300, 120, len(WK)
    bw = w / n
    bars = []
    for k, v in enumerate(WK):
        val = 62 if v == 0 else (64 if k == SPIKE else v)
        y = h - 18 - val * 0.7
        cls = "df-gap" if k in GAPS else "df-fix" if k == SPIKE else "df-bar"
        bars.append(f'<rect class="{cls}" x="{k * bw + 2:.1f}" y="{y:.1f}" width="{bw - 4:.1f}" height="{h - 18 - y:.1f}" rx="2"/>')
        if k == SPIKE:
            y0 = h - 18 - v * 0.7
            bars.append(f'<rect class="df-orig" x="{k * bw + 2:.1f}" y="{y0:.1f}" width="{bw - 4:.1f}" height="{y - y0:.1f}" rx="2"/>')
    return f'''<div class="df-view">
              <div class="df-view-h"><span class="df-tier">A</span><b>BLCK-SPRT-JRSY</b><small>Past sales review · last 20 weeks · Amazon US</small></div>
              <svg viewBox="0 0 {w} {h}" fill="none" aria-hidden="true">{"".join(bars)}
                <text x="{9 * bw + bw / 2:.1f}" y="{h - 4}" text-anchor="middle" class="df-t">stockout · 3 weeks</text>
                <text x="{SPIKE * bw + bw / 2:.1f}" y="12" text-anchor="middle" class="df-t">one-off spike</text>
              </svg>
              <div class="df-rows">
                <div><span class="df-ok">Corrected</span><b>Stockout</b><small>filled to the level before and after</small><em>For your review</em></div>
                <div><span class="df-ok">Corrected</span><b>One-off spike</b><small>2× normal, outside any retail event</small><em>For your review</em></div>
              </div>
            </div>'''


def model_view() -> str:
    rows = [("Flieber AI Blend", 24, 31, 38), ("Flieber AI", 25, 32, 36), ("Amazon Chronos 2", 26, 33, 37), ("Google TimesFM", 27, 30, 39),
            ("Meta Prophet", 31, 34, 35), ("Seasonal ARIMA", 28, 29, 34), ("Exponential smoothing", 29, 26, 41)]
    best = [min(r[j] for r in rows) for j in (1, 2, 3)]
    tr = "".join(f'<tr><td>{r[0]}{" <i class=\"df-own\">Flieber</i>" if r[0].startswith("Flieber") else ""}</td>' + "".join(f'<td{" class=\"df-best\"" if r[j] == best[j - 1] else ""}>{r[j]}%</td>' for j in (1, 2, 3)) + "</tr>" for r in rows)
    return f'''<div class="df-view">
              <div class="df-view-h"><b>Model</b><small>every model tested on your sales · error a month ahead</small></div>
              <table class="df-table"><tr><th>Model</th><th>Amazon US</th><th>Shopify US</th><th>Wholesale US</th></tr>{tr}</table>
              <p class="df-note">Each product uses the model with the lowest error, store by store.</p>
            </div>'''


def changes_view(rows=None) -> str:
    rows = rows or [("Nov 20 · 10:42", "Maya Chen", "your team", "Holiday promotion · Dec 1–24 · +15%"),
            ("Nov 18 · 16:05", "Rafael Lima", "Flieber team", "Took out a one-off week · Amazon US"),
            ("Nov 12 · 09:30", "Rafael Lima", "Flieber team", "Shopify US → Naive + seasonality")]
    tr = "".join(f'<div class="df-log-r"><small>{w}</small><span><b>{n}</b><i>{r}</i></span><span>{c}</span><em>↶ Undo</em></div>' for w, n, r, c in rows)
    return f'''<div class="df-view">
              <div class="df-view-h"><b>Changes</b><small>every change, by whom and why · each can be undone</small></div>
              <div class="df-log">{tr}</div>
            </div>'''


def claude_view() -> str:
    return '''<div class="df-view df-chat">
              <div class="df-view-h"><b>Claude</b><small>connected to Flieber</small></div>
              <p class="df-u">Add 15% to December for BLCK-SPRT-JRSY, for our holiday promotion.</p>
              <p class="df-a">Done: December 2026 is now 10,706 units (+15%) in your demand forecast, logged as a change by Maya Chen.</p>
              <p class="df-u">Why did GREY-CHNL-MATS drop?</p>
              <p class="df-a">Two stockout weeks in October. They are filled in the history, so the forecast is not pulled down.</p>
            </div>'''


def drift_view() -> str:
    import math
    n, w, h = 20, 300, 120
    x = lambda k: 10 + k * (w - 20) / (n - 1)
    y = lambda v: h - 16 - (v - 50) * 1.6
    appr = [92 + 6 * math.sin(k / 3) for k in range(n)]
    act = [appr[k] * (0.97 - k * 0.03) for k in range(8)]
    mdl = [appr[k] * 0.8 for k in range(6, n)]
    path = lambda pts: "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
    bars = "".join(f'<rect class="df-bar" x="{x(k) - 5:.1f}" y="{y(v):.1f}" width="10" height="{h - 16 - y(v):.1f}" rx="2"/>' for k, v in enumerate(act))
    return f'''<div class="df-view">
              <div class="df-view-h"><span class="df-tier">A</span><b>BLCK-SPRT-JRSY</b><span class="df-warn">Drifted −17% since approval</span></div>
              <svg viewBox="0 0 {w} {h}" fill="none" aria-hidden="true">{bars}
                <path class="df-appr" d="{path([(x(k), y(v)) for k, v in enumerate(appr)])}"/>
                <path class="df-mdl" d="{path([(x(k), y(v)) for k, v in zip(range(6, n), mdl)])}"/>
                <line class="df-now" x1="{x(7.5):.1f}" x2="{x(7.5):.1f}" y1="4" y2="{h - 16}"/><text x="{x(7.5) + 4:.1f}" y="12" class="df-t">today</text>
              </svg>
              <div class="df-legend"><span class="l-ap">The forecast you approved</span><span class="l-ac">What is really happening</span><span class="l-md">What the models now say</span></div>
              <div class="df-act"><span>Sales and the models both run below what was approved</span><em class="df-btn">Keep it</em><em class="df-btn y">Review the forecast</em></div>
            </div>'''


DF_FAQ = [
    ("What data does the forecast use?",
     "Everything your business knows: sales from every channel, inventory, purchase and transfer orders, ads and promotions through native or assisted integrations, plus the spreadsheets, decks and notes your team shares and what the web says about your brand. AI reads it all and brings what matters into the forecast."),
    ("Which models does Flieber use?",
     "A mix of Flieber’s proprietary models, Flieber AI and Flieber AI Blend, developed with Nixtla, and industry-standard models such as Amazon Chronos 2, Google TimesFM, Meta Prophet, ARIMA, Seasonal ARIMA, Croston and exponential smoothing. Each is tested on your own sales, and each product and store uses the one with the lowest error."),
    ("How accurate is it?",
     "Flieber’s proprietary models are 36% more accurate than our previous portfolio of 16 forecasting models, tested on 46,000 products. For your own catalog, error and bias are tracked every month against saved forecast versions, so you can see how the forecast performs."),
    ("What happens when a product ran out of stock?",
     "The weeks it was out of stock are corrected to the level before and after, so the forecast isn’t pulled down by sales you couldn’t make. The original history stays visible, and each correction is flagged for your review."),
    ("How do promotions and events get in?",
     "Add an event for the period it covers, such as a holiday promotion or an ad campaign, by product, store, channel or group. You can do it on screen, in plain language from Claude or through your Flieber specialists."),
    ("What about products with no sales history?",
     "Flieber has a tool built to find proxy products in your own portfolio: it weighs 8 parameters to find the closest matches. New products are forecast from those matches, or from a curve you set, until they have enough history of their own."),
    ("How is wholesale handled?",
     "Wholesale gets its own forecast, store by store, next to your other channels. When wholesale demand sits on dates that passed without an order, Flieber finds it and suggests where to move it."),
    ("What is drift, and why does it matter?",
     "Drift is the gap that opens after you approve a forecast. Flieber watches two: between what was approved and what is actually selling, and between what was approved and what the models now forecast. Either one flags the product early, so you can correct course before a full accuracy review."),
    ("Will I get flooded with alerts?",
     "No. Flieber cuts the noise and brings you only the products that need a decision, such as a forecast that drifted or one that needs a first approval. Everything on track stays out of your way."),
    ("Can we use our own forecasts or adjust Flieber’s?",
     "Yes. Import your own forecasts or adjust any product, store, channel or group. Every change is logged with who made it, when and why, and any change can be undone in one click."),
    ("Do I have to approve every forecast?",
     "Your team approves the forecast before it drives purchase plans. After that, Flieber monitors drift and flags the product when it appears, so you decide whether to keep the forecast or update it."),
    ("What do my Flieber specialists do in demand forecasting?",
     "With Managed Systems, they keep your products, stores and settings current, flag forecasts that look wrong and review drift once you approve. With Managed Planning, they also review forecasts with your team every cycle and in your S&amp;OP meetings."),
    ("Can I ask Claude about my forecast?",
     "Yes. Connect Claude to your Flieber and ask why a forecast changed or add a promotion in plain language. Changes made from Claude are logged like any other and can be undone."),
]


def models_extra() -> str:
    own = "".join(f'<span class="pv-chip pv-chip-own">{m}</span>' for m in MODELS_OWN)
    std = "".join(f'<span class="pv-chip">{m}</span>' for m in MODELS_STD)
    return f'''
            <p class="pv-chips-l">Proprietary, developed with Nixtla</p>
            <div class="pv-integ pv-integ-tight">{own}</div>
            <p class="pv-chips-l">Industry standard</p>
            <div class="pv-integ pv-integ-tight">{std}</div>
            <p class="pv-cite">{NIXTLA}</p>'''


def df_main() -> str:
    steps = "\n".join(f'''            <li><span class="pv-num" aria-hidden="true">{i}</span><div><b>{t}</b><p>{b}</p></div></li>''' for i, (t, b) in enumerate(STEPS5, 1))
    tailor = "\n".join(card(t, b) for t, b in TAILOR)
    plans = "\n".join(card(n, b) for n, b in DF_PLANS)
    feats = "\n".join(f'            <div class="pv-feat"><b>{t}</b><span>{b}</span></div>' for t, b in FEATURES)
    return f'''  <main id="main">

    <section class="page-head pv-phead" aria-labelledby="df-title">
      <div class="wrap pv-hero-grid">
        <div>
          <span class="kicker">Product · Demand forecasting</span>
          <h1 class="h1" id="df-title">Forecast what would have sold, not just what did</h1>
          <p class="lead">Your forecast starts from everything your business knows, read by AI: sales corrected for stockouts and spikes, your team’s plans and what the web says about your brand. Each product and store gets the model that fits it, specialized tools handle new products and wholesale, and once you approve, drift is watched so only what needs your review reaches you.</p>
          <div class="pv-actions">
            <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>
            <a class="pv-alt" href="#how-it-works">See how it works</a>
          </div>
        </div>
        <figure class="pv-video" aria-label="Demand forecasting video">
          <span class="pv-play" aria-hidden="true"><svg width="22" height="22" viewBox="0 0 22 22"><path d="M5 3l14 8-14 8z" fill="#1B1C1C"/></svg></span>
          <p><span class="pv-ph">Video placeholder</span><br><b>Demand forecasting, in about four minutes.</b> The approved module video goes here once its closing card is re-cut for the new offer.</p>
        </figure>
      </div>
    </section>

{then_now("From one model and a spreadsheet to a forecast that learns", "tn-title",
          ["Sales history only, distorted by stockouts and spikes", "One model and a spreadsheet for every product", "New products and wholesale guessed by hand", "Accuracy checked once a month, alerts for everything or nothing"],
          ["Every source read by AI, from corrected sales to plans and the web", "The best model for each product and store, rechecked as sales change", "Specialized tools for new products and wholesale", "Drift watched after approval, with alerts only for what needs your review"])}

    <section class="section section-soft" id="how-it-works" aria-labelledby="steps-title">
      <div class="wrap">
{head("How it works", "A process, not a number", "steps-title", "A forecast is only as good as the process behind it. Flieber follows the same six steps for every product, on every channel.")}
        <div class="pv-build">
          <ol class="pv-steps5 reveal">
{steps}
          </ol>
          <div class="reveal">
            {psr_view()}
            <p class="pv-demo">{DEMO_NOTE}</p>
          </div>
        </div>
      </div>
    </section>

{split("models", "Models", "The best model for each product, store by store", "models-title",
       "No single model wins everywhere. Flieber tests a library of proprietary and industry-standard models on your own sales and picks the one with the lowest error for each product and store, then checks again as your sales change.",
       model_view(), extra=models_extra())}

    <section class="section section-soft" id="tailored" aria-labelledby="tailor-title">
      <div class="wrap">
{head("Tailored to your brand", "Built around how you operate", "tailor-title", "You don’t adapt to the software. Your demand forecasting is set up around your catalog, your channels and everything your team knows.")}
        <div class="pv-3 pv-row pv-span2 reveal-stagger">
{tailor}
        </div>
      </div>
    </section>

    <section class="section" id="your-call" aria-labelledby="call-title">
      <div class="wrap">
{head("Your team keeps every call", "Every change visible, every change reversible", "call-title", "Your team and your Flieber specialists work on the same forecast. Change it on screen or ask from Claude: every change shows who made it, when and why, and any change can be undone in one click.")}
        <div class="pv-2 reveal-stagger">
          <div>{changes_view()}<p class="pv-demo">{DEMO_NOTE}</p></div>
          <div>{claude_view()}<p class="pv-demo">{DEMO_NOTE}</p></div>
        </div>
      </div>
    </section>

{split("after-approval", "Monitor drift", "Course-correct before the month is over", "drift-title",
       "Once your team approves a forecast, Flieber starts watching two gaps: between what was approved and what is actually selling, and between what was approved and what the models now forecast from today. Either one flags the product early, so you can correct course well before a full accuracy review and before it reaches a purchase order.",
       drift_view(), soft=True, flip=True)}

    <section class="section" id="your-specialists" aria-labelledby="spec-title">
      <div class="wrap">
{head("Your Flieber specialists", "What your Flieber specialists do, service by service", "spec-title")}
        <div class="pv-3 pv-row pv-span2 reveal-stagger">
{plans}
        </div>
        <p class="pv-cite">Managed Systems is the foundation; Planning and Operations are optional add-ons. <a href="../../managed-services/">How the services fit together</a></p>
      </div>
    </section>

    <section class="section section-soft" id="features" aria-labelledby="feat-title">
      <div class="wrap">
{head("What Flieber does", "Software and specialists, working on your forecast", "feat-title")}
        <div class="pv-feats reveal">
{feats}
        </div>
      </div>
    </section>

    <section class="section" id="faq" aria-labelledby="faq-title">
      <div class="wrap">
{head("Questions", "About demand forecasting", "faq-title")}
        <div class="faq reveal">
{faq_html(DF_FAQ)}
        </div>
      </div>
    </section>
{final("See what demand forecasting looks like for your brand", "final-title")}
  </main>'''


# ---------- then and now (Fabricio, Nov 29: show what changed, not a better version of the old way) ----------

X_ICON = '<svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden="true"><path d="M3.5 3.5l7 7M10.5 3.5l-7 7" stroke="currentColor" stroke-width="1.6"/></svg>'


def then_now(h2: str, hid: str, then, now, soft=False) -> str:
    t = "".join(f"<li>{X_ICON}<span>{x}</span></li>" for x in then)
    n = "".join(f"<li>{CHECK}<span>{x}</span></li>" for x in now)
    return f'''
    <section class="section{' section-soft' if soft else ''} pv-tn-sec" id="then-and-now" aria-labelledby="{hid}">
      <div class="wrap">
{head("Then and now", h2, hid)}
        <div class="pv-tn reveal-stagger">
          <div class="pv-tn-old"><p class="pv-tn-h">The old way</p><ul>{t}</ul></div>
          <div class="pv-tn-new"><p class="pv-tn-h">Your Flieber</p><ul>{n}</ul></div>
        </div>
      </div>
    </section>'''


# ---------- module page skeleton ----------

def hero(kicker, h1, hid, lead, video: bool, alt_href="#how-it-works", alt="See how it works") -> str:
    if video:
        right = '''<figure class="pv-video" aria-label="Module video">
          <span class="pv-play" aria-hidden="true"><svg width="22" height="22" viewBox="0 0 22 22"><path d="M5 3l14 8-14 8z" fill="#1B1C1C"/></svg></span>
          <p><span class="pv-ph">Video placeholder</span><br><b>The approved module video goes here</b> once its closing card is re-cut for the new offer.</p>
        </figure>'''
    else:
        right = '''<figure class="pv-video" aria-label="Module video">
          <span class="pv-play" aria-hidden="true"><svg width="22" height="22" viewBox="0 0 22 22"><path d="M5 3l14 8-14 8z" fill="#1B1C1C"/></svg></span>
          <p><span class="pv-ph">Video placeholder</span><br><b>The workflows video is in production.</b> It goes here once approved.</p>
        </figure>'''
    return f'''
    <section class="page-head pv-phead" aria-labelledby="{hid}">
      <div class="wrap pv-hero-grid">
        <div>
          <span class="kicker">{kicker}</span>
          <h1 class="h1" id="{hid}">{h1}</h1>
          <p class="lead">{lead}</p>
          <div class="pv-actions">
            <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>
            <a class="pv-alt" href="{alt_href}">{alt}</a>
          </div>
        </div>
        {right}
      </div>
    </section>'''


def split(sid, kicker, h2, hid, lead, view, soft=False, extra="", flip=False) -> str:
    """Text and a product view side by side; the kicker sits above, so the view lines up with the heading."""
    return f'''
    <section class="section{' section-soft' if soft else ''}" id="{sid}" aria-labelledby="{hid}">
      <div class="wrap">
        <div class="pv-split{' flip' if flip else ''}">
          <span class="kicker pv-k reveal">{kicker}</span>
          <div class="pv-t reveal">
            <h2 class="h2" id="{hid}">{h2}</h2>
            <p class="lead">{lead}</p>{extra}
          </div>
          <div class="pv-pic reveal">
            {view}
            <p class="pv-demo">{DEMO_NOTE}</p>
          </div>
        </div>
      </div>
    </section>'''


def cards_section(sid, kicker, h2, hid, lead, items, soft=False, after="") -> str:
    cards = "\n".join(card(t, b) for t, b in items)
    return f'''
    <section class="section{' section-soft' if soft else ''}" id="{sid}" aria-labelledby="{hid}">
      <div class="wrap">
{head(kicker, h2, hid, lead)}
        <div class="pv-3 pv-row pv-span2 reveal-stagger">
{cards}
        </div>{after}
      </div>
    </section>'''


def tail(plans, features, faq, final_h2, soft_first=False, feat_h2="Software and specialists, working together") -> str:
    feats = "\n".join(f'            <div class="pv-feat"><b>{t}</b><span>{b}</span></div>' for t, b in features)
    a, b = ("section section-soft", "section") if soft_first else ("section", "section section-soft")
    return f'''{cards_section("your-specialists", "Your Flieber specialists", "What your Flieber specialists do, service by service", "spec-title", "", plans, soft=soft_first,
                      after='\n        <p class="pv-cite">Managed Systems is the foundation; Planning and Operations are optional add-ons. <a href="../../managed-services/">How the services fit together</a></p>')}

    <section class="{b}" id="features" aria-labelledby="feat-title">
      <div class="wrap">
{head("What Flieber does", feat_h2, "feat-title")}
        <div class="pv-feats reveal">
{feats}
        </div>
      </div>
    </section>

    <section class="{a}" id="faq" aria-labelledby="faq-title">
      <div class="wrap">
{head("Questions", "Asked often", "faq-title")}
        <div class="faq reveal">
{faq_html(faq)}
        </div>
      </div>
    </section>
{final(final_h2, "final-title")}'''


def chips(items) -> str:
    return '\n            <div class="pv-integ">' + "".join(f'<span class="pv-chip">{m}</span>' for m in items) + "</div>"


# ---------- /product/inventory-forecasting ----------

def inv_sim(start, dem, inb=(), n=90):
    s, st = start, []
    for k in range(n):
        for d, q in inb:
            if k == d:
                s += q
        s = max(0, s - dem(k))
        st.append(s)
    return st


def inv_svg(st, alt=None, w=300, h=120, top=None, safety=None, target=None, mark=None, label=None) -> str:
    top = top or max(st + (alt or []) + [target or 0]) * 1.1
    n = len(st)
    x = lambda k: 8 + k * (w - 16) / (n - 1)
    y = lambda v: h - 16 - v / top * (h - 30)
    path = lambda vals: "M" + " L".join(f"{x(k):.1f} {y(v):.1f}" for k, v in enumerate(vals))
    band = (f'<rect x="8" width="{w - 16}" y="{y(target):.1f}" height="{y(safety) - y(target):.1f}" class="pv-iv-band"/>'
            f'<text x="{w - 10}" y="{y(safety) - 4:.1f}" text-anchor="end" class="df-t">safety</text>') if safety else ""
    lost = ""
    zero = [k for k, v in enumerate(st) if v == 0]
    if zero:
        lost = (f'<rect x="{x(zero[0]):.1f}" width="{x(zero[-1]) - x(zero[0]) + 2:.1f}" y="14" height="{h - 30}" class="pv-iv-lost"/>'
                f'<text x="{x(zero[0]) - 3:.1f}" y="24" text-anchor="end" class="df-t df-red">stockout</text>')
    alt_p = f'<path class="df-alt" d="{path(alt)}"/>' if alt else ""
    m = (f'<path d="M{x(mark) - 5:.1f} 4 L{x(mark) + 5:.1f} 4 L{x(mark):.1f} 12Z" class="df-mark"/>'
         f'<text x="{x(mark) + 8:.1f}" y="11" class="df-t">{label}</text>') if mark is not None else ""
    return f'''<svg viewBox="0 0 {w} {h}" fill="none" aria-hidden="true">{band}{lost}
                <path d="M8 {h - 16} H{w - 8}" class="df-base"/><path class="df-line" d="{path(st)}"/>{alt_p}{m}
              </svg>'''


IF_ROWS = [("A", "BLCK-SPRT-JRSY", "FBA US", "9 days", "sl", "Stockout likely", "Buy 1,800 by Dec 2"),
           ("A", "GREY-CHNL-MATS", "FBA CA", "0 days", "so", "Out of stock", "Transfer 400 now"),
           ("B", "BLCK-CFEE-MAKR", "3PL US", "16 days", "bs", "Below safety", "Buy 600 by Dec 6"),
           ("B", "PINK-TRVL-BKPK", "FBA EU", "48 days", "hl", "Healthy", "No action"),
           ("C", "ALMN-CRON-LUGG", "FBA UK", "74 days", "hl", "Healthy", "No action")]


def if_products_view() -> str:
    rows = "".join(f'<tr><td><span class="df-tier">{t}</span> {c}</td><td>{loc}</td><td>{d}</td><td><span class="df-st df-st-{k}">{l}</span></td><td>{a}</td></tr>'
                   for t, c, loc, d, k, l, a in IF_ROWS)
    return f'''<div class="df-view">
              <div class="df-view-h"><b>Products</b><small>every product at every location · days of cover · next action</small></div>
              <div class="df-scroll"><table class="df-table"><tr><th>Product</th><th>Location</th><th>Cover</th><th>Status</th><th>Next</th></tr>{rows}</table></div>
            </div>'''


NET = [("Supplier", "Supplier 1", "makes to order"), ("Origin storage", "3PL China", "4,800 on hand"),
       ("Regional storage", "3PL US · 3PL EU", "3,120 · 1,640 on hand"), ("Fulfillment and channels", "FBA US · Shopify US · FBA EU · Wholesale EU", "")]
NET_LT = ["45 days", "30 to 35 days", "6 to 7 days"]


def if_network_view() -> str:
    parts = []
    for i, (r, n, s) in enumerate(NET):
        parts.append(f'<div class="df-node"><small>{r}</small><b>{n}</b>{f"<span>{s}</span>" if s else ""}</div>')
        if i < len(NET_LT):
            parts.append(f'<div class="df-edge"><span>{NET_LT[i]}</span></div>')
    params = "".join(f"<span><small>{a}</small><b>{b}</b></span>" for a, b in [("Safety stock", "21 days"), ("Target", "50 days"), ("MOQ", "500"), ("Case pack", "24")])
    return f'''<div class="df-view">
              <div class="df-view-h"><b>Supply chain</b><small>from your supplier to every channel · lead times on each route</small></div>
              <div class="df-net">{"".join(parts)}</div>
              <div class="df-onway">On the way · PO-1042 · 2,400 units</div>
              <div class="df-params">{params}</div>
            </div>'''


def if_flags_view() -> str:
    flags = [("Lead time missing", "3PL China → 3PL EU", "Filled by rule · 35 days"),
             ("Lead time missing", "3PL EU → FBA EU", "Filled by rule · 6 days"),
             ("Safety stock not set", "04PC-PLCM-SETT · tier B", "Filled by rule · 21 days"),
             ("No demand forecast", "New listing · PINK-TRVL-BKPK · Shopify EU", "For your review")]
    rows = "".join(f'<div><b>{a}</b><small>{b}</small><em>{c}</em></div>' for a, b, c in flags)
    return f'''<div class="df-view">
              <div class="df-view-h"><b>Flags</b><small>gaps in the data, found before they distort a plan</small></div>
              <div class="df-flags">{rows}</div>
            </div>'''


def if_scenario_view() -> str:
    base = inv_sim(1500, lambda k: 42 * (1.25 if 7 <= k <= 30 else 1), [(42, 2400)])
    alt = inv_sim(1500, lambda k: 42 * (1.25 if 7 <= k <= 30 else 1), [(24, 2400), (49, 1200)])
    acts = "".join(f'<span class="df-sc{" on" if i == 0 else ""}"><b>{a}</b><small>{b}</small></span>' for i, (a, b) in enumerate(
        [("Add a purchase", "1,200 units · Jan 12"), ("Delay a shipment", "PO-1042 · Dec 18 → Jan 5"), ("Raise demand", "+25% · Dec 1–24")]))
    return f'''<div class="df-view">
              <div class="df-view-h"><span class="df-tier">A</span><b>BLCK-SPRT-JRSY</b><small>Scenarios · projected stock, next 90 days</small></div>
              <div class="df-scs">{acts}</div>
              {inv_svg(base, alt=alt, safety=21 * 42, target=50 * 42, mark=24, label="PO-1042")}
              <div class="df-legend"><span class="l-ap">Projected stock today</span><span class="l-md">With the changes you are testing</span></div>
            </div>'''


IF_TAILOR = [
    ("Your supply chain, as it is",
     "From factory to origin storage, regional warehouses, fulfillment centers and channels, with the lead time of every route between them."),
    ("Your rules, built in",
     "Which stores get stock first, where to fall back when a location runs low and how backorders count, set once and applied every day."),
    ("Context without limits",
     "Promotions, ad campaigns, purchase timing and anything your team knows go into the projection, so risks reflect how your business works."),
]

IF_PLANS = [
    ("Managed Systems", "Your Flieber specialists keep lead times, safety stock and settings current, fill gaps in the data and flag the products at risk before they reach you."),
    ("Managed Planning", "Stock positions and risks assessed every cycle, with the biggest risks walked through with your team and in your S&amp;OP meetings."),
    ("Managed Operations", "The purchases and transfers you approve followed through to suppliers, freight and your warehouses, within the scope you set."),
]

IF_FEATURES = [
    ("Your whole supply chain, modeled", "Factory, origin and regional warehouses, fulfillment centers and channels, with the lead time of every route between them."),
    ("Everything that moves stock", "On-hand, inbound shipments, forecast demand, backorders and preorders, plus the promotions and campaigns your team plans."),
    ("Gaps found and filled", "Missing lead times or safety stock flagged and filled by the rules you agreed, and anything that needs a decision left for your review."),
    ("Only the risks that matter", "Stockouts, products below safety stock and overstock brought to you with the next action. Everything healthy stays out of your way."),
    ("Scenarios before commitments", "Add a purchase, delay a shipment or raise demand for a promotion, and see projected stock and lost sales before money goes out."),
    ("Your rules, built in", "Which stores get stock first, where to fall back when a location runs low and how backorders count, set once and applied every day."),
    ("Every change logged and reversible", "Scenarios, settings and rules changed on screen or from Claude, each logged with who and why, and undone in one click."),
    ("Specialists who keep it right", "Your Flieber specialists keep lead times and safety stock current, fill gaps and, with Managed Planning, walk through the biggest risks with your team."),
]

IF_FAQ = [
    ("What data does the projection use?",
     "On-hand stock at every location, inbound purchase and transfer orders, the demand forecast, backorders and preorders, plus the promotions, campaigns and context your team adds. AI brings what matters into the projection."),
    ("Which locations does Flieber cover?",
     "Every location in your supply chain that Flieber can see: origin and regional warehouses, 3PLs, Amazon fulfillment centers and the channels they serve, connected through native or assisted integrations."),
    ("What happens when data is missing?",
     "Flieber flags it. Missing lead times or safety stock are filled by the rules you agree with your Flieber specialists, and anything that needs a decision is left for your review."),
    ("Will I get flooded with alerts?",
     "No. Flieber cuts the noise and brings you only the products that need a decision, such as a stockout on the way or a product below safety stock, each with its next action. Healthy products stay out of your way."),
    ("How are promotions and ad campaigns handled?",
     "Add them as events for the period they cover, or test them as scenarios first. You see what they do to projected stock at every location before the campaign starts."),
    ("Can we test a change before acting on it?",
     "Yes. Add a purchase, delay a shipment or raise demand for a period, and see the effect on projected stock before anything is committed. Every change is logged and can be undone."),
    ("Does it show lost sales?",
     "Yes. Projected stockout dates come with the sales at stake, so you can weigh what a late shipment or a missed transfer would cost."),
    ("Does it recommend transfers between locations?",
     "Yes. When one location runs low and another has stock, Flieber recommends the transfer, checking that it doesn’t create a new risk at the origin."),
    ("Does it handle backorders and preorders?",
     "Yes. Backorder demand counts in inventory and replenishment calculations, with settings by product and store, and products sold before they arrive have their own plans."),
    ("What do my Flieber specialists do in inventory forecasting?",
     "With Managed Systems, they keep lead times, safety stock and settings current and fill gaps in the data. With Managed Planning, they also walk through the biggest risks with your team every cycle and in your S&amp;OP meetings."),
    ("Can I ask Claude about my stock?",
     "Yes. Connect Claude to your Flieber and ask which products need replenishing, where stock runs out first or what a delay would do. Changes made from Claude are logged like any other."),
]


def if_main() -> str:
    decisions = chips(["Replenishments", "Transfers", "Advertising", "Promotions", "Cash flow"])
    return f'''  <main id="main">
{hero("Product · Inventory forecasting", "See stockouts and overstock before they happen", "if-title",
      "Flieber projects stock for every product at every location, from your supplier to every channel, using everything that moves it: inbound shipments, forecast demand and the promotions and campaigns your team plans. Gaps in the data are flagged and filled by your rules, and only the risks that need a decision reach you.", True)}
{then_now("From checking stock to being told where it matters", "tn-title",
          ["Stock checked location by location in spreadsheets", "Missing lead times quietly breaking the numbers", "Promotions and campaigns planned without checking stock", "Problems found when the shelf is already empty"],
          ["Stock projected for every product at every location, every day", "Gaps flagged and filled by the rules you agreed", "Promotions, campaigns and purchases tested against stock before you commit", "Only the risks that need a decision reach you, while there’s time to act"])}
{split("how-it-works", "How it works", "Every product, at every location", "products-title",
       "Each product gets its days of cover, its status and the next action, location by location. Inventory sits at the center of every decision, from what to buy to what to promote.",
       if_products_view(), soft=True, extra=decisions)}
{split("supply-chain", "Your supply chain", "Modeled from your supplier to every channel", "net-title",
       "Every route has its lead time, every location its on-hand stock and every product its safety stock, target, MOQ and case pack, so the projection follows how stock really moves.",
       if_network_view(), flip=True)}
{split("flags", "Flags", "Gaps found before they distort a plan", "flags-title",
       "A missing lead time or safety stock quietly breaks a projection. Flieber flags each gap, fills it by the rules agreed with your team and leaves the rest for your review.",
       if_flags_view(), soft=True)}
{split("scenarios", "Scenarios", "Test a change before you commit", "sc-title",
       "Add a purchase, delay a shipment or raise demand for a promotion, and see what happens to projected stock before any money goes out. Every change is logged with who made it and why, and can be undone in one click.",
       if_scenario_view(), flip=True)}
{cards_section("tailored", "Tailored to your brand", "Built around how you operate", "tailor-title",
               "You don’t adapt to the software. Your inventory forecast follows your supply chain, your rules and everything your team knows.", IF_TAILOR, soft=True)}
{tail(IF_PLANS, IF_FEATURES, IF_FAQ, "See what inventory forecasting looks like for your brand", feat_h2="Software and specialists, watching your stock")}
  </main>'''


# ---------- /product/replenishment ----------

def rp_order_view() -> str:
    vars_ = [("MOQs", "all met"), ("Cartons", "full cartons"), ("Container", "40' HC · 96% full"), ("Price breaks", "$4.50 tier reached"),
             ("Landed cost", "$47,750"), ("Cash out", "Dec 30% · Feb 70%"), ("Approvals", "Ops ✓ · Finance ✓")]
    rows = "".join(f'<div><small>{a}</small><b>{b}</b></div>' for a, b in vars_)
    return f'''<div class="df-view">
              <div class="df-view-h"><b>Supplier 1 · Dec 2026</b><small>14 products · one purchase order</small><span class="df-ok" style="margin-left:auto">Ready to send</span></div>
              <div class="df-vars">{rows}</div>
            </div>'''


def rp_rules_view() -> str:
    rules = [("Supplier 1", "every 4 weeks · cover 120 days · full cartons · round up to MOQ if within 10%"),
             ("Supplier 2", "every 6 weeks · cover 90 days · full containers"),
             ("3PL US → FBA US", "weekly · by the pallet")]
    toasts = [("Draft ready", "Supplier 1 · Dec 2026 · 14 products", "Flieber"), ("Draft ready", "3PL US → FBA US · 5 pallets + 1 by air", "Slack"),
              ("Draft ready", "Supplier 2 · Jan 2027 · 1 container", "Email"), ("2 items need you", "Supplier 1 · Dec 2026", "Claude")]
    r = "".join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in rules)
    t = "".join(f'<div class="df-toast"><span><b>{a}</b><small>{b}</small></span><em>{c}</em></div>' for a, b, c in toasts)
    return f'''<div class="df-view">
              <div class="df-view-h"><b>Your buying rules</b><small>in your own words</small></div>
              <div class="df-rules">{r}</div>
              <div class="df-toasts">{t}</div>
            </div>'''


def rp_exceptions_view() -> str:
    alerts = [("Order by Dec 2, 2026", "in 3 days", ""),
              ("ALMN-CRON-LUGG below MOQ 500", "no rounding rule · round up: +$1,440, +32 days of cover", "Round up"),
              ("Container 78% full · 40' HC", "top up with 3 products → 96%", "Top up"),
              ("BLCK-CFEE-MAKR · +120 units", "reaches $4.50 · saves $1,140", "Add 120")]
    rows = "".join(f'<div><span><b>{a}</b><small>{b}</small></span>{f"<em class=\"df-btn y\">{c}</em>" if c else ""}</div>' for a, b, c in alerts)
    return f'''<div class="df-view">
              <div class="df-view-h"><b>Supplier 1 · Dec 2026</b><small>drafted by rule · only the exceptions need you</small></div>
              <div class="df-alerts">{rows}</div>
            </div>'''


def rp_cash_view() -> str:
    cash = [("Dec", 14.6, 11.2), ("Jan", 38.2, 22.4), ("Feb", 61.4, 40.1), ("Mar", 22.0, 30.3), ("Apr", 18.5, 21.0)]
    w, h, top = 300, 120, 66
    bw = (w - 20) / len(cash)
    bars = ""
    for i, (m, a, b) in enumerate(cash):
        x0 = 10 + i * bw
        for j, v in enumerate((a, b)):
            y = h - 18 - v / top * (h - 30)
            bars += f'<rect class="{"df-c1" if j == 0 else "df-c2"}" x="{x0 + 8 + j * 18:.1f}" y="{y:.1f}" width="16" height="{h - 18 - y:.1f}" rx="2"/>'
        bars += f'<text x="{x0 + bw / 2:.1f}" y="{h - 4}" text-anchor="middle" class="df-t">{m}</text>'
    stages = "".join(f"<span{' class=\"on\"' if i < 4 else ''}>{s}</span>" for i, s in enumerate(["Draft", "In review", "Ops", "Finance", "Approved"]))
    return f'''<div class="df-view">
              <div class="df-view-h"><b>Cash out by month</b><small>$ thousands · purchases planned vs budget</small></div>
              <svg viewBox="0 0 {w} {h}" fill="none" aria-hidden="true">{bars}<path d="M10 {h - 18} H{w - 10}" class="df-base"/></svg>
              <div class="df-legend"><span class="l-c1">Planned purchases</span><span class="l-c2">Budget</span></div>
              <div class="df-stg">{stages}</div>
            </div>'''


RP_TAILOR = [
    ("Buying rules in your words",
     "Buying cycles, coverage and rounding rules for each supplier and route, written the way your team already talks about them, and applied every cycle."),
    ("MOQs as they really work",
     "Minimums combined across products, case packs, cartons, pallets and containers, with price breaks and freight weighed before an order is drafted."),
    ("Your approval process",
     "Your own stages, from draft to operations and finance to approved, so every order follows the path your team already uses before money goes out."),
]

RP_PLANS = [
    ("Managed Systems", "Your Flieber specialists keep lead times, MOQs, case packs and buying rules current, so every plan Flieber drafts starts from the right settings."),
    ("Managed Planning", "Purchase and transfer recommendations prepared with your team every week, trade-offs explained and approved plans turned into purchase-order files."),
    ("Managed Operations", "The orders you approve placed and followed with suppliers, forwarders and your warehouse until they arrive, within the scope you set."),
]

RP_FEATURES = [
    ("Buying rules in your words", "Cycles, coverage and rounding for each supplier and route, written the way your team talks about them and applied every cycle."),
    ("Drafts on every cycle", "Plans drafted on schedule and announced in Flieber, Slack, email or Claude, so the work is ready before your team sits down."),
    ("Every constraint weighed", "MOQs combined across products, case packs, cartons, pallets and containers, price breaks, freight and tariffs, before a line is drafted."),
    ("Only the exceptions", "A product below its MOQ, a container not yet full, a price break within reach, each brought to you with the option and what it costs."),
    ("Cash before commitment", "Planned purchases compared with your budget month by month, with quantities fitted to your cash limits before anything is approved."),
    ("Transfers in your format", "Transfers to FBA and other fulfillment locations planned by product and location, by pallet, carton or the format you ship in."),
    ("Your approval stages", "From draft to review, operations and finance to approved: the path your team already uses, before any money goes out."),
    ("Specialists who keep it right", "Your Flieber specialists keep lead times, MOQs and rules current. With Managed Planning they build plans with your team, and with Managed Operations they place approved orders."),
]

RP_FAQ = [
    ("Does Flieber send orders without us?",
     "No. Flieber drafts the plans and your team approves every order. With Managed Operations, your Flieber specialists place the orders you approve and follow them through."),
    ("How are the buying rules set?",
     "In your own words, supplier by supplier and route by route: how often you buy, how many days you cover and how quantities are rounded. Your Flieber specialists set them up with you and keep them current."),
    ("Where do I find the drafts?",
     "In Flieber, with a notice in Slack, by email or in Claude, depending on where your team works. Each draft says what it covers and what needs your attention."),
    ("What counts as an exception?",
     "Anything that doesn’t follow your rules on its own: a product below its MOQ with no rounding rule, a container not yet full, a price break within reach. Each comes with the option and its cost."),
    ("Can it handle combined MOQs and containers?",
     "Yes. Minimums can be combined across products, and orders are fitted to case packs, cartons, pallets and container capacity, with price breaks and freight weighed in."),
    ("Can we plan within a cash budget?",
     "Yes. Purchases are planned against your cash by month, and quantities can be fitted to budget and cash-flow limits before anything is approved."),
    ("Can it plan several months of orders at once?",
     "Yes. A long buying horizon is split into seasonally weighted orders, with cartons, MOQs and lead times applied and periods already covered by stock left at zero."),
    ("Does it plan transfers to Amazon too?",
     "Yes. Transfers from your warehouses or 3PLs to fulfillment locations such as FBA are planned by product and location, in the format you ship in."),
    ("What do my Flieber specialists do in replenishment?",
     "With Managed Systems, they keep lead times, MOQs, case packs and buying rules current. With Managed Planning, they build purchase and replenishment plans with your team every week and turn approved plans into purchase-order files. With Managed Operations, they place the orders you approve and follow up with suppliers."),
    ("Can I ask Claude to draft an order?",
     "Yes. Ask which products need replenishing this week and create the order from the answer. It lands in Flieber as a draft and follows your approval stages like any other."),
]


def rp_main() -> str:
    juggle = chips(["MOQs", "Cartons", "Containers", "Price breaks", "Freight", "Tariffs", "Cash", "Approvals"])
    return f'''  <main id="main">
{hero("Product · Replenishment", "Know what to buy, how much and when", "rp-title",
      "Flieber drafts purchase and transfer plans on every cycle, by buying rules written in your own words, weighing MOQs, cartons, containers, price breaks, freight, lead times and cash. Lines that follow your rules are ready, only the exceptions reach your team, and nothing goes out without your approval.", True)}
{then_now("From rebuilding every order to approving the exceptions", "tn-title",
          ["Every order rebuilt in a spreadsheet each cycle", "MOQs, cartons, containers and cash checked by hand", "Every line reviewed, even the obvious ones", "Approvals chased by email"],
          ["Plans drafted by your rules on every cycle, announced where you work", "Constraints, price breaks and cash weighed before a draft", "Only the exceptions reach your team, each with its option and cost", "Each plan moves through your approval stages before an order goes out"])}
{split("how-it-works", "How it works", "Every order weighs everything at once", "order-title",
       "One purchase order has to meet minimums, fill cartons and containers, reach price breaks, cover freight and tariffs, fit your cash and pass your approvals. Flieber weighs all of it before an order is drafted.",
       rp_order_view(), soft=True, extra=juggle)}
{split("rules", "Every cycle", "Plans drafted by your rules, on schedule", "rules-title",
       "Your buying rules are written in your own words, supplier by supplier and route by route. On every cycle, Flieber drafts the plans and lets you know in Flieber, Slack, email or Claude.",
       rp_rules_view(), flip=True)}
{split("exceptions", "Exceptions", "Your team reviews only what needs a decision", "exc-title",
       "Lines that follow your rules are ready. What doesn’t fit, a product below its MOQ, a container not yet full, a price break within reach, comes to your team with the option and its cost.",
       rp_exceptions_view(), soft=True)}
{split("cash", "Cash and approvals", "Every plan checked against your cash before money goes out", "cash-title",
       "Planned purchases are compared with your budget month by month, and each plan moves through your approval stages before an order is sent.",
       rp_cash_view(), flip=True)}
{cards_section("tailored", "Tailored to your brand", "Built around how you buy", "tailor-title",
               "You don’t adapt to the software. Your replenishment follows your suppliers, your constraints and your approval process.", RP_TAILOR, soft=True)}
{tail(RP_PLANS, RP_FEATURES, RP_FAQ, "See what replenishment looks like for your brand", feat_h2="Software and specialists, preparing every order")}
  </main>'''


# ---------- /product/workflows ----------

WF_WHERE = [
    ("Orders sent to suppliers",
     "Approved purchase orders sent to each supplier in their own format, by email, file or Google Sheet, and pushed into NetSuite or other ERPs."),
    ("Inbound shipments created",
     "Approved transfers become inbound shipments in Amazon and in your 3PL and warehouse systems, then followed through delivery."),
    ("Alerts where your team works",
     "Scheduled checks for stockout risk, excess inventory and orders due, delivered by email, Slack, Microsoft Teams or Google Sheets."),
]


def wf_view() -> str:
    steps = [("Every Monday · 8 am", "Draft the transfers from 3PL US to FBA US"), ("Check", "Full pallets · ground unless a product runs out first"),
             ("Ask for approval", "Maya Chen, in Slack"), ("When approved", "Create the inbound shipment in Amazon"), ("Then", "Follow it to delivery and flag any delay")]
    rows = "".join(f'<div class="df-wf{" stop" if i == 2 else ""}"><small>{a}</small><b>{b}</b></div>' for i, (a, b) in enumerate(steps))
    return f'''<div class="df-view">
              <div class="df-view-h"><b>Weekly FBA transfers</b><small>a workflow described in plain language</small></div>
              <div class="df-wfs">{rows}</div>
            </div>'''


def wf_mcp_view() -> str:
    return '''<div class="df-view df-chat">
              <div class="df-view-h"><b>Flieber</b><small>connected to your other systems</small></div>
              <p class="df-u">BLCK-SPRT-JRSY will run out on FBA US before the next shipment lands. Pause its ad campaign until Dec 18?</p>
              <p class="df-a">Waiting for your approval. Once approved, the campaign is paused in your ads tool and resumes when stock is back.</p>
              <div class="df-act"><span>Nothing changes until your team approves</span><em class="df-btn">Not now</em><em class="df-btn y">Approve</em></div>
            </div>'''


WF_PLANS = [
    ("Managed Systems", "Your Flieber specialists build your workflows, keep them running as your systems change and follow every failed sync or missed step until it’s fixed."),
    ("Managed Planning", "Exceptions monitored and planning reviews held on the rhythm your business needs, with new workflows added where they save the most time."),
    ("Managed Operations", "Workflow automations for execution, from purchase orders and supplier follow-ups to freight and logistics to your warehouse."),
]

WF_FEATURES = [
    ("Orders where they land", "Purchase orders sent into each supplier’s system or by email, file or Google Sheet in their format, and into NetSuite or other ERPs."),
    ("Shipments created and followed", "Inbound shipments created in Amazon and in your 3PL and warehouse systems from the approved plan, then followed through delivery."),
    ("Alerts where you work", "Stockout risk, excess inventory and orders due, by email, Slack, Microsoft Teams or Google Sheets, and only when something needs attention."),
    ("Jobs in plain language", "Describe a recurring job the way you would to a colleague, and Flieber runs it on schedule across its data and your connected apps."),
    ("Action in other systems", "Through MCP, a stock risk can become a paused ad campaign, a price update or a supplier confirmation, always with your approval."),
    ("Approval where you want it", "Each workflow stops for approval wherever your team chooses. Routine steps can run on their own, and purchase orders can wait for you."),
    ("Efficiency that accrues", "Each new situation becomes a workflow, so it never has to be handled by hand again, and the work saved builds up every cycle."),
    ("Specialists who design them", "Your Flieber specialists design the workflows that save your team the most time, keep them running as your systems change and add automations for execution with Managed Operations."),
]

WF_FAQ = [
    ("What needs approval?",
     "You decide. Each workflow stops for approval wherever your team wants it to, and nothing it would change moves until someone approves."),
    ("Which systems can workflows reach?",
     "Your suppliers by email, file or Google Sheet, NetSuite and other ERPs, Amazon, your 3PL and warehouse systems, the tools your team uses for alerts, and any system with an MCP server."),
    ("Can a workflow act outside inventory?",
     "Yes. Inventory shapes your ads, promotions and cash flow, so a workflow can pause a campaign for a product about to run out or confirm a date with a supplier, always with your approval."),
    ("Can a workflow read supplier emails?",
     "Yes, through a connected Gmail or Outlook. For example, when a supplier confirms a new delivery date or quantity, Flieber compares it with the purchase order and asks you before updating it."),
    ("Do workflows run on a schedule?",
     "Yes. A workflow can run every morning, every Monday or whenever a condition is met, across Flieber’s data and your connected apps."),
    ("What happens when a sync or a step fails?",
     "Your Flieber specialists follow it until it’s fixed, as part of Managed Systems. Failed steps are not left for your team to chase."),
    ("Do we need to build the workflows ourselves?",
     "No. Describe the job in plain language. Your Flieber specialists help design the workflows that save your team the most time and keep them running as your systems change."),
    ("What do my Flieber specialists do in workflows?",
     "With Managed Systems, they keep your workflows running and follow failed steps until they’re fixed, and design new workflows with your team. With Managed Operations, they add workflow automations for execution, from purchase orders to logistics."),
]


def wf_main() -> str:
    where = "\n".join(card(t, b) for t, b in WF_WHERE)
    return f'''  <main id="main">
{hero("Product · Workflows", "From approved decision to done", "wf-title",
      "Once your team approves a decision, Flieber carries it into the systems where it lands: your suppliers, your ERP, Amazon, your 3PLs and any system with an MCP server. Each new recurring job becomes a workflow, so it never has to be done by hand again, and each one stops for approval where you want it.", False,
      alt_href="#where", alt="See where decisions go")}

{then_now("From retyping decisions to seeing them done", "tn-title",
          ["Orders retyped into supplier emails and portals", "Shipments created by hand in Amazon and 3PLs", "Updates chased by email and spreadsheets", "The same manual job repeated every cycle"],
          ["Approved orders sent in each supplier’s own format", "Inbound shipments created from the approved plan", "Alerts and updates delivered where your team works", "Each new recurring job turned into a workflow, done by hand only once"])}

    <section class="section section-soft" id="where" aria-labelledby="where-title">
      <div class="wrap">
{head("Where decisions go", "Approved in Flieber, done where it lands", "where-title", "The work after a decision is where time goes: sending orders, creating shipments, chasing updates. Workflows take it on, on your terms.")}
        <div class="pv-3 pv-row pv-span2 reveal-stagger">
{where}
        </div>
      </div>
    </section>
{split("how-it-works", "In plain language", "Describe the job, set where it stops", "wf2-title",
       "Write a recurring job the way you would explain it to a colleague. Flieber runs it on schedule, across its own data and your connected apps, and stops for approval where you asked it to.",
       wf_view())}
{split("other-systems", "Other systems", "Act where the decision lands", "mcp-title",
       "Inventory shapes your ads, promotions and cash flow. Flieber connects to any system with an MCP server, so a stock risk can become a paused campaign or a supplier confirmation, always with your approval.",
       wf_mcp_view(), soft=True, flip=True)}
{tail(WF_PLANS, WF_FEATURES, WF_FAQ, "See which workflows would save your team the most time", feat_h2="Software and specialists, getting it done")}
  </main>'''


# ---------- /features ----------
# Built from the feature data in site_content.py (GROUPS, FAQ) and work_content.py (prompt ideas), with the brief's
# fixes applied here: no free trial, no Self-Serve, no data layer sold on its own, no "dashboards" or "reports",
# native integrations only from the brief's list.

def _load_content():
    import sys
    sys.path.insert(0, str(ROOT / "scripts"))
    import site_content as C  # noqa: E402
    import work_content as W  # noqa: E402
    return C, W


ACCESS_TAG = {"read": "Read", "write": "Write", "read_write": "Read and write", None: None}

FEAT_OVERRIDE = {  # title: (new title, new description)
    "Connect your sales channels and inventory": ("Every source, structured or not",
        "Native integrations with Amazon, Shopify, Walmart, NetSuite, Flexport and Google Sheets, assisted integrations for the rest, and the spreadsheets, decks and notes your team shares. AI turns all of it into context your platform plans from."),
    "Data health": ("Data that fixes itself",
        "Issues, gaps and anomalies are found automatically. The fixes Flieber can make are applied, and only what needs a person is flagged."),
    "Uploads and Google Sheets": ("Bulk changes, previewed",
        "Update catalog, forecasts, shipments, bundles and wholesale data from a file, a Google Sheet or a request in plain language, with a preview before anything is saved."),
    "Reports and dashboards": ("Answers on demand",
        "Ask for sales by product and channel, inventory value, projected revenue or forecast performance in plain language, and get the answer, with live alerts and scheduled delivery."),
    "Cross-channel SKU mapping": ("Cross-channel SKU mapping",
        "Listings matched across channels to one product automatically, so every channel plans as one. Your Flieber specialists keep the matches current."),
    "Product configuration and classification": ("Products ranked by what matters",
        "Status, attributes, costs, prices and packaging units, with ABCD tiers by sales, units or profit on your thresholds, so attention goes where it pays."),
    "Supply chain map": ("Supply chain map",
        "Suppliers, warehouses, 3PLs and channels, with fallback locations, transfer routes, lead times and ordering cadence, so every plan follows how stock really moves."),
    "Forecast overrides and uploads": ("Your team’s knowledge in the forecast",
        "Add what no system knows, a retailer’s promotion, a launch, a target, by product, store, channel or group, or import your own forecasts. Every change logged with who and why."),
    "Planning parameters": ("Planning rules",
        "Safety stock, target cover, overstock thresholds, lead times and order frequency, written as rules for products, categories and channels and kept current by your Flieber specialists."),
    "Organizations and users": ("Organizations and users",
        "Manage several organizations from one place, with unlimited users and Admin and Member roles."),
    "AI demand forecasts": ("AI demand forecasts",
        "Product and channel forecasts across marketplaces, DTC and wholesale, from proprietary and industry-standard models tested on your own sales. Flieber’s proprietary models were developed with Nixtla and are 36% more accurate than our previous portfolio of 16 forecasting models, tested on 46,000 products."),
    "Targets and new products": ("Targets and new products",
        "Growth percentages, unit or revenue targets across selected products. New products are forecast from the closest matches in your portfolio, found by a tool that weighs 8 parameters, or from a curve you set."),
    "Forecast accuracy and bias": ("Forecast accuracy and bias",
        "Error and bias by month, with past forecast versions kept so predictions can be compared with what actually sold. Analyses of whether reviews improved the forecast on request."),
    "Purchase orders to ERPs": ("Purchase orders to ERPs",
        "Approved purchase orders pushed into NetSuite, or into other ERPs through assisted integrations."),
    "Alerts and scheduled reports": ("Alerts and scheduled updates",
        "Scheduled checks for stockout risk, excess inventory and orders due, delivered by email, Slack, Microsoft Teams or Google Sheets."),
    "Flieber app": ("Your Flieber app", "Your own Flieber, with your logo and colors: planning screens, saved views and exports to CSV."),
    "Ask in plain language": ("Ask in plain language",
        "Ask questions about your data and get answers, tables and charts. Save them, refresh them and keep the conversation going."),
}

GROUP_TEXT = {  # id: (label, h2, lead, link)
    "data-layer": ("Data and context", "Your data and context, consolidated and current",
                   "Every source makes your decisions better: your systems, plus the spreadsheets, decks and notes your team shares and what the web says about your brand. AI brings what matters from each one into your forecasts and plans.", None),
    "demand-forecasting": ("Demand forecasting", "Forecast what would have sold, not just what did",
                           "Every model tested on your own sales, your team’s context built in as it happens and every change reversible.", "product/demand-forecasting/"),
    "inventory-forecasting": ("Inventory forecasting", "See stockouts and overstock before they happen",
                              "Stock projected for every product at every location, from your supplier to every channel, with risks brought to you while there’s still time to act.", "product/inventory-forecasting/"),
    "replenishment": ("Replenishment", "Know what to buy, how much and when",
                      "Plans drafted by your rules on every cycle, within your constraints and cash. Your team reviews only the exceptions.", "product/replenishment/"),
    "workflows": ("Workflows", "From approved decision to done",
                  "Approved decisions carried into suppliers, ERPs, Amazon, 3PLs and your own tools, with approval wherever you want it.", "product/workflows/"),
    "access": ("Ways to work", "Use it your way",
               "Your team and your Flieber specialists work in the same platform, on screen, in plain language or from the AI tools you already use.", None),
}

FAQ_DROP = {"Can I buy only the data layer?"}
FAQ_OVERRIDE = {
    "Does Flieber correct sales history for stockouts?":
        "Yes. History distorted by stockouts, spikes and promotions is corrected before forecasting, and the actual sales stay visible next to it for your review.",
    "Can Flieber send purchase orders to my ERP?":
        "Yes, to NetSuite, and to other ERPs through assisted integrations, following your approval rules.",
    "Will Flieber change anything without my approval?":
        "No, unless you choose otherwise. Every change Flieber makes, in Flieber or in your other systems, waits for your approval by default. For scheduled workflows you can let routine updates run on their own and keep approval on purchase orders.",
}


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _esc(text: str) -> str:
    import html as _h
    return _h.escape(text, quote=False).replace("'", "’")



CONTRASTS = [
    ("Tailored to you",
     "One tool for every customer. You adapt to the software and fill the gaps with spreadsheets.",
     "A platform tailored to your needs, use cases and preferences, and adjusted to how your company operates. The software adapts to you."),
    ("Context without limits",
     "Plans built only from structured data: sales, inventory and orders.",
     "AI reads what was unusable before, from spreadsheets, decks and notes to past decisions and what the web says about your brand, and finds the connections that shape your demand and supply."),
    ("Efficiency that accrues",
     "The same exceptions handled by hand, cycle after cycle.",
     "Each new situation becomes an automation, so it never has to be handled by hand again. Efficiency builds on itself every cycle."),
    ("Only what matters",
     "Screens full of numbers your team has to sift to find what needs attention.",
     "Flieber cuts the noise and highlights only what needs your review, so your team focuses on what really matters."),
    ("Specialists, not tickets",
     "A support queue and a long wait on someone else’s roadmap when you need something new.",
     "Specialists who help your team take inventory planning to the next level, with what works across more than 1,000 brands."),
    ("Intelligence that compounds",
     "Knowledge that lives in a few people’s heads and leaves when they do.",
     "Every decision and its reason kept, so each cycle starts from what was learned."),
]


def contrasts_html() -> str:
    rows = "".join(f'''
          <div class="pv-cx-r"><b class="pv-cx-t">{t}</b><p class="pv-cx-o">{o}</p><p class="pv-cx-n">{n}</p></div>''' for t, o, n in CONTRASTS)
    return f'''
    <section class="section" id="what-changed" aria-labelledby="changed-title">
      <div class="wrap">
{head("What changed", "Not another planning tool", "changed-title", "For years, planning software was built to fit every customer the same way. Here is what is different about your Flieber.")}
        <div class="pv-cx reveal">
          <div class="pv-cx-r pv-cx-hd" aria-hidden="true"><span></span><span>Software built for everyone</span><span>Your Flieber</span></div>{rows}
        </div>
      </div>
    </section>
'''


def features_main():
    C, W = _load_content()
    out = [f'''  <main id="main">

    <section class="page-head pv-phead feat-head" aria-labelledby="features-title">
      <div class="wrap">
        <div class="section-head" style="margin-bottom:0">
          <span class="kicker">Features</span>
          <h1 class="h1" id="features-title">Everything your Flieber platform does</h1>
          <p class="lead">Your Flieber is tailored to your brand, and it starts from the same foundation as every other: your data and context, four modules and the ways your team and your AI tools work with them. Your Flieber specialists set it up around how you operate and keep it right as your business changes.</p>
          <div class="pv-actions">
            <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>
            <a class="pv-alt" href="#capabilities">Jump to the capabilities</a>
          </div>
        </div>
      </div>
    </section>
''']
    out.append(contrasts_html())
    nav = "".join(f'<a href="#{g["id"]}">{_esc(GROUP_TEXT[g["id"]][0])}</a>' for g in C.GROUPS)
    groups = []
    for g in C.GROUPS:
        label, h2, lead, link = GROUP_TEXT[g["id"]]
        cards = []
        for title, desc, access, avail in g["features"]:
            t2, d2 = FEAT_OVERRIDE.get(title, (title, desc))
            tags = [x for x in (ACCESS_TAG[access], "On request" if avail == "on_request" else None) if x]
            tag_html = f'\n                <p class="feat-tag">{" · ".join(tags)}</p>' if tags else ""
            ucs = [u for u in C.USE_CASES if _slug(title) in u["features"]]
            uc_html = "".join(f'\n                <p class="feat-uc"><a href="../use-cases/{u["slug"]}/">Use case: {_esc(u["name"])} {ARROW}</a></p>' for u in ucs)
            cards.append(f'''              <article class="feat-card" id="{_slug(title)}">
                <h4 class="h3">{_esc(t2)}</h4>
                <p>{_esc(d2)}</p>{tag_html}{uc_html}
              </article>''')
        more = (f'<a class="link-arrow" href="../{link}">{_esc(label)} {ARROW}</a>' if link else "")
        groups.append(f'''
          <div class="cap-group" id="{g["id"]}">
            <div class="cap-group-h">
              <h3 id="{g["id"]}-title">{_esc(label)}</h3>
              <p>{_esc(lead)}</p>{more}
            </div>
            <div class="feat-grid">
{chr(10).join(cards)}
            </div>
          </div>''')
    out.append(f'''
    <section class="section section-soft cap-sec" id="capabilities" aria-labelledby="cap-title">
      <div class="wrap">
{head("Capabilities", "What your Flieber does, module by module", "cap-title", "Features marked “on request” are switched on for your account when you need them. Read and Write show what your AI tools can do through MCP.")}
        <div class="cap-layout">
          <nav class="cap-nav" aria-label="Capabilities by module">{nav}</nav>
          <div class="cap-body">{"".join(groups)}
          </div>
        </div>
      </div>
    </section>
''')
    examples = "\n".join(f'          <li><a class="feat-q" href="../{W.PAGE["slug"]}/#{i}">“{_esc(W.BY_ID[i]["prompt"])}”</a></li>' for i in W.FEATURES)
    faq_items = [(q, FAQ_OVERRIDE.get(q, a)) for q, a in C.FAQ if q not in FAQ_DROP]
    faq = faq_html([(_esc(q), _esc(a)) for q, a in faq_items])
    out.append(f'''
    <section class="section" id="control-and-approval" aria-labelledby="approval-title">
      <div class="wrap">
{head("Approval", "Your team decides. Flieber prepares the work", "approval-title")}
        <p class="feat-approval">Every change Flieber makes, in Flieber or in your other systems, waits for your team’s approval by default: you see a preview and confirm. When you ask for a change in a conversation, Flieber always shows the preview first. For scheduled workflows you choose: let a weekly export or a data update run on its own, and keep approval on purchase orders. Your Flieber specialists review plans with your team before money goes out, and nothing they prepare moves without your approval.</p>
      </div>
    </section>

    <section class="section section-soft" id="examples" aria-labelledby="examples-title">
      <div class="wrap">
{head("Examples", "What Flieber can do, whoever asks", "examples-title", "Requests brands run every day. Your team can ask Flieber directly, or your Flieber specialists can set them up for you. Each one uses the features above.")}
        <ol class="feat-examples reveal">
{examples}
        </ol>
        <p class="feat-note">Some need a connection or a workflow set up for your account. A specialist can show which ones run on your setup today.</p>
        <p class="link-row"><a class="link-arrow" href="../{W.PAGE["slug"]}/">More prompt ideas {ARROW}</a></p>
      </div>
    </section>

    <section class="section" id="questions" aria-labelledby="faq-title">
      <div class="wrap">
{head("Questions", "Does Flieber support...", "faq-title")}
        <div class="faq reveal">
{faq}
        </div>
      </div>
    </section>
{final("See what your Flieber platform would look like", "final-title")}
  </main>''')
    return "".join(out), [(q, a) for q, a in faq_items]


# ---------- /use-cases/* (Nov 30): same pattern as the product pages ----------
# Steps, prompts and modules come from site_content.USE_CASES; leads, then and now, specialists and fixed answers are here.

UC = {
    "amazon-fba-replenishment": dict(
        lead="Keep FBA stocked without living in Seller Central. Flieber forecasts your Amazon demand, drafts what to send to FBA and AWD from your warehouses and 3PLs, creates the FBA inbound shipments once you approve and follows them to delivery.",
        then=["Seller Central checked product by product", "Transfers rebuilt in a spreadsheet every week", "Shipments created and chased by hand"],
        now=["Amazon demand forecast from history corrected for stockouts", "Transfers drafted every cycle within case packs and lead times", "Inbound shipments created from the approved plan and followed to delivery"],
        spec="Your Flieber specialists keep your FBA rules, case packs and lead times current, and with Managed Planning review the weekly transfers with your team."),
    "claude-amazon-shopify-inventory": dict(
        h1="Ask Claude about your Amazon and Shopify inventory",
        lead="Ask Claude what’s running low, what to reorder and what a decision does to cash, and get answers from your Flieber: current data, mapped across Amazon, Shopify and every other channel. Your team can ask, and so can your Flieber specialists. ChatGPT and other AI tools connected through MCP work the same way.",
        then=["Exports from each channel pasted into a chat", "Answers built on data nobody mapped or checked", "Every action carried out by hand afterwards"],
        now=["Claude connected to your Flieber once, with no code", "Answers from current data, mapped across every channel", "Purchase orders or FBA shipments requested in the chat, under your approval rules"],
        points={0: "Connect once through Flieber’s MCP server, with no code", 1: "Claude works from data mapped across every channel, not raw exports"},
        faq={1: ("How long does it take to connect?", "A few minutes. The steps are on the MCP page.")},
        spec="Your Flieber specialists use the same connection to prepare plans and answers for your team, so everyone works from the same platform."),
    "shopify-inventory-forecasting": dict(
        lead="Shopify sales rarely tell the whole story. Flieber forecasts each Shopify product together with Amazon, wholesale and every other channel drawing on the same stock, and flags where you’ll run out while there’s still time to act.",
        then=["Shopify planned on its own, apart from Amazon and wholesale", "Forecasts pulled down by past stockouts", "Regional stock split by guesswork"],
        now=["Shopify forecast with every channel drawing on the same stock", "History corrected for stockouts and promotions", "One store routed into regional markets, each with its own warehouse"],
        points={0: "One-click native Shopify connection"},
        faq={0: ("Does Flieber connect natively to Shopify?", "Yes, with a one-click native connection.")},
        spec="Your Flieber specialists keep your Shopify mapping, regions and warehouses current, and review the biggest risks with your team."),
    "kits-and-bundles": dict(
        then=["Bundle sales tracked apart from their components", "Components running out without warning", "Assembly planned by hand"],
        now=["Bundle demand converted into component needs automatically", "Each component planned with its own demand plus the bundles’", "Components bought, finished goods transferred"],
        spec="Your Flieber specialists map your bundles to their components and keep them current as your catalog changes."),
    "wholesale-edi-demand-planning": dict(
        lead="Wholesale orders arrive in large, irregular batches that can drain the stock your DTC and marketplace channels depend on. Flieber plans wholesale in the same plan as every other channel, so you see what each order does to the rest of your stock.",
        then=["Wholesale orders in a separate spreadsheet", "Big orders draining DTC and Amazon stock by surprise", "Wholesale forecasts never checked against what shipped"],
        now=["Wholesale in the same plan as every other channel", "Wholesale orders counted as allocated, so no channel plans on promised units", "Forecasts reconciled against what actually shipped"],
        points={0: "Bring in wholesale orders through Google Sheets, file uploads or SPS Commerce EDI, an assisted integration"},
        faq={0: ("Does Flieber connect to SPS Commerce?", "Yes, as an assisted integration your Flieber specialists set up.")},
        spec="Your Flieber specialists set up your wholesale feeds and review big orders with your team before they put other channels at risk."),
    "multi-warehouse-3pl-inventory": dict(
        then=["Each warehouse planned in its own sheet", "Transfers that fix one location and break another", "Orders split across warehouses by guesswork"],
        now=["Stock projected for every warehouse and 3PL in one plan", "Transfers checked against the origin before they’re suggested", "Orders routed to the regions or warehouses you choose"],
        points={0: "Connect 3PLs such as ShipBob, ShipHero and Extensiv through assisted integrations"},
        faq={0: ("Which 3PLs does Flieber connect to?", "More than 20, including ShipBob, ShipHero, Extensiv, Flexport and ShipMonk, as assisted integrations. The full list is on the integrations page.")},
        spec="Your Flieber specialists connect your 3PLs, keep routes and lead times current, and with Managed Operations follow logistics through to the warehouse."),
    "purchase-order-automation": dict(
        lead="Flieber drafts what to buy from each supplier, with MOQs, case packs and lead times applied, and once you approve, sends the purchase orders where they need to go: your ERP, or straight to the supplier in their own format.",
        then=["Purchase orders rebuilt from a spreadsheet every cycle", "Retyped into the ERP and each supplier’s portal", "Approvals chased by email"],
        now=["Purchase orders drafted by supplier and date, with costs", "Approved orders sent to your ERP or each supplier in their own format", "Every order follows your approval rules"],
        points={1: "Push approved purchase orders into NetSuite, or into other ERPs through assisted integrations"},
        faq={1: ("Which ERPs does Flieber push purchase orders into?", "NetSuite, and other ERPs through assisted integrations.")},
        spec="With Managed Planning, approved plans are turned into purchase-order files. With Managed Operations, your Flieber specialists place the orders you approve and follow up with suppliers."),
    "ai-demand-forecasting": dict(
        lead="When a product stocks out, its sales history shows what you sold, not what you could have sold. Flieber corrects history for stockouts, spikes and promotions, then tests proprietary and industry-standard models on your own sales for each product and channel.",
        then=["History pulled down by stockouts and spikes", "One model for every product", "Promotions and launches added by hand, if at all"],
        now=["History corrected, with actual sales kept visible", "The best model for each product and store", "Promotions and launches picked up from the plans and decks your team shares"],
        points={3: "Your team’s knowledge added for promotions, launches and targets"},
        faq={0: ("How accurate are Flieber’s forecasts?", "Flieber’s proprietary models were developed with Nixtla and are 36% more accurate than our previous portfolio of 16 forecasting models, tested on 46,000 products. Each product and store uses whichever model, proprietary or industry standard, has the lowest error on your own sales.")},
        spec="Your Flieber specialists review forecast drift once you approve and, with Managed Planning, review forecasts with your team every cycle."),
    "moq-container-planning": dict(
        then=["Minimums and case packs applied by hand", "Containers filled by trial and error", "Budget checked after the order is built"],
        now=["MOQs and case packs applied to every recommendation", "Orders fitted to container capacity", "Quantities fitted to budget and cash before you approve"],
        spec="Your Flieber specialists keep supplier minimums, case packs and container rules current, combined across products where your suppliers allow."),
    "backorders-preorders": dict(
        then=["Backorders tracked outside the plan", "Reorders that ignore units already sold", "Preorders planned by hand"],
        now=["Backorder demand counted in inventory and replenishment", "Reorders that cover what’s already sold", "Preorders planned against incoming stock"],
        spec="Your Flieber specialists set backorder rules by product and store with your team and keep them current."),
}

MOD_LINK = {"data-layer": ("../../features/#data-layer", "Data and context", "Every source your brand has, with AI bringing what matters into your decisions."),
            "mcp": ("../../mcp/", "MCP and AI agents", "Connect Claude, ChatGPT and other AI tools to your Flieber.")}


def uc_main(u) -> str:
    x = UC[u["slug"]]
    h1 = x.get("h1", u["h1"])
    lead = x.get("lead", u["lead"])
    pts = [(x.get("points", {}).get(i, t), f) for i, (t, f) in enumerate(u["points"])]
    steps = "\n".join(f'            <li><span class="pv-num" aria-hidden="true">{i}</span><div><b>{_esc(t)}</b><p><a class="pv-alt" href="../../features/#{f}">See the capability</a></p></div></li>'
                      for i, (t, f) in enumerate(pts, 1))
    asks = "\n".join(f'              <p class="df-u">{_esc(a)}</p>' for a in u["ask"])
    faq = [x.get("faq", {}).get(i, (q, a)) for i, (q, a) in enumerate(u["faq"])]
    mods = []
    for m in u["modules"]:
        if m in MOD_LINK:
            mods.append(MOD_LINK[m])
        else:
            mod = {"demand-forecasting": "Demand forecasting", "inventory-forecasting": "Inventory forecasting",
                   "replenishment": "Replenishment", "workflows": "Workflows"}[m]
            mods.append((f"../../product/{m}/", mod, None))
    mod_cards = "\n".join(f'''          <a class="pv-card pv-link" href="{h}"><h3>{n} {ARROW}</h3>{f"<p>{d}</p>" if d else ""}</a>''' for h, n, d in mods)
    return f'''  <main id="main">

    <section class="page-head pv-phead" aria-labelledby="uc-title">
      <div class="wrap">
        <div class="section-head" style="margin-bottom:0">
          <span class="kicker">Use case</span>
          <h1 class="h1" id="uc-title">{_esc(h1)}</h1>
          <p class="lead">{lead}</p>
          <div class="pv-actions">
            <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>
          </div>
        </div>
      </div>
    </section>
{then_now("What changes", "tn-title", x["then"], x["now"], soft=True)}

    <section class="section" id="how-it-works" aria-labelledby="how-title">
      <div class="wrap">
        <div class="pv-build">
          <div class="reveal">
            <span class="kicker">How it works</span>
            <h2 class="h2" id="how-title" style="margin-top:20px">What Flieber does</h2>
            <ol class="pv-steps5" style="margin-top:28px">
{steps}
            </ol>
          </div>
          <div class="reveal">
            <span class="kicker">Ask it</span>
            <h2 class="h2" style="margin-top:20px">Whoever asks</h2>
            <div class="df-view df-chat" style="margin-top:28px">
              <div class="df-view-h"><b>Ask Flieber</b><small>in Flieber, Slack or Claude · your team or your Flieber specialists</small></div>
{asks}
            </div>
            <div class="pv-spec"><b>Your Flieber specialists</b><p>{spec_text(x)}</p><a class="pv-alt" href="../../managed-services/">How the services fit together</a></div>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-soft" id="faq" aria-labelledby="faq-title">
      <div class="wrap">
{head("Questions", "Asked often", "faq-title")}
        <div class="faq reveal">
{faq_html([(_esc(q), _esc(a)) for q, a in faq])}
        </div>
      </div>
    </section>

    <section class="section" id="related" aria-labelledby="rel-title">
      <div class="wrap">
{head("Related", "Where this lives in your Flieber", "rel-title")}
        <div class="pv-3 reveal-stagger">
{mod_cards}
        </div>
      </div>
    </section>
{final("See how this would work for your brand", "final-title")}
  </main>''', faq


def spec_text(x) -> str:
    return x["spec"]


def build_use_cases() -> None:
    C, W = _load_content()
    for u in C.USE_CASES:
        main, faq = uc_main(u)
        h1 = UC[u["slug"]].get("h1", u["h1"])
        desc = re.sub(r"<[^>]+>", "", UC[u["slug"]].get("lead", u["lead"]))
        desc = desc if len(desc) <= 300 else desc[:297].rsplit(" ", 1)[0] + "…"
        write(f"use-cases/{u['slug']}/index.html", f"{h1} | Flieber", desc, main, faq,
              extra_banned=("data layer", "Data layer", "Cin7", "Brightpearl", "dashboard", "Dashboard"))


# ---------- /integrations and /integrations/* (Nov 30) ----------
# Directory data comes from site_content (NATIVE, ASSISTED, CONNECTED_APPS, INTEGRATIONS) and integ_content (logos, descriptions).
# The new paradigm (Fabricio, Nov 30): every piece of data enhances your decisions; Flieber connects to every source and uses AI
# to bring what matters into its business logic. Any system with an MCP server comes first.

INTEG_PILLARS = [
    ("Every source counts",
     "Orders, stock and shipments from your systems, plus spreadsheets, decks, notes and what the web says about your brand. Nothing is too small or too messy to matter."),
    ("AI decides what matters",
     "AI reads each source and builds what matters into your forecasts, plans and alerts, from a supplier’s new lead time in an email to a promotion in a deck."),
    ("Two-way, on your approval",
     "Flieber also acts where decisions land, in your ERP, Amazon, your 3PLs or any system with an MCP server, and every change waits for your approval."),
]

INTEG_AVAIL = {
    "amazon": "Native, one click. OAuth, so Flieber never sees your password.",
    "shopify": "Native, one click, through OAuth.",
    "walmart": "Native, one click.",
    "tiktok-shop": "Native, one click.",
    "netsuite": "Assisted, set up by your Flieber specialists.",
    "sps-commerce": "Assisted, set up by your Flieber specialists.",
}


def integrations_index():
    import html as _h
    C, W = _load_content()
    import integ_content as IC
    p = "../"
    pages = {x["match"]: x["slug"] for x in C.INTEGRATIONS}

    def tags_html(name):
        tags = IC.LOGOS.get(name, (None, []))[1]
        return f'<p class="int-tags">{"".join(f"<span>{t}</span>" for t in tags)}</p>' if tags else ""

    def logo_html(name):
        logo = IC.LOGOS.get(name)
        if logo and name not in IC.NO_LOGO:
            return f'<span class="int-logo"><img src="{p}{logo[0]}" alt="" loading="lazy"></span>'
        return ""

    def attr(name, kind, cat=""):
        return f'data-kind="{kind}" data-search="{_h.escape((name + " " + cat).lower())}"'

    pillars = "\n".join(card(t, b) for t, b in INTEG_PILLARS)
    total = len(C.NATIVE) + sum(len(x) for _, x in C.ASSISTED) + len(C.CONNECTED_APPS)
    apps = "".join(f'<div class="int-tile int-tile-app" {attr(a, "mcp", "connected app mcp")}><span class="int-name">{_esc(a)}</span></div>' for a in C.CONNECTED_APPS)
    native = []
    for n in C.NATIVE:
        link = (f'\n              <a class="link-arrow int-more" href="{p}integrations/{pages[n]}/">Flieber + {_esc(n.split(" (")[0].replace(" Seller Central", ""))} {ARROW}</a>'
                if n in pages else "")
        native.append(f'''          <article class="int-card" {attr(n, "native", "native marketplace channel")}>
            {logo_html(n)}
            <h3 class="h3">{_esc(n)}</h3>
            <p>{_esc(IC.NATIVE_DESC[n])}</p>
            {tags_html(n)}{link}
          </article>''')
    cats = []
    for cat, items in C.ASSISTED:
        tiles = []
        for n in items:
            inner = f'{logo_html(n)}<span class="int-name">{_esc(n)}</span>{tags_html(n)}'
            if n in pages:
                tiles.append(f'<a class="int-tile" href="{p}integrations/{pages[n]}/" {attr(n, "assisted", cat)}>{inner}</a>')
            else:
                tiles.append(f'<div class="int-tile" {attr(n, "assisted", cat)}>{inner}</div>')
        cats.append(f'''          <div class="int-cat" data-cat>
            <h4 class="int-cat-title">{_esc(cat)}</h4>
            <div class="int-tiles">{"".join(tiles)}</div>
          </div>''')
    return f'''  <main id="main">

    <section class="page-head pv-phead" aria-labelledby="int-title">
      <div class="wrap">
        <div class="section-head" style="margin-bottom:0">
          <span class="kicker">Integrations</span>
          <h1 class="h1" id="int-title">Every source makes your decisions better</h1>
          <p class="lead">Flieber connects to any data source, from the systems your brand runs on, such as marketplaces and ERPs, to your listings, marketing plans and even competitive data, and uses AI to bring what matters into your decision-making process.</p>
          <div class="pv-actions">
            <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>
            <a class="pv-alt" href="#directory">Find your system</a>
          </div>
        </div>
        <div class="pv-3 pv-row pv-span2 reveal-stagger" style="margin-top:clamp(36px,5vw,56px)">
{pillars}
        </div>
      </div>
    </section>

    <section class="section int-dir" id="directory" aria-labelledby="directory-title">
      <div class="wrap">
        <div class="section-head">
          <span class="kicker">Directory</span>
          <h2 class="h2" id="directory-title" style="margin-top:20px">Find your system</h2>
        </div>
        <div class="int-search" hidden>
          <label class="int-search-box"><span class="sr-only">Search integrations</span>
            <input type="search" placeholder="{_esc(IC.SEARCH_PLACEHOLDER)}" autocomplete="off" aria-controls="mcp-systems native assisted">
          </label>
          <div class="int-chips" role="group" aria-label="Filter by type">
            <button type="button" class="is-on" data-kind="">All ({total})</button><button type="button" data-kind="mcp">MCP</button><button type="button" data-kind="native">Native</button><button type="button" data-kind="assisted">Assisted</button>
          </div>
          <p class="int-count" aria-live="polite"></p>
        </div>
        <div class="int-block" id="mcp-systems">
          <div class="int-block-head"><h3 class="h3">Any system with an MCP server</h3><p>Flieber’s MCP client connects to any system with an MCP server, so your platform can read from it and act in it, with your approval. Built-in connections include Gmail, Outlook, Slack, Microsoft Teams, Google Sheets, OneDrive, Notion, Airtable, Meta Ads, Google Ads and NetSuite. In the other direction, Claude, ChatGPT and your own agents connect to Flieber through its MCP server, and your systems can use the public API.</p></div>
          <div class="int-tiles">{apps}<div class="int-tile int-tile-app int-tile-any" {attr("any system with an MCP server", "mcp", "mcp server api custom")}><span class="int-name">Any system with an MCP server</span></div></div>
          <p class="link-row"><a class="link-arrow" href="{p}mcp/">MCP and AI agents {ARROW}</a></p>
        </div>
        <div class="int-block" id="native">
          <div class="int-block-head"><h3 class="h3">Native integrations</h3><p>One click, and your data starts flowing in.</p></div>
          <div class="int-cards">
{chr(10).join(native)}
          </div>
        </div>
        <div class="int-block" id="assisted">
          <div class="int-block-head"><h3 class="h3">Assisted integrations</h3><p>Set up and kept running by your Flieber specialists, with data modeling and AI-based mapping.</p></div>
{chr(10).join(cats)}
        </div>
        <div class="int-none" hidden>
          <h3 class="h3">No match for <span class="int-q"></span></h3>
          <p>Talk to our team and we’ll tell you how we’d connect it.</p>
          <p class="link-row"><a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a></p>
        </div>
      </div>
    </section>
{final("Don’t see your system? Talk to our team and we’ll tell you how we’d connect it", "final-title")}
  </main>'''


def integration_page(x):
    C, W = _load_content()
    name = x["name"]
    uc = {u["slug"]: u for u in C.USE_CASES}
    reads = x["reads"]
    sends = x["sends"]
    rows = [("What Flieber reads", reads + ".")]
    if sends:
        rows.append(("What Flieber sends", sends + ", on your approval."))
    rows.append(("Connection", INTEG_AVAIL[x["slug"]]))
    dl = "".join(f'<div class="pv-kv"><dt>{k}</dt><dd>{_esc(v)}</dd></div>' for k, v in rows)
    uses = "\n".join(f'          <a class="pv-card pv-link" href="../../use-cases/{s}/"><h3>{_esc(uc[s]["name"])} {ARROW}</h3></a>' for s in x["uses"])
    kind = "native, one-click" if x["native"] else "assisted"
    faq = [(f"Is the {name} integration native?",
            f"Yes. {INTEG_AVAIL[x['slug']]}" if x["native"] else f"No. It’s an assisted integration, set up and kept running by your Flieber specialists."),
           (f"What does Flieber do with {name} data?",
            f"It reads {reads[0].lower() + reads[1:]}" + (f" and sends {sends[0].lower() + sends[1:]}, on your approval." if sends else ".")
            + f" AI brings what matters from {name} into your forecasts, plans and alerts, together with every other channel, warehouse and supplier you use.")]
    main = f'''  <main id="main">

    <section class="page-head pv-phead" aria-labelledby="ip-title">
      <div class="wrap">
        <div class="section-head" style="margin-bottom:0">
          <span class="kicker">Integrations · {kind}</span>
          <h1 class="h1" id="ip-title">Flieber + {name}</h1>
          <p class="lead">{name} is one source among many. Flieber connects to it, uses AI to bring what matters into your forecasts, plans and alerts, and plans it together with every other channel, warehouse and supplier you use.</p>
          <div class="pv-actions">
            <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>
            <a class="pv-alt" href="../">All integrations</a>
          </div>
        </div>
      </div>
    </section>

    <section class="section section-soft" id="how" aria-labelledby="how-title">
      <div class="wrap">
{head("How it works", f"How Flieber works with {name}", "how-title")}
        <dl class="pv-kvs reveal">{dl}</dl>
      </div>
    </section>

    <section class="section" id="use-cases" aria-labelledby="uc-title">
      <div class="wrap">
{head("Use cases", "Where it helps", "uc-title")}
        <div class="pv-3 reveal-stagger">
{uses}
        </div>
      </div>
    </section>

    <section class="section section-soft" id="faq" aria-labelledby="faq-title">
      <div class="wrap">
{head("Questions", "Asked often", "faq-title")}
        <div class="faq reveal">
{faq_html([(_esc(q), _esc(a)) for q, a in faq])}
        </div>
      </div>
    </section>
{final(f"See how {name} would work in your Flieber", "final-title")}
  </main>'''
    return main, faq


def build_integrations() -> None:
    C, W = _load_content()
    banned = ("Book a demo", "free trial", "Free trial", "paid plan", "Paid plan", "Cin7 and", "dashboard")
    write("integrations/index.html", "Integrations: every source makes your decisions better | Flieber",
          "Flieber connects to any system with an MCP server, native marketplaces and assisted integrations, and uses AI to bring what matters from each one into your decisions.",
          integrations_index(), extra_banned=banned)
    for x in C.INTEGRATIONS:
        main, faq = integration_page(x)
        write(f"integrations/{x['slug']}/index.html", f"Flieber + {x['name']} | Flieber",
              f"How Flieber works with {x['name']}: what it reads and sends, and how AI brings what matters into your forecasts, plans and alerts.",
              main, faq, extra_banned=banned)




# ---------- customer quotes (Dec 1): quotation mark, avatar, attribution aligned across cards ----------

def quotes_section(qs, soft=True) -> str:
    """qs: (quote, name, title). Attribution rows line up across cards (CSS subgrid); one G2 link under the cards."""
    def initials(n):
        parts = [x for x in re.split(r"[\s.]+", n) if x]
        return (parts[0][0] + (parts[1][0] if len(parts) > 1 else "")).upper()
    cards = "\n".join(f'''          <figure class="pv-quote">
            <span class="pv-qmark" aria-hidden="true">“</span>
            <blockquote><p>{_esc(q)}</p></blockquote>
            <figcaption><span class="pv-qav" aria-hidden="true">{initials(n)}</span><span class="pv-qwho"><b>{n}</b><span>{t}</span></span></figcaption>
          </figure>''' for q, n, t in qs)
    return f'''
    <section class="section{' section-soft' if soft else ''}" id="customers" aria-labelledby="cust-title">
      <div class="wrap">
{head("Customers", "In their words", "cust-title")}
        <div class="pv-quotes reveal-stagger">
{cards}
        </div>
        <p class="pv-cite"><a href="https://www.g2.com/products/flieber/reviews">Read more reviews on G2</a></p>
      </div>
    </section>'''

# ---------- /multichannel (Nov 30) ----------
# Facts only from site_content (SOLUTIONS, QUOTES, USE_CASES), the product pages and the native list in the brief.

MC_CHANNELS = [
    ("Marketplaces", "Amazon, Walmart, TikTok Shop, eBay and Etsy connected natively, each product forecast on its own channel’s sales, corrected for stockouts."),
    ("Your own stores", "Shopify and BigCommerce forecast store by store, with one store routed into regional markets, each served by its own warehouse."),
    ("Wholesale", "Orders from Google Sheets, file uploads or SPS Commerce EDI counted as allocated, then checked against what actually shipped."),
    ("Amazon FBA and AWD", "Transfers to FBA and AWD drafted every cycle within case packs and lead times, and FBA inbound shipments created once you approve."),
    ("One stock, your priorities", "Priorities set at any level you choose, from a whole channel to one product in one store, and split down to each product and store every day."),
    ("New channels and launches", "A new channel or product starts from the closest matches in your portfolio, found by a tool that weighs 8 parameters, before it has sales."),
]

MC_SPEC = [
    ("Rules for shared stock", "They set how your channels share inventory with your team, and keep those rules current as you add channels, stores and warehouses."),
    ("Every channel connected", "Native channels connect in one click. Your Flieber specialists set up assisted integrations, wholesale feeds and 3PLs and keep them running."),
    ("Every cycle reviewed", "With Managed Planning, they review the plan with your team every cycle and in your S&amp;OP meetings, before any money goes out."),
]

MC_RELATED = ["shopify-inventory-forecasting", "wholesale-edi-demand-planning", "amazon-fba-replenishment",
              "multi-warehouse-3pl-inventory", "kits-and-bundles", "backorders-preorders"]

MC_FAQ = [
    ("Which channels does Flieber connect to?",
     "Amazon, Shopify, Walmart, TikTok Shop, eBay, Etsy and BigCommerce natively, plus Google Sheets. Other marketplaces, ERPs, 3PLs and wholesale feeds connect through assisted integrations your Flieber specialists set up, or through any system with an MCP server."),
    ("Is each channel forecast on its own?",
     "Yes. Each product is forecast store by store and channel by channel, from history corrected for stockouts and promotions, with whichever model has the lowest error on your own sales, and then planned together with every other channel drawing on the same stock."),
    ("How is wholesale handled?",
     "Wholesale orders come in through Google Sheets, file uploads or SPS Commerce EDI and are counted as allocated units, so no other channel plans on stock that’s already promised. Wholesale forecasts are checked against what actually shipped."),
    ("How do channels share stock?",
     "By the priorities you set, at any level you choose: a channel, a region, a store or any group of products and stores. Whatever you set above the product and store level is split down to it, so each product in each store gets its share. Where to fall back when a location runs low and how backorders count follow the same rules, and your Flieber specialists set them with your team and keep them current."),
    ("Can one Shopify store be split into regions?",
     "Yes. Orders from one store can be routed into regional markets, each served by its own warehouse, and each region is planned on its own."),
    ("Can we test a promotion on one channel first?",
     "Yes. Add it as an event or test it as a scenario, and see what it does to stock across every channel and location before the campaign starts. Every change is logged and can be undone."),
    ("How do you plan a channel with no sales history?",
     "From the closest matches in your portfolio, found by a tool that weighs 8 parameters, or from a curve you set. The forecast moves to the product’s own sales as they come in."),
    ("What do my Flieber specialists do for a multichannel brand?",
     "With Managed Systems, they connect your channels, keep integrations and settings current and set the rules for how channels share stock. With Managed Planning, they also review the plan with your team every cycle and in your S&amp;OP meetings."),
    ("Can I ask Claude across all my channels?",
     "Yes. Connect Claude to your Flieber and ask what runs out on Amazon first or what a wholesale order does to Shopify stock, and get answers from data mapped across every channel. Changes requested from Claude follow your approval rules."),
]


MC_QUOTES = [  # docs/g2-reviews.md: #12 Jenn A. (Zugu), #19 Sohail C., #4 Cassian M.; companies confirmed by Fabricio
    ("We sell on 8 marketplaces and this software allows us to quickly and accurately forecast, replenish stock, and place more accurate POs to our supplier. I LOVE that it's adapted so well to our specific needs … Flieber is not just a software to us but a true trusted partner that feels like an extension of our team.",
     "Jenn Angel", "COO, Zugu"),
    ("Before Signing up with Flieber, we had to manually analyze our sales across all platforms and come up with purchasing quantities. … We are able to see our sales across all channels along with forecasting for the next 90 days. The result is that we are only ordering what is needed and not locking down cash in slow-moving inventory.",
     "Sohail C.", "CEO, Southshore Fine Linens"),
    ("Flieber has been a game-changer for us. It connects all my sales channels and integrates smoothly with our 3PL system. This has made our inventory planning much more accurate and way less stressful. The onboarding was super quick, and their support team has been amazing, always there when we need them.",
     "Cassian M.", "Operations manager, Mantaro Brands"),
]

AG_QUOTES = [  # docs/g2-reviews.md: #16 Bryan S. (Unybrands), #2 Matt N., #25 Hamza K.
    ("Flieber creates a \"one stop shop\" where I can view demand level data across all my brands … Now with their ability to sync with Amazon in inbound deliveries, we can action these choices without leaving the environment.",
     "Bryan Smallwood", "Supply Chain Manager, Unybrands"),
    ("Dynamic demand planning across a multitude of products and channels. Our forecasts have greater accuracy than before utilizing the tool and we are building great process on top of the baselines that Flieber helps us create.",
     "Matt N.", "GM, Commercial Strategy &amp; Operations"),
    ("They are making inventory management and forecasting more accurate and easier to do. In addition, since we work with many brands in multiple markets, Flieber makes it easy to monitor and make data-based decisions quicker.",
     "Hamza K.", "Supply Chain Manager"),
]

def mc_ask_view() -> str:
    qs = ["Which products run out on Amazon before their next purchase order lands?",
          "What does the new wholesale order do to Shopify stock next month?",
          "If we run the TikTok Shop promotion in March, which channels run short?",
          "Split last week’s Shopify orders by region and show what each warehouse needs."]
    rows = "\n".join(f'              <p class="df-u">{q}</p>' for q in qs)
    return f'''<div class="df-view df-chat">
              <div class="df-view-h"><b>Ask Flieber</b><small>in Flieber, Slack or Claude · your team or your Flieber specialists</small></div>
{rows}
            </div>'''


def mc_main() -> str:
    C, W = _load_content()
    uc = {u["slug"]: u for u in C.USE_CASES}
    rel = "\n".join(f'          <a class="pv-card pv-link" href="../use-cases/{s}/"><h3>{_esc(uc[s]["name"])} {ARROW}</h3></a>' for s in MC_RELATED)
    return f'''  <main id="main">

    <section class="page-head pv-phead" aria-labelledby="mc-title">
      <div class="wrap">
        <div class="section-head" style="margin-bottom:0">
          <span class="kicker">Solutions · Multichannel brands</span>
          <h1 class="h1" id="mc-title">Every channel on its own terms, from one stock</h1>
          <p class="lead">Amazon, Shopify, Walmart, TikTok Shop and wholesale each sell differently, and all of them draw on the same inventory. Flieber forecasts each channel on its own behavior, uses AI to bring in what your team plans for each one, from promotions to wholesale orders, and plans them together, so stock goes where your priorities say and only the decisions that need you reach your team.</p>
          <div class="pv-actions">
            <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>
            <a class="pv-alt" href="#channels">See how it works</a>
          </div>
        </div>
      </div>
    </section>
{then_now("From a plan per channel to one stock, planned together", "tn-title",
          ["Each channel planned in its own spreadsheet", "Wholesale orders draining marketplace stock by surprise", "Promotions on one channel planned without checking the others", "What each channel’s team knows lost in emails and decks"],
          ["Every channel forecast on its own behavior and planned together", "Wholesale orders counted as allocated, so no channel plans on promised units", "Promotions and campaigns tested against stock on every channel before you commit", "Plans, notes and decks from every channel brought into your forecast by AI"], soft=True)}
{cards_section("channels", "How it works", "Built for how each channel sells", "ch-title",
               "Each channel keeps its own forecast, lead times and replenishment path. Flieber plans them as one business, by the rules you set.", MC_CHANNELS)}
{split("ask", "Ask it", "One question, every channel", "ask-title",
       "Ask in Flieber, Slack or Claude and get answers from data mapped across every channel, warehouse and supplier. Your team can ask, and so can your Flieber specialists.",
       mc_ask_view(), soft=True)}
{cards_section("your-specialists", "Your Flieber specialists", "Specialists who keep every channel in step", "spec-title", "", MC_SPEC,
               after='\n        <p class="pv-cite">Managed Systems is the foundation; Planning and Operations are optional add-ons. <a href="../managed-services/">How the services fit together</a></p>')}

{quotes_section(MC_QUOTES)}

    <section class="section" id="use-cases" aria-labelledby="uc-title">
      <div class="wrap">
{head("Use cases", "Where multichannel brands start", "uc-title")}
        <div class="pv-3 reveal-stagger">
{rel}
        </div>
      </div>
    </section>

    <section class="section section-soft" id="faq" aria-labelledby="faq-title">
      <div class="wrap">
{head("Questions", "Asked often", "faq-title")}
        <div class="faq reveal">
{faq_html(MC_FAQ)}
        </div>
      </div>
    </section>
{final("See what every channel, planned together, looks like for your brand", "final-title")}
  </main>'''


# ---------- /agencies (Dec 1) ----------
# Facts only from site_content (SOLUTIONS agencies, FAQ, Organizations and users), the product pages and docs/g2-reviews.md.

AG_HOW = [
    ("Each brand on its own terms", "Every brand keeps its own channels, suppliers, lead times, MOQs and buying rules, down to the product, and is planned with them every cycle."),
    ("The portfolio, rolled up", "Inventory, risk and cash rolled up across every brand, so your team can compare brands and decide where stock and cash go first."),
    ("Every brand’s context", "Plans, decks, notes and listings from each brand’s team brought into that brand’s forecast by AI, together with its own sales and stock."),
    ("Organizations and users", "Several brands or organizations managed from one place, with unlimited users and Admin and Member roles for every brand you run."),
    ("Every case covered", "Kits, bundles, preorders, backorders, wholesale and FBA handled for each brand on its own, so no brand needs a workaround to be planned."),
    ("New brands brought in", "Your Flieber specialists bring each new brand into your platform with the same planning practice, connected and set up around how it runs."),
]

AG_SPEC = [
    ("One practice, every brand", "They bring the planning practice your portfolio already runs on to every brand you add, so each one is planned the same careful way."),
    ("Every brand connected", "Native channels connect in one click. Your Flieber specialists set up assisted integrations and 3PLs for each brand and keep them running."),
    ("Every cycle reviewed", "With Managed Planning, they review each brand’s plan with your team every cycle and in your S&amp;OP meetings, before any money goes out."),
]

AG_RELATED = ["purchase-order-automation", "multi-warehouse-3pl-inventory", "amazon-fba-replenishment",
              "kits-and-bundles", "moq-container-planning", "claude-amazon-shopify-inventory"]

AG_FAQ = [
    ("Can I manage several brands or organizations?",
     "Yes, from one place, with unlimited users and Admin and Member roles."),
    ("Is each brand planned on its own?",
     "Yes. Each brand is planned with its own data, context and settings: its channels, suppliers, lead times, MOQs and buying rules, down to the product."),
    ("Can we look at the whole portfolio together?",
     "Yes. Inventory, risk and cash roll up across brands into portfolio views, so your team can compare brands and decide where stock and cash go first."),
    ("How are new brands brought in?",
     "Native channels such as Amazon, Shopify and Walmart connect in one click. Your Flieber specialists set up assisted integrations, 3PLs and settings for each new brand, with the same planning practice as the rest of your portfolio."),
    ("Does each brand keep its own rules?",
     "Yes. Cycles, coverage, rounding, MOQs and stock priorities are set brand by brand and supplier by supplier, and each brand’s plans follow its own approval stages."),
    ("What do my Flieber specialists do for an aggregator?",
     "With Managed Systems, they connect each brand, keep integrations and settings current and bring the same planning practice to every brand you add. With Managed Planning, they also review each brand’s plan with your team every cycle and in your S&amp;OP meetings."),
    ("Can I ask Claude about any brand?",
     "Yes. Connect Claude to your Flieber and ask about any brand you run, from which products run out first to what a purchase does to cash. Changes requested from Claude follow your approval rules."),
    ("Our brands sell on many channels. Is that covered?",
     'Yes. Each brand’s channels are forecast on their own and planned together from that brand’s stock. See <a href="../multichannel/">multichannel brands</a>.'),
    ("How is a portfolio priced?",
     'Monthly, by the size of your business and the plan you choose. <a href="../pricing/">See the plans</a> or talk to our team about your portfolio.'),
]


def ag_ask_view() -> str:
    qs = ["Which brands have products running out before their next purchase order lands?",
          "How much cash is tied up in overstock, brand by brand?",
          "Which brands have purchase orders waiting for approval this week?",
          "Compare days of cover across brands before the holiday season."]
    rows = "\n".join(f'              <p class="df-u">{q}</p>' for q in qs)
    return f'''<div class="df-view df-chat">
              <div class="df-view-h"><b>Ask Flieber</b><small>in Flieber, Slack or Claude · your team or your Flieber specialists</small></div>
{rows}
            </div>'''


def ag_main() -> str:
    C, W = _load_content()
    uc = {u["slug"]: u for u in C.USE_CASES}
    rel = "\n".join(f'          <a class="pv-card pv-link" href="../use-cases/{s}/"><h3>{_esc(uc[s]["name"])} {ARROW}</h3></a>' for s in AG_RELATED)
    return f'''  <main id="main">

    <section class="page-head pv-phead" aria-labelledby="ag-title">
      <div class="wrap">
        <div class="section-head" style="margin-bottom:0">
          <span class="kicker">Solutions · Agencies and aggregators</span>
          <h1 class="h1" id="ag-title">Every brand on its own terms, across your whole portfolio</h1>
          <p class="lead">Each brand you run brings its own channels, suppliers, lead times and rules. Flieber plans each one with its own data, context and settings, uses AI to bring in what each brand’s team knows and rolls everything up into portfolio views of inventory, risk and cash, so your team decides where stock and cash go and only the decisions that need you reach you.</p>
          <div class="pv-actions">
            <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>
            <a class="pv-alt" href="#how-it-works">See how it works</a>
          </div>
        </div>
      </div>
    </section>
{then_now("From a stack of tools per brand to one portfolio, planned brand by brand", "tn-title",
          ["A stack of tools and spreadsheets for every brand", "Every new brand set up from scratch", "Problems hidden in thousands of products nobody has time to check", "Cash decided brand by brand, without the full picture"],
          ["Every brand in one place, each planned with its own data and rules", "New brands brought in with the same planning practice by your Flieber specialists", "Only the products that need a decision reach your team, across every brand", "Inventory, risk and cash rolled up, so you decide where cash goes first"], soft=True)}
{cards_section("how-it-works", "How it works", "Built for how a portfolio runs", "how-title",
               "Each brand keeps its own supply chain and rules. Flieber plans them one by one and brings them together where your decisions are made.", AG_HOW)}
{split("ask", "Ask it", "One question, every brand", "ask-title",
       "Ask in Flieber, Slack or Claude about one brand or all of them, and get answers from each brand’s own data. Your team can ask, and so can your Flieber specialists.",
       ag_ask_view(), soft=True)}
{cards_section("your-specialists", "Your Flieber specialists", "Specialists who keep every brand in step", "spec-title", "", AG_SPEC,
               after='\n        <p class="pv-cite">Managed Systems is the foundation; Planning and Operations are optional add-ons. <a href="../managed-services/">How the services fit together</a></p>')}

{quotes_section(AG_QUOTES)}

    <section class="section" id="use-cases" aria-labelledby="uc-title">
      <div class="wrap">
{head("Use cases", "Where aggregators start", "uc-title")}
        <div class="pv-3 reveal-stagger">
{rel}
        </div>
      </div>
    </section>

    <section class="section section-soft" id="faq" aria-labelledby="faq-title">
      <div class="wrap">
{head("Questions", "Asked often", "faq-title")}
        <div class="faq reveal">
{faq_html(AG_FAQ)}
        </div>
      </div>
    </section>
{final("See what your portfolio, planned brand by brand, looks like in Flieber", "final-title")}
  </main>'''


# ---------- /mcp (Dec 1): keep the install guide from site_content, add where MCP fits in the platform ----------

MCP_WAYS = [
    ("Your AI tools, into Flieber", "Claude, ChatGPT and your own agents connect to Flieber through its MCP server, then ask questions or request changes in plain language."),
    ("Flieber, into your systems", "Flieber’s MCP client connects to any system with an MCP server, such as Gmail, Slack, Google Sheets, Notion or NetSuite, to read and act."),
    ("Your code, through the API", "Your own systems can use Flieber’s public API, and your scripts and scheduled jobs can run Flieber CLI from the terminal you already use."),
]


def mcp_chat_view() -> str:
    return """<div class="df-view df-chat">
              <div class="df-view-h"><b>Claude</b><small>connected to Flieber · your team or your Flieber specialists</small></div>
              <p class="df-u">Which of our top SKUs run out on Amazon before their next purchase order lands?</p>
              <p class="df-a">Three do. The 32 oz bottle in black stocks out on Amazon in 11 days; its next PO arrives in 26. Moving 400 units from your New Jersey 3PL to FBA covers it. Want me to prepare the transfer?</p>
              <p class="df-u">Draft next month’s purchase orders by supplier, with MOQs and container fill applied.</p>
              <p class="df-a">Done. Four draft POs for three suppliers, one 40-foot container at 92% fill, waiting for your approval before anything goes to NetSuite or your suppliers.</p>
            </div>"""


def mcp_main() -> str:
    t = (ROOT / "mcp/index.html").read_text(encoding="utf-8")
    m = re.search(r"  <main id=\"main\">.*?</main>", t, re.S).group(0)
    extra = (cards_section("both-ways", "Both directions", "Your AI into Flieber, Flieber into your systems", "ways-title",
                           "MCP works both ways. Your AI tools reach Flieber, and Flieber reaches the systems where your decisions land, always with your approval.",
                           MCP_WAYS, soft=True,
                           after='\n        <p class="pv-cite"><a href="../integrations/#mcp-systems">Systems Flieber connects to through MCP</a></p>')
             + split("whoever-asks", "Your team and your Flieber specialists", "The same platform, whoever asks", "who-title",
                     "Your team asks Flieber from Claude, ChatGPT or any agent. Your Flieber specialists use the same connection to prepare plans and answers for your team, so everyone works from the same data and every change follows your approval rules.",
                     mcp_chat_view(), extra='\n            <p class="link-row"><a class="link-arrow" href="../managed-services/">What your Flieber specialists do, service by service ' + ARROW + '</a></p>')
             + "\n")
    anchor = '    <section class="section section-soft" id="what-your-agent-can-do"'
    assert m.count(anchor) == 1, "mcp anchor"
    if 'id="both-ways"' in m:  # re-run without build-content: drop the earlier insert first
        i = m.index("\n    <section class=\"section section-soft\" id=\"both-ways\"")
        m = m[:i] + "\n" + m[m.index(anchor):]
    return m.replace(anchor, extra + anchor)


# ---------- /developers/cli (Dec 1): technical reference stays as generated; only the header buttons follow the offer ----------

def cli_main() -> str:
    t = (ROOT / "developers/cli/index.html").read_text(encoding="utf-8")
    m = re.search(r"  <main id=\"main\">.*?</main>", t, re.S).group(0)
    old = re.search(r'<div class="sol-actions">.*?</div>', m, re.S)
    assert old, "cli actions"
    new = ('<div class="sol-actions">\n'
           f'          <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>\n'
           '          <a class="btn btn-ghost" href="../../mcp/">Connect your AI agent</a>\n'
           '        </div>')
    return m[:old.start()] + new + m[old.end():]


# ---------- /prompt-ideas (Dec 1): ideas stay in work_content.py; buttons and module names follow the offer ----------

def prompts_main() -> str:
    t = (ROOT / "prompt-ideas/index.html").read_text(encoding="utf-8")
    m = re.search(r"  <main id=\"main\">.*?</main>", t, re.S).group(0)
    trial = re.compile(r'<a class="btn btn-primary" href="https://www\.flieber\.com/free-trial">Start free trial <span class="arrow" aria-hidden="true">→</span></a>\s*<a class="btn btn-ghost" href="https://www\.flieber\.com/book-a-demo">Book a demo</a>')
    found = trial.findall(m)
    assert len(found) in (0, 2), f"prompt-ideas buttons: {len(found)}"  # 0 when re-run without build-content
    m = trial.sub(f'<a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>\n          <a class="btn btn-ghost" href="#jobs">See the ideas</a>', m, count=1)
    m = trial.sub(f'<a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>', m, count=1)
    m = m.replace(">Data layer<", ">Data and context<")
    return m


# ---------- /who-we-are, /contact, /security (Dec 1): light pass, offer buttons and specialists ----------

WHO_SPEC = [
    ("Planners", "With Managed Planning, they review forecasts, build purchase and replenishment plans with your team and join your S&amp;OP."),
    ("Data specialists", "They keep your data, SKU mappings, new products, stores, lead times and MOQs current, and follow integration issues until fixed."),
    ("Operators", "With Managed Operations, they place the orders you approve, follow suppliers until production is done and follow freight to your warehouse."),
    ("Engineers", "They turn your team’s requests into part of your platform and build the workflow automations that take routine off your plate."),
]


def _main_of(rel):
    t = (ROOT / rel).read_text(encoding="utf-8")
    return re.search(r"  <main id=\"main\">.*?</main>", t, re.S).group(0)


def who_main() -> str:
    m = _main_of("who-we-are/index.html")
    hero = re.compile(r'<div class="sol-actions">\s*<a class="btn btn-primary" href="https://www\.flieber\.com/free-trial">.*?</div>', re.S)
    m = hero.sub(f'<div class="sol-actions">\n          <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>\n          <a class="btn btn-ghost" href="#why">Why we built Flieber</a>\n        </div>', m, count=1)
    close = re.compile(r'<div class="try-actions">\s*<a class="btn btn-primary" href="https://www\.flieber\.com/free-trial">.*?</div>', re.S)
    m = close.sub(f'<div class="try-actions">\n          <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>\n        </div>', m, count=1)
    if 'id="specialists"' not in m:
        cards = "\n".join(card(t, b) for t, b in WHO_SPEC)
        sec = f'''    <section class="section section-soft" id="specialists" aria-labelledby="specialists-title">
      <div class="wrap">
{head("Your Flieber specialists", "The people who work with your team", "specialists-title", "Planners, data specialists, operators and engineers who master the Flieber platform and draw on experience from more than 1,000 brands since 2019. What they take on depends on the services you choose, and your team keeps every call.")}
        <div class="pv-2 pv-row pv-span2 reveal-stagger">
{cards}
        </div>
        <p class="pv-cite"><a href="../managed-services/">What your Flieber specialists do, service by service</a></p>
      </div>
    </section>

'''
        anchor = '    <section class="section" id="customers"'
        assert m.count(anchor) == 1, "who anchor"
        m = m.replace(anchor, sec + anchor)
    return m


def contact_main() -> str:
    m = _main_of("contact/index.html")
    R = [("<p>See Flieber on your own operation and get a price for your brand.</p>",
          "<p>Talk to our team about your operation and get a proposal with your plan, your price and your first 90 days.</p>"),
         ('>Book a demo <span class="arrow" aria-hidden="true">→</span></a>', f'>Talk to our team {ARROW}</a>'),
         ("<p>Already a customer? Find answers in the Help center.</p>",
          "<p>Already a customer? Ask your Flieber specialists, or find answers in the Help center.</p>")]
    for a, b in R:
        m = m.replace(a, b)
    m = (m.replace("Talk to a specialist", "Talk to our team")
          .replace("get a proposal with your plan, your price and your first 90 days", "get a proposal with your services, your price and your first 90 days"))
    return m


def security_main() -> str:
    m = _main_of("security/index.html")
    a = "Every change Flieber makes to your systems follows approval rules you set; by default, every change requires approval."
    b = a + " Your Flieber specialists work under the same rules: nothing they prepare moves without your approval."
    if b not in m:
        m = m.replace(a, b)
    return m


# ---------- /before-you-choose (Dec 1): questions for the AI era, answered from what the site already says ----------

BYC_GROUPS = [
    ("your-data", "Your data and context", [
        ("Can it use every source your business has, not only what your systems record?",
         "yes. It connects to marketplaces, ERPs, 3PLs and EDI, and to your listings, marketing plans, documents and even competitive data, and uses AI to bring what matters into your forecasts and plans."),
        ("Does it plan every channel on its own terms, drawing on one stock?",
         "yes. Each channel is forecast on its own behavior, wholesale orders count as allocated units, and stock is shared by the priorities you set, at any level down to the product in each store."),
        ("Does it correct sales history for stockouts and promotions before it forecasts?",
         "yes, and it shows actual sales next to the corrected history."),
    ]),
    ("your-platform", "Your platform", [
        ("Is it shaped around how your business runs, or do you adapt to it?",
         "every Flieber platform is tailored to the brand it serves: your products, channels, suppliers, buying rules in your own words and your approval stages."),
        ("When you need something new, does it become part of the platform?",
         "yes. Your team’s requests become part of your platform instead of a spreadsheet workaround or a long wait on someone else’s roadmap."),
        ("Does it get better every cycle?",
         "each new case becomes an automation, an alert or a simpler step, and the context gathered over time makes every forecast and plan sharper."),
    ]),
    ("your-decisions", "Your decisions", [
        ("Can it show how accurate its forecasts have been on your own sales?",
         "error and bias for every product and store, with saved forecast versions. " + NIXTLA),
        ("Does it bring you only what needs a decision?",
         "yes. Healthy products stay out of your way; stockouts on the way, products below safety stock and exceptions to your buying rules reach you with the next action."),
        ("Can you test a decision, and undo it?",
         "test a purchase, a delay or a promotion as a scenario before you commit. Every change is logged with who made it and why, and can be undone in one click."),
        ("Do you decide what needs your approval?",
         "yes. By default every change waits for approval, and you choose what runs on its own. Flieber specialists work under the same rules."),
    ]),
    ("ai-and-execution", "AI and execution", [
        ("Can your team and your own AI tools work with it in plain language?",
         "yes: in the Flieber app, in Slack, or from Claude, ChatGPT and any agent that supports MCP. Your own systems can use the public API."),
        ("Does it carry approved decisions into the systems where they land?",
         "purchase orders to ERPs and suppliers, inbound shipments to Amazon FBA and 3PLs, and actions in any system with an MCP server, each on your approval."),
    ]),
    ("the-people", "The people behind it", [
        ("Is there a team that knows the work, not only the software?",
         "your Flieber specialists: planners, data specialists, operators and engineers who draw on experience from more than 1,000 brands since 2019. Managed Systems is the foundation; Managed Planning and Managed Operations add planning and execution support."),
        ("Does your team keep every call?",
         "yes. In every configuration, your team approves every plan and every order."),
        ("How do you know it’s working?",
         "every month, a scorecard on the measures agreed with you at the start, from how your brand is doing to what your Flieber specialists did."),
    ]),
    ("working-with-us", "Working with us", [
        ("Do you have to commit for a year?", "monthly contracts, no annual commitment."),
        ("Do you pay per user?", "no. Unlimited users."),
        ("Do you need a warehouse management system, a full ERP or production planning (MRP)?",
         "if your warehousing runs through 3PLs, Flieber brings their inventory data together for you, so you may not need a WMS of your own. If you already use an ERP, WMS or MRP, Flieber connects to it as a source of truth or pushes approved decisions into it. What Flieber doesn’t do is replace them: it doesn’t run accounting, warehouse operations or manufacturing."),
    ]),
]

BYC_FAQ = [(q, "Flieber: " + a) for _, _, items in BYC_GROUPS for q, a in items]


def byc_main() -> str:
    out = [f'''  <main id="main">

    <section class="page-head pv-phead" aria-labelledby="byc-title">
      <div class="wrap">
        <div class="section-head" style="margin-bottom:0">
          <span class="kicker">Solutions · Before you choose</span>
          <h1 class="h1" id="byc-title">Before you choose a planning platform, ask these questions</h1>
          <p class="lead">Many platforms can forecast demand and recommend orders. Ask what they do with everything else your business knows, how they fit the way you operate and who stands behind them. These are the questions we’d ask, and how Flieber answers them.</p>
          <div class="pv-actions">
            <a class="btn btn-primary" href="{BOOK}">Talk to our team {ARROW}</a>
            <a class="pv-alt" href="#your-data">See the questions</a>
          </div>
        </div>
      </div>
    </section>
''']
    n = 0
    for k, (gid, title, items) in enumerate(BYC_GROUPS):
        first, last = n + 1, n + len(items)
        rows = []
        for q, a in items:
            n += 1
            rows.append(f'''          <div class="feat-faq-item byc-item">
            <span class="byc-n">{n:02d}</span>
            <div>
              <h3 class="h3" id="q{n}">{q}</h3>
              <p><b>Flieber:</b> {a}</p>
            </div>
          </div>''')
        soft = " section-soft" if k % 2 == 0 else ""
        out.append(f'''
    <section class="section{soft}" id="{gid}" aria-labelledby="{gid}-title">
      <div class="wrap">
        <div class="section-head">
          <span class="kicker">Questions {first} to {last}</span>
          <h2 class="h2" id="{gid}-title" style="margin-top:20px">{title}</h2>
        </div>
        <div class="feat-faq byc-list">
{chr(10).join(rows)}
        </div>
      </div>
    </section>''')
    out.append(final("Ask us the same questions, on your own operation", "final-title"))
    out.append("\n  </main>")
    return "".join(out)

def main() -> None:
    # /pricing is written by build-managed.py (Managed Services brief, Dec 2026)
    write("product/demand-forecasting/index.html", "Demand forecasting | Flieber",
          "Forecasts for every product on every channel, from corrected sales history, the best model for each product and the context your team adds. Your team approves every forecast.",
          df_main(), DF_FAQ)
    write("product/inventory-forecasting/index.html", "Inventory forecasting | Flieber",
          "Stock projected for every product at every location, from your supplier to every channel, so stockouts and overstock show up while there is still time to act.",
          if_main(), IF_FAQ)
    write("product/replenishment/index.html", "Replenishment | Flieber",
          "Purchase and transfer plans drafted on every cycle, within your MOQs, cartons, containers, price breaks, lead times and cash. Your team approves every order.",
          rp_main(), RP_FAQ)
    build_use_cases()
    build_integrations()
    fmain, ffaq = features_main()
    write("features/index.html", "Features: everything your Flieber platform does | Flieber",
          "Everything a Flieber platform does: your data and context, demand forecasting, inventory forecasting, replenishment, workflows and the ways your team and its AI tools work with them.",
          fmain, ffaq, extra_banned=("dashboard", "Dashboard", " report", "Report", "data layer", "Data layer"))
    write("product/workflows/index.html", "Workflows | Flieber",
          "Approved decisions carried into your suppliers, your ERP, Amazon, your 3PLs and the tools you already use, with approval wherever your team wants it.",
          wf_main(), WF_FAQ)
    write("multichannel/index.html", "Multichannel brands: every channel on its own terms | Flieber",
          "Flieber forecasts each channel on its own behavior, brings in what your team plans for each one and plans them together from one stock, with Flieber specialists who keep every channel in step.",
          mc_main(), MC_FAQ, extra_banned=("dashboard", "Dashboard", "Cin7"))
    write("agencies/index.html", "Agencies and aggregators: every brand on its own terms | Flieber",
          "Flieber plans each brand you run with its own data, context and settings and rolls them up into portfolio views of inventory, risk and cash, with Flieber specialists who keep every brand in step.",
          ag_main(), AG_FAQ, extra_banned=("dashboard", "Dashboard", "Cin7", "one place instead"))
    write("mcp/index.html", None, None, mcp_main(), None, extra_banned=("free trial", "Free trial", "account team"))
    write("developers/cli/index.html", None, None, cli_main(), None, extra_banned=("free trial", "Free trial", "Book a demo", "account team"))
    write("before-you-choose/index.html", "Before you choose a planning platform, ask these questions | Flieber",
          "The questions to ask any inventory planning platform about your data and context, your platform, your decisions, AI and execution, the people behind it and the terms, with Flieber's answers.",
          byc_main(), BYC_FAQ, extra_banned=("dashboard", "Dashboard", "Cin7"))
    write("who-we-are/index.html", None, None, who_main(), None, extra_banned=("free trial", "Free trial", "Book a demo"))
    write("contact/index.html", None, None, contact_main(), None, extra_banned=("free trial", "Book a demo"))
    f = ROOT / "contact/index.html"
    f.write_text(f.read_text(encoding="utf-8").replace("Talk to a specialist, open the Help center", "Talk to our team, open the Help center").replace("Book a demo, open the Help center or email hello@flieber.com.",
                 "Talk to our team, open the Help center or email hello@flieber.com."), encoding="utf-8")
    write("security/index.html", None, None, security_main(), None, extra_banned=("free trial", "Book a demo"))
    write("prompt-ideas/index.html", None, None, prompts_main(), None, extra_banned=("free trial", "Free trial", "Book a demo", "Data layer", "data layer", "On a demo"))


if __name__ == "__main__":
    main()

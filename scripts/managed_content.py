"""Managed Services content (Flieber Website Agent Brief, December 2026: the source of truth for the offer).

One required foundation, Managed Systems, and two independent optional add-ons, Managed Planning and Managed Operations.
Copy follows the brief's recommended copy, adapted to the site's rules: sentence case, no final period on headings,
no em dashes, no serial comma, no invented numbers, customers, integrations or live agent capabilities.
Internal strategy (brief section 13) is not published.
"""

CTA = "Talk to our team"
PROMISE = "You make the decisions. We do the work behind them"
CATEGORY = "Managed inventory planning systems and services"

SERVICES = {
    "systems": {
        "slug": "managed-systems", "name": "Managed Systems", "tag": "Foundation",
        "card_h": "Your business. Your planning system",
        "card": "We build, maintain and continuously improve a planning system tailored to the way your business operates. Connect your data, capture your business knowledge and automate repetitive work.",
        "short": "Your tailored planning system",
        "role": "We build, maintain and improve your system",
    },
    "planning": {
        "slug": "managed-planning", "name": "Managed Planning", "tag": "Optional add-on",
        "card_h": "Make decisions with more confidence",
        "card": "We forecast, analyze, evaluate planning models and prepare recommendations, so you can focus on the decisions instead of the work required to make them.",
        "short": "We prepare the decisions",
        "role": "We prepare the analysis and recommendations",
    },
    "operations": {
        "slug": "managed-operations", "name": "Managed Operations", "tag": "Optional add-on",
        "card_h": "Get things done without chasing everything yourself",
        "card": "We coordinate suppliers, orders, shipments and follow-ups based on your approved decisions, within the scope and approvals you set.",
        "short": "We carry out approved actions",
        "role": "We coordinate and carry out approved actions",
    },
}

# Brief section 4: who does what, in each of the four configurations. Decisions always stay with the customer.
CONFIGS = [
    ("Managed Systems", "Flieber", "Your team", "Your team"),
    ("Systems + Planning", "Flieber", "Flieber", "Your team"),
    ("Systems + Operations", "Flieber", "Your team", "Flieber, within agreed scope and authorization"),
    ("Systems + Planning + Operations", "Flieber", "Flieber", "Flieber, within agreed scope and authorization"),
]

FIT_NAV = [
    ("Fragmented tools, missing business context, manual tasks or a system that doesn’t fit", "systems", "Managed Systems"),
    ("Forecast uncertainty, difficult inventory decisions, not enough analytical capacity or specialist expertise", "planning", "Managed Planning, on top of Managed Systems"),
    ("Supplier follow-ups, purchase orders, logistics coordination and operational overload", "operations", "Managed Operations, on top of Managed Systems"),
]

LIFECYCLE = [
    ("Understand and build", "We learn how your business operates, agree on priorities, connect your data and tailor the system around your workflows and constraints."),
    ("Validate and refine", "Together we review results, test assumptions, address exceptions and refine the system until it supports the use cases we agreed."),
    ("Operate and keep improving", "Your system keeps evolving as your business changes. If you add Planning or Operations, we perform the agreed work on an ongoing basis."),
]

DIFFERENT = [
    ("Reliable data infrastructure", "AI is only as useful as the information it works with. A shared foundation connects and organizes your sales, inventory, product and supplier data, so analysis, workflows and agents start from something reliable."),
    ("Business context and planning logic", "Data alone doesn’t explain how your business runs. We combine your products, constraints, policies and priorities with shared inventory planning logic and methods proven across retail use cases."),
    ("AI that tailors and operates", "AI helps us tailor your system and keep improving it, and helps move planning and operational work from periodic and manual toward continuously monitored, within the rules you approve."),
    ("Specialists who know the work", "Planners, data specialists, operators and engineers at the intersection of inventory planning, retail operations and technology define what needs to be built and validate that it works."),
]

FAQ = [
    ("Do I need to purchase all three services?",
     "No. Managed Systems is the foundation. You can use it with your own team, add Managed Planning, add Managed Operations or combine both."),
    ("Can my team continue doing its own planning?",
     "Yes. Managed Systems gives your team a tailored environment for planning and making decisions. Managed Planning is optional and can complement your existing team."),
    ("Can I get help with operations without buying Managed Planning?",
     "Yes. If your team already prepares the plan, you can add Managed Operations to Managed Systems to coordinate and carry out approved actions within the agreed scope."),
    ("Is this just inventory planning software?",
     "Flieber provides technology, but Managed Systems goes beyond access to a standard tool. We tailor the system to your business and keep maintaining and improving it. The optional services add planning and operational support."),
    ("Why not build the system ourselves using AI?",
     "Building a tool is one part of the challenge. Reliable data infrastructure, sound inventory logic, business context, validation and ongoing maintenance matter just as much. Flieber brings those together with planning and technology expertise and knowledge reused across retail use cases."),
    ("Will Flieber make purchasing decisions for me?",
     "No. You keep decision-making authority. With Managed Planning, we prepare analysis and recommendations. With Managed Operations, we carry out approved or pre-authorized actions within agreed boundaries."),
    ("How does AI fit into the service?",
     "AI helps us tailor systems and improve planning and operational workflows. We combine it with reliable data, business logic and specialist expertise. Agent-assisted actions follow defined permissions, review and escalation rules, and what runs for your account is agreed with you."),
    ("Does benefiting from other brands’ experience mean sharing my data?",
     "No. Collective knowledge means reusable approaches, methods and business patterns, never one customer’s confidential information shared with another. Your data stays yours and is never sold or shared. <a href=\"../security/\">How we handle your data</a>."),
    ("How long does implementation take?",
     "It depends on how complex your business is, the data available and the scope we agree. We set priorities and milestones together and keep refining the system over time."),
    ("How much does it cost?",
     "It depends on your business, the complexity of your system and the planning or operational support you need. Talk to our team so we can understand your requirements and propose the right package. <a href=\"../pricing/\">How pricing works</a>."),
    ("Can I ask for more customizations later?",
     "Yes. Continuous improvement is part of Managed Systems. We agree on priorities and the scope of ongoing improvements; major new requirements may need to be scoped separately."),
    ("Do you guarantee forecast accuracy or supplier performance?",
     "No. We work to improve the quality of the planning and operational work within the agreed scope, but demand, your decisions, data quality and third parties all affect outcomes. We don’t promise perfect forecasts or that every third-party action happens as planned."),
]

HOW_PRICED = [
    ("Your business", "Your price follows the size of your business: annual sales, sales orders and number of products, reviewed every month from the last 12 months."),
    ("Your services", "Managed Systems is the foundation. Add Managed Planning, Managed Operations or both, and change them as your needs evolve."),
    ("Your proposal", "After a first conversation about your operation, you get a proposal with your services, your price and your priorities for the first 90 days."),
]

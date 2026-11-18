#!/usr/bin/env python3
"""Build /pricing (pricing.html): the published pricing ladder plus the build and ROI calculator.

Shell (head, CSS, nav, footer, modal) comes from gtm-systems.html via build_parts.shell(),
so re-run this after site-wide edits. Calculator logic lives in scripts/calc.js (inlined).

    python3 scripts/build_pricing.py
"""
import html
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_parts as bp  # noqa: E402

ROOT = bp.ROOT
SITE = bp.SITE
URL = f'{SITE}/pricing'
TITLE = 'Pricing and ROI Calculator for GTM Systems | Rudra Trivedi'
DESC = ('Published starting prices for GTM Systems and Workflow Automation, plus a calculator that estimates '
        'your build cost and turns your own numbers into a payback month and a 12-month return.')

FAQ = [
    ('How accurate is the estimate?',
     'It is a ballpark, not a quote. It uses the published starting price of ₹1,00,000 / $2,500 for the whole system and adjusts it for '
     'the scope you choose. Your real quote comes with the audit, once your market, tools and data are clear.'),
    ('Why does the whole system start from ₹1,00,000?',
     'That covers Parts 1 to 3 at the smallest scope: one ICP segment, a market of about 2,000 accounts, one outbound channel and a CRM '
     'in good shape. More segments, a bigger market, a second channel or a CRM clean-up add work, so the estimate goes up.'),
    ('Is the audit included?',
     'The Positioning + GTM Audit is ₹20,000 / $500 and is the first step. If you go ahead with the build within 30 days, the audit fee '
     'comes off the build, so the calculator counts the build only.'),
    ('Are software and data costs included?',
     'No. Tools such as your CRM, data providers and sending tools are paid by you, directly to the vendor. Add them, and the Evals '
     'retainer, to the monthly running cost so the return reflects your real costs.'),
    ('Where do the ROI numbers come from?',
     'From you. The calculator uses your deal value, meetings a month, close rate, margin and sales cycle. It does not assume results. '
     'For reference, mple.ai booked 100+ qualified demos in a 3-month campaign.'),
]

CSS = (
    '#calculator .service-inner{max-width:1280px}'
    '.calc{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr);gap:1.4rem;align-items:stretch}'
    '.calc-form{display:grid;grid-template-columns:1fr 1fr;gap:1.4rem;align-items:stretch}'
    '.calc-step{background:#FFFDF9;border:2px solid var(--ink);border-radius:22px;box-shadow:5px 5px 0 var(--ink);padding:1.4rem 1.5rem 1.5rem;margin:0;min-width:0}'
    '.calc-step legend{float:left;width:100%;padding:0;margin-bottom:.4rem}'
    '.calc-step legend+*{clear:both}'
    '.cs-num{display:inline-block;font-size:.7rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;background:#FFD5A0;border:1.5px solid var(--ink);border-radius:999px;padding:.12rem .6rem;margin-right:.5rem;vertical-align:middle}'
    '.cs-title{font-family:"Fraunces",serif;font-weight:800;font-size:1.35rem;vertical-align:middle}'
    '.cs-sub{font-size:.9rem;color:var(--ink-soft);margin:.2rem 0 .3rem}'
    '.field{margin-top:1rem}.field.is-off{opacity:.4;pointer-events:none}'
    '.f-row{display:flex;justify-content:space-between;align-items:baseline;gap:1rem;margin-bottom:.5rem}'
    '.f-row label,.f-label{font-weight:700;font-size:.95rem}'
    '.f-row output{font-weight:700;font-size:.88rem;background:var(--cream-2);border:1.5px solid var(--ink);border-radius:999px;padding:.12rem .65rem;white-space:nowrap}'
    '.f-hint{font-size:.8rem;color:var(--ink-soft);margin-top:.35rem}'
    '.calc input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:12px;border-radius:999px;border:2px solid var(--ink);'
    'background:linear-gradient(90deg,var(--coral) 0,var(--coral) var(--p,0%),#FFFDF9 var(--p,0%));outline:none;margin:.2rem 0}'
    '.calc input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:26px;height:26px;border-radius:50%;background:#FFFDF9;border:2px solid var(--ink);box-shadow:2px 2px 0 var(--ink);cursor:pointer}'
    '.calc input[type=range]::-moz-range-thumb{width:22px;height:22px;border-radius:50%;background:#FFFDF9;border:2px solid var(--ink);box-shadow:2px 2px 0 var(--ink);cursor:pointer}'
    '.calc input[type=range]:focus-visible{box-shadow:0 0 0 3px #FFF1B8}'
    '.pills{display:flex;flex-wrap:wrap;gap:.45rem}'
    '.pills label{position:relative}'
    '.pills input{position:absolute;opacity:0;width:1px;height:1px}'
    '.pills span{display:inline-block;font-weight:700;font-size:.86rem;padding:.42rem .85rem;border:2px solid var(--ink);border-radius:999px;background:#FFFDF9;cursor:pointer}'
    '.pills input:checked+span{background:var(--coral-dark);color:#FFFDF9;box-shadow:2px 2px 0 var(--ink)}'
    '.pills input:focus-visible+span{outline:3px solid #FFF1B8;outline-offset:2px}'
    '.switch{display:flex;align-items:center;gap:.7rem;font-weight:700;cursor:pointer}'
    '.switch input{width:20px;height:20px;accent-color:var(--coral-dark)}'
    '.mini{display:flex;flex-wrap:wrap;justify-content:space-between;gap:.5rem;margin-top:1.25rem;padding:.75rem 1rem;border:1.5px dashed var(--ink);border-radius:14px;font-size:.92rem}'
    '.mini strong{font-family:"Fraunces",serif;font-size:1.05rem}'
    '.summary{display:flex;flex-direction:column;background:#FFFDF9;border:2px solid var(--ink);border-radius:24px;box-shadow:6px 6px 0 var(--ink);overflow:hidden}'
    '.sum-top{padding:1.3rem 1.4rem;background:linear-gradient(160deg,#EAB4A8 0%,#C6A3D6 60%,#8FA9DA 100%);border-bottom:2px solid var(--ink)}'
    '.sum-k{display:block;font-size:.72rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--ink)}'
    '.sum-big{display:block;font-family:"Fraunces",serif;font-weight:900;font-size:clamp(1.5rem,2.6vw,1.95rem);line-height:1.15;margin:.3rem 0 .25rem;color:var(--ink)}'
    '.sum-top small{font-size:.82rem;color:var(--ink)}'
    '.sum-body{padding:1.1rem 1.4rem 1.4rem;display:flex;flex-direction:column;flex:1}.sum-cta{margin-top:auto!important;padding-top:1.2rem}'
    '.sum-grid{display:grid;grid-template-columns:1fr 1fr;gap:.6rem;margin:0}'
    '.sum-grid div{background:var(--cream-2);border:1.5px solid var(--ink);border-radius:14px;padding:.6rem .75rem}'
    '.sum-grid dt{font-size:.72rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-soft)}'
    '.sum-grid dd{margin:.15rem 0 0;font-family:"Fraunces",serif;font-weight:800;font-size:1.1rem}'
    '.sum-grid .wide{grid-column:1/-1;background:#FFF1B8}'
    '.sum-net{font-size:.88rem;font-weight:700;margin:.7rem 0 0}'
    '.pay{margin-top:1rem}.pay-k{display:flex;justify-content:space-between;font-size:.74rem;font-weight:700;color:var(--ink-soft);margin-bottom:.35rem}'
    '.pay-bar{display:grid;grid-template-columns:repeat(12,1fr);gap:3px}'
    '.pay-bar span{height:16px;border:1.5px solid var(--ink);border-radius:4px}'
    '.pay-bar .neg{background:#E7A7BE}.pay-bar .pos{background:#8FA9DA}.pay-bar .hit{box-shadow:0 0 0 2px #FFF1B8,0 0 0 3.5px var(--ink)}'
    '.pay-legend{display:flex;gap:1rem;font-size:.74rem;color:var(--ink-soft);margin-top:.4rem}'
    '.pay-legend i{display:inline-block;width:10px;height:10px;border:1.5px solid var(--ink);border-radius:3px;margin-right:.3rem;vertical-align:-1px}'
    '.sum-cta{display:grid;gap:.6rem;margin-top:1.2rem}.sum-cta .cta-btn{justify-content:center}'
    '.sum-note{font-size:.78rem;color:var(--ink-soft);margin-top:.9rem;line-height:1.5}'
    '.calc-noscript{padding:1rem 1.2rem;border:1.5px dashed var(--ink);border-radius:14px;margin-bottom:1rem}'
    '.calc-form:not(.is-live)~.summary .sum-big{opacity:.5}'
    '.ladder-note{margin-top:1rem;font-size:.92rem;color:var(--ink-soft)}'
    '.dep-grid{display:grid;grid-template-columns:1fr 1fr;gap:1.25rem}'
    '.dep-card{background:#FFFDF9;border:2px solid var(--ink);border-radius:20px;box-shadow:4px 4px 0 var(--ink);padding:1.2rem 1.4rem}'
    '.dep-card h3{font-family:"Fraunces",serif;font-weight:800;font-size:1.2rem;margin-bottom:.6rem}'
    '.dep-card ul{margin:0;padding-left:1.1rem;display:grid;gap:.4rem;font-size:.92rem;line-height:1.45}'
    '@media (max-width:1199px){.calc{grid-template-columns:1fr}.summary{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.5fr)}.sum-top{border-bottom:none;border-right:2px solid var(--ink)}}'
    '@media (max-width:760px){.calc-form{grid-template-columns:1fr}.summary{display:flex}.sum-top{border-right:none;border-bottom:2px solid var(--ink)}}'
    '@media (max-width:640px){.dep-grid{grid-template-columns:1fr}.calc-step{padding:1.15rem}.sum-grid{grid-template-columns:1fr 1fr}}'
)


def esc(s):
    return html.escape(s, quote=False)


def rng(name, label, mn, mx, step, value, out_id, hint=''):
    h = f'\n            <p class="f-hint">{esc(hint)}</p>' if hint else ''
    return (f'\n          <div class="field"><div class="f-row"><label for="f-{name}">{esc(label)}</label><output id="{out_id}" for="f-{name}"></output></div>'
            f'\n            <input type="range" id="f-{name}" name="{name}" min="{mn}" max="{mx}" step="{step}" value="{value}">{h}</div>')


def pills(name, label, options, checked, cls=''):
    items = ''.join(
        f'<label><input type="radio" name="{name}" value="{v}"' + (' checked' if v == checked else '') + f'><span>{esc(t)}</span></label>'
        for v, t in options)
    return (f'\n          <div class="field{cls}" role="radiogroup" aria-labelledby="l-{name}"><div class="f-row"><span class="f-label" id="l-{name}">{esc(label)}</span></div>'
            f'<div class="pills">{items}</div></div>')


def main():
    head, hub_desc, nav, tail = bp.shell()
    h = head.replace(bp.HUB_TITLE, esc(TITLE)).replace(hub_desc, esc(DESC))
    for a in ('<link rel="canonical" href="https://f1rstword.com/gtm-systems">',
              '<meta property="og:url" content="https://f1rstword.com/gtm-systems">',
              '<meta property="twitter:url" content="https://f1rstword.com/gtm-systems">'):
        assert h.count(a) == 1, a
        h = h.replace(a, a.replace('https://f1rstword.com/gtm-systems', URL))
    graph = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebPage', '@id': f'{URL}#page', 'url': URL, 'name': TITLE, 'description': DESC,
         'isPartOf': {'@id': f'{SITE}/#website'}, 'about': {'@id': f'{SITE}/gtm-systems#service'},
         'publisher': {'@id': f'{SITE}/#org'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': f'{SITE}/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Services', 'item': f'{SITE}/what-i-do'},
            {'@type': 'ListItem', 'position': 3, 'name': 'Pricing and ROI calculator', 'item': URL}]},
        {'@type': 'FAQPage', '@id': f'{URL}#faq', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]},
    ]}
    h = h.replace('@@JSONLD@@', '<script type="application/ld+json">\n' + json.dumps(graph, indent=2, ensure_ascii=False) + '\n  </script>')
    i = h.index('</style>')
    h = h[:i] + CSS + h[i:]

    link = '<li><a href="/pricing">Pricing &amp; ROI calculator</a></li>'
    assert nav.count(link) == 1
    nv = nav.replace(link, '<li><a href="/pricing" aria-current="page">Pricing &amp; ROI calculator</a></li>')

    ps = bp.price_span
    hero_mock = bp.mock({'title': 'Your estimate', 'rows': [['<b>Build</b> · from ₹1,00,000', 'One-time', 'yellow'],
                                                            ['<b>Payback</b>', 'Month 8', 'sky'],
                                                            ['<b>12-month return</b>', '1.3×', 'hot']]})
    step1 = (
        '\n        <fieldset class="calc-step">\n          <legend><span class="cs-num">Step 1</span><span class="cs-title">Your build</span></legend>'
        '\n          <p class="cs-sub">What you want built, and how big your market is.</p>'
        '\n          <div class="field"><label class="switch"><input type="checkbox" name="gtm" checked> GTM system (Parts 1 to 3: Revenue Systems, Market &amp; Signals, Automated Outbound)</label></div>'
        + rng('segments', 'ICP segments you sell to', 1, 5, 1, 1, 'o-segments', 'Each segment gets its own messaging, lists and sequences.').replace('class="field"', 'class="field gtm-only"', 1)
        + rng('accounts', 'Accounts in your target market', 0, 5, 1, 1, 'o-accounts').replace('class="field"', 'class="field gtm-only"', 1)
        + pills('channels', 'Outbound channels', [('email', 'Email'), ('linkedin', 'LinkedIn'), ('both', 'Email + LinkedIn')], 'linkedin', ' gtm-only')
        + pills('crm', 'Your CRM today', [('ok', 'New or in good shape'), ('cleanup', 'Needs a clean-up'), ('migrate', 'Moving to a new CRM')], 'ok', ' gtm-only')
        + pills('workflows', 'Workflow automations to add', [('0', 'None'), ('1', '1'), ('2', '2'), ('3', '3')], '0')
        + '\n          <div class="field"><label class="switch"><input type="checkbox" name="care"> Workflow care plan (monthly)</label></div>'
        + '\n          <p class="mini" aria-live="polite"><span>Build estimate</span><strong id="mini-build"></strong></p>'
        + '\n        </fieldset>')
    step2 = (
        '\n        <fieldset class="calc-step">\n          <legend><span class="cs-num">Step 2</span><span class="cs-title">Your numbers</span></legend>'
        '\n          <p class="cs-sub">Your own figures. Nothing here is a promise.</p>'
        + rng('deal', 'Average first-year deal value', 0, 12, 1, 3, 'o-deal')
        + rng('meetings', 'Qualified meetings the system books a month', 1, 40, 1, 6, 'o-meetings', 'For reference: mple.ai booked 100+ qualified demos in 3 months.')
        + rng('close', 'Meetings that become deals', 0, 50, 1, 15, 'o-close')
        + rng('margin', 'Gross margin on a deal', 10, 90, 5, 60, 'o-margin')
        + rng('ramp', 'Months before the first deals close', 0, 6, 1, 2, 'o-ramp', 'Your sales cycle, plus setup time.')
        + rng('running', 'Monthly running cost', 0, 150000, 5000, 25000, 'o-running', 'Your tools and data, plus the Evals retainer if you take it.')
        + '\n          <p class="mini" aria-live="polite"><span>Payback</span><strong id="mini-payback"></strong></p>'
        + '\n        </fieldset>')
    summary = f'''
      <aside class="summary" aria-labelledby="sum-h" aria-live="polite">
        <div class="sum-top">
          <span class="sum-k" id="sum-h">Build estimate</span>
          <strong class="sum-big" id="s-build">from {ps(100000, 2500)}</strong>
          <small>One-time. Starts with the {ps(20000, 500)} audit, which comes off the build.</small>
        </div>
        <div class="sum-body">
          <dl class="sum-grid">
            <div><dt>Running cost</dt><dd id="s-running"></dd></div>
            <div><dt>New deals</dt><dd id="s-deals"></dd></div>
            <div><dt>Gross profit</dt><dd id="s-gp"></dd></div>
            <div><dt>Payback</dt><dd id="s-payback"></dd></div>
            <div class="wide"><dt>12-month return</dt><dd id="s-roi"></dd></div>
          </dl>
          <p class="sum-net" id="s-net"></p>
          <div class="pay">
            <div class="pay-k"><span>Month 1</span><span>Cumulative position</span><span>Month 12</span></div>
            <div class="pay-bar" id="s-bar" aria-hidden="true"></div>
            <div class="pay-legend"><span><i style="background:#E7A7BE"></i>Still paying back</span><span><i style="background:#8FA9DA"></i>Ahead</span></div>
          </div>
          <div class="sum-cta">
            <button type="button" class="cta-btn" onclick="openContactModal()">Get your real quote <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M5 12h14M13 6l6 6-6 6" /></svg></button>
            <a class="calc-btn" href="/gtm-systems" style="justify-content:center">See what's included</a>
          </div>
          <p class="sum-note">An estimate, not a quote. Your price is confirmed after the audit. Prices exclude taxes and tools.</p>
        </div>
      </aside>'''
    faq = ''.join(f'\n      <details class="faq-item">\n        <summary>{esc(q)}</summary>\n        <p>{esc(a)}</p>\n      </details>' for q, a in FAQ)
    js = (ROOT / 'scripts' / 'calc.js').read_text()

    body = f'''  <!-- HERO -->
  <section class="hero">
    <div class="hero-eyebrow"><span class="dot"></span> Pricing &amp; ROI</div>
    <h1 class="hero-headline">Know the cost. See the return.</h1>
    <p class="hero-sub">Published starting prices, and a calculator that turns your own numbers into a build estimate and a payback month.</p>
    <div class="hero-art has-mock tint-peach" aria-hidden="true">{hero_mock}</div>
  </section>

  <svg class="wave-divider" viewBox="0 0 1440 60" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <path d="M0,30 C360,60 1080,0 1440,30 L1440,60 L0,60 Z" fill="#FFF6EE"/>
  </svg>

  <section class="service-section is-active" id="calculator" aria-labelledby="calculator-h">
    <div class="service-inner">
      <div class="band-head reveal">
        <span class="bh-kicker">Calculator</span>
        <h2 id="calculator-h">Estimate your build, then your return</h2>
        <p>Two steps. Move the sliders and the summary updates as you go.</p>
      </div>
      <noscript><p class="calc-noscript">The calculator needs JavaScript. The prices below work without it: the whole system starts from ₹1,00,000 / $2,500.</p></noscript>
      <div class="cur-toggle-slot"></div>
      <div class="calc">
        <form class="calc-form" id="calcForm" onsubmit="return false">{step1}{step2}
        </form>{summary}
      </div>
    </div>
  </section>

  <section class="band alt" id="ladder" aria-labelledby="ladder-h">
    <div class="service-inner">
      <div class="band-head reveal">
        <span class="bh-kicker">How pricing works</span>
        <h2 id="ladder-h">Four steps, no surprises</h2>
        <p>Start free, then a fixed-price audit. Everything after that is quoted from what the audit finds.</p>
      </div>
      <p class="swipe-hint" aria-hidden="true">Swipe for more →</p>
      <div class="price-grid snap-row">
        <div class="price-card"><span class="p-label">Step 1</span><h3>Diagnostic call</h3><div class="p-amount">Free</div><p>30 minutes, plus a written summary within 24 hours.</p></div>
        <div class="price-card featured"><span class="p-label">Step 2</span><h3>Positioning + GTM Audit</h3><div class="p-amount">{ps(20000, 500)}<small>fixed</small></div><p>About two weeks. Comes off the build within 30 days.</p></div>
        <div class="price-card"><span class="p-label">Step 3</span><h3>The whole system</h3><div class="p-amount"><span class="p-from">from</span>{ps(100000, 2500)}</div><p>Parts 1 to 3, built end to end. Single parts quoted after the audit.</p></div>
        <div class="price-card"><span class="p-label">Step 4</span><h3>Evals retainer</h3><div class="p-amount"><span class="p-scope">Scoped to your volume</span></div><p>Monthly reviews, tests and re-tuning.</p></div>
      </div>
      <p class="ladder-note">Workflow Automation: one workflow from {ps(20000, 500)}, three for {ps(50000, 1250)}, and a care plan from {ps(10000, 250)} a month. <a href="/workflow-automation">See Workflow Automation</a>.</p>
      <p class="price-note">Prices exclude taxes. INR for Indian clients, USD for international. Tools are paid by you, directly to the vendor. <strong>Founding clients:</strong> 25% off the first project.</p>
    </div>
  </section>

  <section class="band" id="depends" aria-labelledby="depends-h">
    <div class="service-inner">
      <div class="band-head reveal">
        <span class="bh-kicker">What moves the number</span>
        <h2 id="depends-h">What the estimate depends on</h2>
      </div>
      <div class="dep-grid">
        <div class="dep-card reveal"><h3>Adds scope</h3><ul><li>More ICP segments, each with its own messaging and sequences</li><li>A bigger target market to map and watch</li><li>Email and LinkedIn together</li><li>A CRM that needs a clean-up or a move</li><li>Workflow automations on top</li></ul></div>
        <div class="dep-card reveal"><h3>Not in the estimate</h3><ul><li>Software and data subscriptions, paid to the vendor</li><li>The Evals retainer, quoted by volume</li><li>Taxes</li><li>Ad spend or paid media</li></ul></div>
      </div>
    </div>
  </section>

  <section class="faq" id="faq" aria-labelledby="faq-heading">
    <div class="faq-inner">
      <h2 id="faq-heading">Questions about pricing</h2>{faq}
    </div>
  </section>

  <script>
{js}
  </script>

'''
    cta = '\n    <a class="calc-btn final-calc reveal delay-2" href="/pricing#calculator">Estimate cost &amp; ROI →</a>'
    assert tail.count(cta) == 1
    tail = tail.replace(cta, '')
    (ROOT / 'pricing.html').write_text(h + nv + body + tail)
    print('pricing.html')


if __name__ == '__main__':
    main()

"""Builds self-assessment.html from revenue-systems.html (shell) + the question data below.

Run: python3 scripts/build_assessment.py
Edit questions, scoring or result copy here, then rebuild. The page shell (nav, footer,
modal, fonts) is copied from revenue-systems.html, so rebuild after site-wide edits.
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHELL = os.path.join(ROOT, 'revenue-systems.html')
OUT = os.path.join(ROOT, 'self-assessment.html')
URL = 'https://f1rstword.com/self-assessment'
CAL = 'https://cal.com/rudra-trivedi-gtm/30min'
CORE = os.path.join(ROOT, 'worker', 'core.js')
DATA_JS = os.path.join(ROOT, 'worker', 'data.js')
TITLE = 'Revenue Leak Self-Assessment: find where B2B revenue leaks | Rudra Trivedi'
DESC = ('A free 4-minute self-assessment for B2B teams. Answer 21 plain questions about targeting, '
        'follow-up, CRM, onboarding and renewals, and see your leak map on the spot.')
e = html.escape

# ---------------------------------------------------------------- questions
# kind: radio | check | text. Scored options: (label, score 0-3). 'na' = does not apply (left out of the score),
# 'ns' = not sure (counted separately: not seeing a stage is a finding in itself).
STEPS = [
    ('Your business', 'So the results fit you.', [
        dict(id='sell', q='What do you sell?', opts=['B2B software (SaaS or AI)', 'B2B services or an agency',
             'A physical product to businesses', 'A consumer (D2C) product', 'A local business', 'Something else']),
        dict(id='role', q="What's your role?", opts=['Founder or CEO', 'Sales or revenue leader', 'Marketing leader',
             'RevOps or operations', 'Something else']),
        dict(id='deal', q='What does a typical new customer pay you in the first year?', hint='Roughly, in US dollars.',
             opts=['Under $5k', '$5k to $25k', '$25k to $100k', 'Over $100k', 'Not sure yet']),
        dict(id='team', q='Who sells today?', opts=['Just the founder', 'The founder plus 1 or 2 people',
             'A sales team of 3 to 10', 'A sales team of more than 10']),
        dict(id='source', kind='check', q='Where do most new deals come from?', hint='Pick all that apply.',
             opts=['Outbound (email, LinkedIn, calls)', 'Inbound (website, content, ads)', 'Referrals and word of mouth',
                   'Partners or marketplaces', 'Events']),
        dict(id='crm', q='Where does your pipeline live?', opts=['HubSpot', 'Salesforce', 'Zoho', 'Pipedrive',
             'Another CRM', 'Spreadsheets', 'Nowhere in one place']),
        dict(id='custs', q='How many paying customers do you have?', opts=['None yet', '1 to 10', '11 to 50',
             '51 to 200', 'More than 200']),
    ]),
    ('Finding and winning customers', 'Before the deal closes.', [
        dict(id='s_target', stage='aware', q='How do you decide which companies to go after?', scored=[
            ('We have a written ideal customer profile, and our list is built and checked against it', 3),
            ('We know our ideal customer, but the list is built loosely', 2),
            ('We go after anyone who might buy', 0)], ns=True),
        dict(id='s_msg', stage='edu', q='When you send outreach or run campaigns, what usually happens?', scored=[
            ('Replies come in steadily, and many turn into meetings', 3),
            ('We get replies, but few turn into meetings', 1.5),
            ('Mostly silence', 0)], na="We don't do outreach or campaigns yet", ns=True),
        dict(id='s_speed', stage='select', q='When a lead raises a hand (a reply, a demo request, a form), how long until someone gets back to them?', scored=[
            ('Within an hour', 3), ('The same day', 2), ('A day or more, or it depends who sees it', 0)],
            ns="Not sure, we don't track it"),
        dict(id='s_owner', stage='select', q='Does every open lead have an owner and a dated next step?', scored=[
            ('Yes, every one, in our CRM', 3), ('Most of them', 2), ("Many don't", 0)], ns=True),
        dict(id='s_fcst', stage='commit', q="How sure are you about this quarter's pipeline number?", scored=[
            ('Sure. I can explain every deal in it', 3), ('Roughly sure', 2), ("It's mostly a guess", 1),
            ("We don't have a pipeline number", 0)], ns=False),
    ]),
    ('After the sale, and your data', 'Where most teams have never looked.', [
        dict(id='s_handoff', stage='onboard', q='After a deal closes, how does the customer reach the people who onboard them?', scored=[
            ('A set handoff with the deal notes, every time', 3), ('A quick call or message, it varies', 1.5),
            ('The customer often has to reach out first', 0)], na='No customers yet', ns=True),
        dict(id='s_risk', stage='impact', q='How do you find out a customer might leave?', scored=[
            ('We watch usage or health, and see it weeks ahead', 3), ('We check in before the renewal', 2),
            ("When they tell us, or when they don't renew", 0)], na='Too early to tell', ns=True),
        dict(id='s_grow', stage='growth', q='How do upsells and referrals happen?', scored=[
            ('We plan them: we know who is ready, and we ask', 3), ('Sometimes, when someone remembers', 1.5),
            ('Only when the customer asks', 0)], na='Too early for this', ns=True),
        dict(id='s_view', stage='data', q='Can you see your whole funnel, first touch to renewal, in one place?', scored=[
            ('Yes, one live report we trust', 3), ('Parts of it, in a few places', 1.5),
            ('Only by stitching spreadsheets together', 0)], ns=True),
        dict(id='s_crm', stage='data', q='How much do you trust the data in your CRM?', scored=[
            ("Fully. It's kept clean", 3), ('Mostly, with gaps', 2), ("Not much. It's messy or out of date", 0),
            ("We don't use a CRM", 0)], ns=True),
    ]),
    ('What you want', 'Last four. Then your leak map.', [
        dict(id='first', q='If you could fix one thing first, what would it be?', opts=[
            'Finding the right accounts', 'Outreach that books meetings', 'Faster follow-up, no lead lost',
            'A CRM and pipeline I can trust', 'Onboarding and the sales to CS handoff', 'Keeping and growing customers',
            "Not sure, that's why I'm here"]),
        dict(id='shape', q='Which sounds most like you?', opts=['We have a system, but it leaks',
             "We've outgrown founder-led sales and spreadsheets", "We're starting from zero", 'Not sure']),
        dict(id='when', q='When do you want it fixed?', opts=['This month', 'This quarter', 'This year', 'Just exploring']),
        dict(id='pain', kind='text', q="In a sentence or two, what's the most painful part right now?", hint='Optional, but it helps.'),
    ]),
]

# stage -> name, bowtie group, what a leak here usually looks like, a first fix, metric to watch (names as on /revenue-systems)
STAGES = {
    'aware':   ('Awareness', 'Demand', 'You spend effort on accounts that were never going to buy.',
                'Write down who your best five customers are and what they share, then rebuild your list from that.', 'ICP fit rate'),
    'edu':     ('Education', 'Demand', 'People hear from you, but the message is not about their problem.',
                'Rewrite your first message around one problem your best customers had, in their words.', 'Reply rate'),
    'select':  ('Selection', 'Acquisition', 'Hands go up and nobody owns the next step, so leads cool off.',
                'Give every new lead an owner and a reply within the hour, and check it daily.', 'Speed to lead'),
    'commit':  ('Commit', 'Acquisition', 'Deals look alive in the pipeline long after they died.',
                'Review every open deal against a dated next step, and close out the ones with none.', 'Win rate'),
    'onboard': ('Onboarding', 'Retention', 'What sales promised never reaches the people who deliver it.',
                'Make one handoff note mandatory before a deal is marked won.', 'Time to first value'),
    'impact':  ('Impact', 'Retention', 'Customers drift away and you hear about it at renewal.',
                'Pick two signals that show a customer is healthy, and look at them every week.', 'Gross revenue retention'),
    'growth':  ('Growth', 'Expansion', 'Happy customers would buy more or refer you, but nobody asks.',
                'List the customers getting the most value, and plan a conversation with each this quarter.', 'Net revenue retention'),
    'data':    ('Data and reporting', 'All stages', "You can't see where the funnel breaks, so you fix the wrong thing.",
                'Agree on one source of truth for the pipeline, and clean the fields everyone actually uses.', 'Pipeline coverage'),
}

# ---------------------------------------------------------------- markup
n = 0
DATA_Q = []

steps_html = ''
for si, (title, sub, qs) in enumerate(STEPS):
    blocks = ''
    for q in qs:
        n += 1
        name = q['id']
        DATA_Q.append(dict(id=q['id'], n=n, q=q['q'], kind=q.get('kind', 'radio'), req=q.get('kind', 'radio') == 'radio',
                           stage=q.get('stage'), opts=[]))
        kind = q.get('kind', 'radio')
        hint = f'<span class="as-hint">{e(q["hint"])}</span>' if q.get('hint') else ''
        if kind == 'text':
            blocks += (f'<div class="as-q as-text" data-q="{q["id"]}"><label class="as-legend" for="as-{q["id"]}">'
                       f'<span class="as-n">{n}</span>{e(q["q"])}{hint}</label>'
                       f'<textarea id="as-{q["id"]}" name="{name}" rows="3" maxlength="1200" placeholder="e.g. Demo requests sit in a shared inbox for days."></textarea></div>\n')
            continue
        opts = ''
        if 'scored' in q:
            items = [(l, s, 'score') for l, s in q['scored']]
            if q.get('na'):
                items.append((q['na'], '', 'na'))
            if q.get('ns'):
                items.append((q['ns'] if isinstance(q['ns'], str) else 'Not sure', '', 'ns'))
        else:
            items = [(l, '', 'ctx') for l in q['opts']]
        for label, score, t in items:
            DATA_Q[-1]['opts'].append({k: v for k, v in (('label', label), ('s', score if t == 'score' else None), ('t', t if t in ('na', 'ns') else None)) if v is not None})
        for oi, (label, score, t) in enumerate(items):
            typ = 'checkbox' if kind == 'check' else 'radio'
            data = f' data-s="{score}"' if t == 'score' else (f' data-t="{t}"' if t in ('na', 'ns') else '')
            opts += (f'<label class="opt{" opt-soft" if t in ("na", "ns") else ""}"><input type="{typ}" name="{name}" value="{e(label)}"{data}>'
                     f'<span>{e(label)}</span></label>')
        stage = f' data-stage="{q["stage"]}"' if q.get('stage') else ''
        req = ' data-req="1"' if kind == 'radio' else ''
        blocks += (f'<fieldset class="as-q" data-q="{q["id"]}"{stage}{req}><legend class="as-legend"><span class="as-n">{n}</span>'
                   f'{e(q["q"])}{hint}</legend><div class="opts">{opts}</div>'
                   f'<p class="as-err" hidden>{"Pick one to go on. “Not sure” is a fine answer." if q.get("ns") else "Pick the closest one to go on."}</p></fieldset>\n')
    steps_html += (f'<section class="as-step" data-step="{si}" aria-labelledby="as-h{si}">'
                   f'<header class="as-step-head"><span class="as-step-n">Part {si + 1} of {len(STEPS)}</span>'
                   f'<h2 id="as-h{si}" tabindex="-1">{e(title)}</h2><p>{e(sub)}</p></header>\n{blocks}</section>\n')
TOTAL = n

main = f'''  <main id="main">

  <section class="hero rs-hero as-hero">
    <div class="hero-eyebrow"><span class="dot"></span> Free self-assessment</div>
    <h1 class="hero-headline"><span>Where is your</span> <span>revenue leaking?</span></h1>
    <p class="hero-sub">{TOTAL} plain questions, about 4 minutes. At the end, your leak map shows here and a PDF copy goes to your inbox.</p>
    <div class="hero-ctas"><a class="cta-btn" href="#assessment">Start the check <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a></div>
  </section>

  <svg class="wave-divider" viewBox="0 0 1440 60" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <path d="M0,30 C360,60 1080,0 1440,30 L1440,60 L0,60 Z" fill="#FFF6EE"/>
  </svg>

  <section class="band as-band" id="assessment" aria-label="Self-assessment">
    <div class="as-wrap">
      <div class="as-progress" aria-hidden="true"><span class="as-bar"><i></i></span><span class="as-count"></span></div>
      <form id="asForm" class="as-form" action="/api/assessment" method="POST">
        <input type="text" name="_gotcha" tabindex="-1" autocomplete="off" style="display:none !important" aria-hidden="true">
{steps_html}

        <fieldset class="as-send" id="as-send">
          <legend class="as-legend"><span class="as-step-n">Last step</span>Where should I send your results?</legend>
          <p class="as-send-sub">Your leak map and verdict show on the next screen, and a one-page PDF with your first fixes goes to your inbox.</p>
          <div class="as-fields">
            <label>Name<input type="text" name="name" autocomplete="name" required minlength="2"></label>
            <label>Work email<input type="email" name="email" autocomplete="email" required></label>
            <label class="as-wide">Company website <small>(optional)</small><input type="text" name="website" autocomplete="url" placeholder="company.com"></label>
          </div>
          <input type="hidden" name="from" value="">
          <button type="submit" class="cta-btn as-submit">Show my results <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button>
          <p class="as-send-msg" role="alert" hidden></p>
          <p class="as-note">Your answers come to me too, so if you write back I already have the context. No newsletter, no sharing.</p>
          <p class="as-or">Rather talk it through? <a class="link-btn" href="{CAL}" target="_blank" rel="noopener">Book a free 30-min call</a></p>
        </fieldset>

        <div class="as-nav">
          <button type="button" class="svc-btn as-back">← Back</button>
          <button type="button" class="cta-btn as-next">Next <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button>
        </div>

        <section class="as-results" id="as-results" aria-labelledby="as-res-h" hidden>
          <header class="as-step-head"><span class="as-step-n">Your leak map</span><h2 id="as-res-h" tabindex="-1">Here is where it leaks.</h2>
            <p class="as-summary"></p><p class="as-done" role="status" hidden></p></header>
          <div class="as-verdict" aria-live="polite"><p class="as-v-kicker">Do you need me?</p><h3 class="as-v-title"></h3><p class="as-v-line"></p>
            <p class="as-v-cta" hidden><a class="cta-btn" href="{CAL}" target="_blank" rel="noopener"><span></span> <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a><small></small></p>
            <p class="as-v-soft" hidden><a href="{CAL}" target="_blank" rel="noopener"></a></p></div>
          <ol class="as-map" aria-label="Stage by stage"></ol>
          <p class="as-legend-row" aria-hidden="true"><span class="b-leak">Leaking</span><span class="b-patch">Patchy</span><span class="b-solid">Solid</span><span class="b-unk">Can't see it</span><span class="b-na">Not yet</span></p>
          <h3 class="as-sub-h">Start here</h3>
          <div class="as-top"></div>
          <p class="as-more">How the stages connect: <a href="/revenue-systems#picture">the full bowtie on Revenue Systems</a>.</p>
        </section>

      </form>
    </div>
  </section>

  </main>
'''

CSS = r'''
.as-hero{padding-bottom:clamp(4rem,7vw,5rem)}
.as-band{padding-top:clamp(2rem,4vw,3rem);scroll-margin-top:72px}
.as-wrap{max-width:760px;margin:0 auto}
.as-progress{display:none;align-items:center;gap:.8rem;position:sticky;top:84px;z-index:5;background:var(--cream);padding:.55rem 0;margin-bottom:.5rem}
.as-js .as-progress{display:flex}
.as-bar{flex:1;height:12px;border:2px solid var(--ink);border-radius:999px;background:#FFFDF9;overflow:hidden}
.as-bar i{display:block;height:100%;width:0;background:var(--coral);transition:width .3s}
.as-count{font-size:.85rem;font-weight:700;white-space:nowrap}
.as-step{margin-bottom:2.5rem}
.as-js .as-step[hidden],.as-js .as-results[hidden],.as-js .as-send[hidden]{display:none}
.as-step-head{margin-bottom:1.25rem}
.as-step-n{display:inline-block;font-size:.78rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--coral-dark)}
.as-step-head h2{font-family:'Fraunces',serif;font-weight:800;font-size:clamp(1.6rem,3.4vw,2.2rem);line-height:1.15;margin:.25rem 0 .3rem;outline:none}
.as-step-head p{color:var(--ink-soft);margin:0}
.as-q{border:0;margin:0 0 1.5rem;padding:0;min-width:0}
.as-legend{display:block;font-family:'Fraunces',serif;font-weight:800;font-size:1.12rem;line-height:1.3;margin-bottom:.65rem;padding:0;color:var(--ink)}
.as-n{display:inline-grid;place-items:center;min-width:1.7rem;height:1.7rem;margin-right:.5rem;border-radius:50%;border:1.5px solid var(--ink);background:#FFF1B8;font-family:'Space Grotesk',sans-serif;font-size:.78rem;font-weight:700;vertical-align:2px}
.as-hint{display:block;font-family:'Space Grotesk',sans-serif;font-weight:500;font-size:.85rem;color:var(--ink-soft);margin:.2rem 0 0 2.25rem}
.opts{display:flex;flex-wrap:wrap;gap:.5rem}
.opt{position:relative;display:block;cursor:pointer}
.opt input{position:absolute;opacity:0;width:1px;height:1px}
.opt span{display:block;padding:.6rem .95rem;background:#FFFDF9;border:2px solid var(--ink);border-radius:14px;font-size:.95rem;font-weight:600;line-height:1.35;box-shadow:3px 3px 0 var(--ink);transition:transform .12s,box-shadow .12s,background .12s}
.opt:hover span{transform:translate(-1px,-1px);box-shadow:4px 4px 0 var(--ink)}
.opt input:checked+span{background:var(--coral);color:#FFFDF9}
.opt input:focus-visible+span{outline:3px solid var(--coral-dark);outline-offset:3px}
.opt-soft span{border-style:dashed;box-shadow:none;color:var(--ink-soft);font-weight:500}
.opt-soft input:checked+span{background:var(--ink);color:#FFFDF9;border-style:solid}
.as-q[data-stage] .opts{flex-direction:column;align-items:stretch}
.as-q[data-stage] .opt-soft{align-self:flex-start}
.as-q[data-stage] .opts{display:grid;grid-template-columns:1fr}
.as-q[data-stage] .opt-soft{display:inline-block;justify-self:start}
.as-text textarea{width:100%;font:inherit;font-size:.98rem;padding:.75rem .9rem;border:2px solid var(--ink);border-radius:14px;background:#FFFDF9;resize:vertical}
.as-err{color:var(--coral-dark);font-weight:700;font-size:.88rem;margin:.5rem 0 0}
.as-q.is-missing .opt span{border-color:var(--coral-dark)}
.as-nav{display:none;justify-content:space-between;gap:1rem;margin-top:.5rem}
.as-js .as-nav{display:flex}
.as-nav .as-back[hidden]{visibility:hidden;display:inline-flex}
.as-nav .as-next{margin-left:auto}.as-js .as-nav .as-next[hidden]{display:none}.as-send+.as-nav{margin-top:-1rem}
.as-results{margin-top:.5rem}
.as-summary{font-size:1.05rem;color:var(--ink)!important}
.as-map{list-style:none;margin:0;padding:0;display:grid;gap:.45rem}
.as-map li{display:grid;grid-template-columns:9.5rem 1fr 6.5rem;align-items:center;gap:.8rem;padding:.5rem .8rem;background:#FFFDF9;border:2px solid var(--ink);border-radius:14px}
.as-map .m-name{font-weight:700;font-size:.95rem}
.as-map .m-name small{display:block;font-weight:500;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-soft)}
.as-map .m-bar{height:10px;border-radius:999px;background:var(--cream-2);border:1.5px solid var(--ink);overflow:hidden}
.as-map .m-bar i{display:block;height:100%}
.as-map .m-band{justify-self:end;font-size:.75rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:.15rem .55rem;border-radius:999px;border:1.5px solid var(--ink)}
.b-leak,.m-leak .m-band,.m-leak .m-bar i{background:var(--coral);color:#FFFDF9}
.b-patch,.m-patch .m-band,.m-patch .m-bar i{background:#FFD5A0}
.b-solid,.m-solid .m-band,.m-solid .m-bar i{background:#8FA9DA}
.b-unk,.m-unk .m-band{background:#FFFDF9;border-style:dashed!important}
.b-na,.m-na .m-band{background:var(--cream-2);color:var(--ink-soft)}
.m-na{opacity:.65}
.as-legend-row{display:flex;flex-wrap:wrap;gap:.4rem;margin:.7rem 0 0;font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.06em}
.as-legend-row span{padding:.1rem .5rem;border:1.5px solid var(--ink);border-radius:999px}
.as-sub-h{font-family:'Caveat',cursive;font-weight:700;font-size:1.6rem;color:var(--coral-dark);margin:1.6rem 0 .5rem}
.as-top{display:grid;gap:.8rem}
.as-card{background:#FFFDF9;border:2px solid var(--ink);border-left-width:8px;border-radius:16px;padding:.9rem 1.1rem;box-shadow:4px 4px 0 var(--ink)}
.as-card h4{font-family:'Fraunces',serif;font-weight:800;font-size:1.15rem;margin:0 0 .3rem}
.as-card p{margin:.2rem 0;font-size:.95rem;line-height:1.5}
.as-card b{font-weight:700}
.as-card.m-leak{border-left-color:var(--coral)}.as-card.m-patch{border-left-color:#F5B56A}.as-card.m-unk{border-left-style:dashed}
.as-verdict{margin:1.4rem 0 0;padding:1.1rem 1.2rem;border:2px solid var(--ink);border-radius:20px;background:#FFFDF9;box-shadow:5px 5px 0 var(--ink)}
.as-verdict.v-now{background:#FFEDD9;border-left:10px solid var(--coral)}
.as-verdict.v-diy{background:#FFF1B8}
.as-verdict.v-good{background:#E4ECF8}
.as-verdict.v-nofit{background:var(--cream-2);border-style:dashed}
.as-v-kicker{margin:0;font-family:'Caveat',cursive;font-weight:700;font-size:1.35rem;color:var(--coral-dark)}
.as-v-title{font-family:'Fraunces',serif;font-weight:900;font-size:clamp(1.4rem,3vw,1.8rem);line-height:1.15;margin:.1rem 0 .35rem}
.as-v-line{margin:0;font-size:1rem;line-height:1.5}
.as-v-cta{margin:1rem 0 0;display:flex;flex-direction:column;align-items:flex-start;gap:.5rem}
.as-v-cta small{font-size:.86rem;color:var(--ink-soft)}
.as-v-soft{margin:.8rem 0 0}.as-v-soft a{color:var(--coral-dark);font-weight:700}
.as-js .as-v-cta[hidden],.as-js .as-v-soft[hidden],.as-sub-h[hidden]{display:none}
@media (max-width:520px){.as-v-cta .cta-btn{width:100%;justify-content:center;text-align:center}}
.as-fit{margin:1.2rem 0 0;padding:.8rem 1rem;border:2px dashed var(--ink);border-radius:14px;background:#FFF1B8;font-size:.95rem}
.as-more{margin-top:1rem;font-size:.92rem}
.as-more a{color:var(--coral-dark);font-weight:700}
.as-send{margin:.5rem 0 2rem;padding:1.3rem 1.3rem 1.1rem;border:2px solid var(--ink);border-radius:22px;background:var(--cream-2);box-shadow:5px 5px 0 var(--ink);min-width:0}
.as-send .as-legend{font-size:1.4rem;float:left;width:100%;outline:none}.as-send .as-legend .as-step-n{display:block;margin-bottom:.2rem}.as-send-msg{color:var(--coral-dark);font-weight:700;margin:.6rem 0 0}.as-js .as-send-msg[hidden]{display:none}.as-done{margin:.8rem 0 0}
.as-send-sub{clear:both;margin:0 0 1rem;color:var(--ink-soft)}
.as-fields{display:grid;grid-template-columns:1fr 1fr;gap:.8rem;margin-bottom:1rem}
.as-fields label{display:flex;flex-direction:column;gap:.3rem;font-weight:700;font-size:.88rem}
.as-fields .as-wide{grid-column:1/-1}
.as-fields small{font-weight:500;color:var(--ink-soft)}
.as-fields input{font:inherit;font-weight:500;font-size:.98rem;padding:.65rem .8rem;border:2px solid var(--ink);border-radius:12px;background:#FFFDF9}
.as-note,.as-or{font-size:.84rem;color:var(--ink-soft);margin:.7rem 0 0}
.as-done{font-weight:700;color:var(--ink);background:#FFFDF9;border:2px solid var(--ink);border-radius:12px;padding:.6rem .9rem}
.link-btn{background:none;border:0;padding:0;font:inherit;font-weight:700;color:var(--ink);border-bottom:2px solid var(--ink);cursor:pointer}
@media (max-width:640px){.as-map li{grid-template-columns:1fr auto;gap:.35rem .6rem}.as-map .m-bar{grid-column:1/-1;grid-row:2}.as-fields{grid-template-columns:1fr}.as-progress{top:76px}.opt span{font-size:.92rem}}
'''

JS = r'''
    /* ---------- SELF-ASSESSMENT ---------- */
    (function () {
      const form = document.getElementById('asForm'); if (!form) return;
      const DATA = __DATA__;
__CORE__
      const steps = [...form.querySelectorAll('.as-step')], results = document.getElementById('as-results'), send = document.getElementById('as-send');
      const back = form.querySelector('.as-back'), next = form.querySelector('.as-next');
      const bar = document.querySelector('.as-bar i'), count = document.querySelector('.as-count');
      const TOTAL = form.querySelectorAll('.as-q').length;
      let cur = 0, result = null;
      document.querySelector('.as-wrap').classList.add('as-js');
      send.hidden = true;

      function answered() {
        return [...form.querySelectorAll('.as-q')].filter(q => q.querySelector('input:checked') || (q.querySelector('textarea') && q.querySelector('textarea').value.trim())).length;
      }
      function progress() {
        const a = answered();
        bar.style.width = (cur > steps.length ? 100 : cur === steps.length ? 96 : Math.round(a / TOTAL * 100)) + '%';
        count.textContent = cur > steps.length ? 'Done' : cur === steps.length ? 'Last step' : (a + ' of ' + TOTAL + ' answered');
      }
      function go(i, focus) {
        cur = i;
        steps.forEach((s, j) => s.hidden = j !== i);
        send.hidden = i !== steps.length; results.hidden = i !== steps.length + 1;
        back.hidden = i === 0; next.hidden = i >= steps.length;
        form.querySelector('.as-nav').style.display = i > steps.length ? 'none' : '';
        next.firstChild.textContent = i === steps.length - 1 ? 'See my results ' : 'Next ';
        progress();
        if (focus) {
          const h = i < steps.length ? steps[i].querySelector('h2') : i === steps.length ? send.querySelector('legend') : results.querySelector('h2');
          if (i === steps.length) h.tabIndex = -1;
          document.getElementById('assessment').scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
          h.focus({preventScroll: true});
        }
      }
      function check(step) {
        let first = null;
        step.querySelectorAll('.as-q[data-req]').forEach(q => {
          const ok = !!q.querySelector('input:checked');
          q.classList.toggle('is-missing', !ok); q.querySelector('.as-err').hidden = ok;
          if (!ok && !first) first = q;
        });
        if (first) { first.scrollIntoView({block: 'center', behavior: 'smooth'}); first.querySelector('input').focus({preventScroll: true}); }
        return !first;
      }
      form.addEventListener('change', ev => {
        const q = ev.target.closest('.as-q');
        if (q && q.querySelector('input:checked')) { q.classList.remove('is-missing'); const er = q.querySelector('.as-err'); if (er) er.hidden = true; }
        progress();
      });
      form.addEventListener('input', progress);
      next.addEventListener('click', () => {
        if (!check(steps[cur])) return;
        if (cur === steps.length - 1) { render(); go(steps.length, true); } else go(cur + 1, true);
      });
      back.addEventListener('click', () => go(Math.max(0, cur - 1), true));

      function collect() {
        const ans = {};
        DATA.questions.forEach(q => {
          if (q.kind === 'text') { const t = form.elements[q.id]; if (t && t.value.trim()) ans[q.id] = t.value.trim(); }
          else if (q.kind === 'check') { const v = [...form.querySelectorAll('input[name="' + q.id + '"]:checked')].map(i => i.value); if (v.length) ans[q.id] = v; }
          else { const c = form.querySelector('input[name="' + q.id + '"]:checked'); if (c) ans[q.id] = c.value; }
        });
        return ans;
      }
      const esc = t => String(t).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
      function render() {
        result = evaluate(collect(), DATA);
        const map = results.querySelector('.as-map'); map.innerHTML = '';
        result.rows.forEach(r => {
          const li = document.createElement('li'); li.className = 'm-' + r.band;
          const w = r.s === null ? 0 : Math.max(6, r.pct);
          li.innerHTML = '<span class="m-name">' + esc(r.name) + '<small>' + esc(r.group) + '</small></span><span class="m-bar"><i style="width:' + w + '%"></i></span><span class="m-band">' + r.label + '</span>';
          map.appendChild(li);
        });
        const v = result.verdict, top = result.top;
        results.querySelector('.as-summary').textContent = result.summary + (top.length ? ' Start with ' + top[0].name.toLowerCase() + '.' : '');
        const vb = results.querySelector('.as-verdict'); vb.className = 'as-verdict v-' + v.key;
        vb.querySelector('.as-v-title').textContent = v.title;
        vb.querySelector('.as-v-line').textContent = v.line;
        const book = bookingUrl(result, DATA), cta = vb.querySelector('.as-v-cta'), soft = vb.querySelector('.as-v-soft');
        cta.hidden = v.key !== 'now'; soft.hidden = v.key !== 'diy';
        if (v.key === 'now') { cta.querySelector('a').href = book; cta.querySelector('span').textContent = v.cta; cta.querySelector('small').textContent = v.ctaSub; }
        if (v.key === 'diy') { soft.querySelector('a').href = book; soft.querySelector('a').textContent = v.cta + ' →'; }
        form.querySelector('.as-or a').href = book;
        const box = results.querySelector('.as-top'); box.innerHTML = '';
        top.forEach(r => {
          const d = document.createElement('div'); d.className = 'as-card m-' + r.band;
          d.innerHTML = '<h4>' + esc(r.name) + ' <small>· ' + r.label + '</small></h4>' +
            (r.band === 'unk' ? "<p>You answered “not sure” here. Not being able to see a stage is a leak in itself.</p>" : '<p>' + esc(r.means) + '</p>') +
            '<p><b>First fix:</b> ' + esc(r.fix) + '</p><p><b>Watch:</b> ' + esc(r.metric) + '</p>';
          box.appendChild(d);
        });
        results.querySelector('.as-sub-h').hidden = !top.length;
      }

      // Fallback if the email service is down: send the same answers to Rudra through the contact form service.
      async function fallback(payload) {
        const fd = new FormData();
        fd.append('_subject', 'Self-assessment (PDF email failed): ' + result.subject);
        fd.append('name', payload.name); fd.append('email', payload.email); fd.append('Website', payload.website || '');
        fd.append('Verdict', result.verdict.title); fd.append('Fit (internal)', result.fit.text);
        fd.append('Leak map', result.mapText); fd.append('Top leaks', result.topText); fd.append('Not sure count', String(result.notSure));
        DATA.questions.forEach(q => { const a = payload.answers[q.id]; if (a) fd.append(String(q.n).padStart(2, '0') + '. ' + q.q, Array.isArray(a) ? a.join(', ') : a); });
        fd.append('Came from', payload.from || '(direct or another site)');
        const r = await fetch('https://formspree.io/f/xbdnlrwr', {method: 'POST', body: fd, headers: {Accept: 'application/json'}});
        if (!r.ok) throw new Error('fallback ' + r.status);
      }

      form.addEventListener('submit', async ev => {
        ev.preventDefault();
        if (cur !== steps.length) return;
        const name = form.elements['name'], email = form.elements['email'];
        if (!name.checkValidity() || !email.checkValidity()) { (name.checkValidity() ? email : name).reportValidity(); return; }
        let from = ''; try { const u = new URL(document.referrer); if (u.origin === location.origin) from = u.pathname; } catch (e) {}
        const payload = {answers: collect(), name: name.value.trim(), email: email.value.trim(), website: (form.elements['website'].value || '').trim(),
                         from, _gotcha: form.elements['_gotcha'].value};
        const btn = form.querySelector('.as-submit'), done = form.querySelector('.as-done'), msgEl = form.querySelector('.as-send-msg');
        btn.disabled = true; btn.firstChild.textContent = 'One moment... '; msgEl.hidden = true;
        const finish = msg => { done.textContent = msg; done.hidden = false; btn.disabled = false; btn.firstChild.textContent = 'Show my results '; go(steps.length + 1, true); };
        let res = null;
        try {
          const r = await fetch('/api/assessment', {method: 'POST', body: JSON.stringify(payload), headers: {'Content-Type': 'application/json', Accept: 'application/json'}});
          res = await r.json().catch(() => null);
          if (r.status === 429) { btn.disabled = false; btn.firstChild.textContent = 'Show my results '; msgEl.textContent = 'Too many tries. Please wait a minute and try again.'; msgEl.hidden = false; return; }
          if (r.status === 400 && res && (res.error === 'email' || res.error === 'name')) { btn.disabled = false; btn.firstChild.textContent = 'Show my results '; msgEl.textContent = res.error === 'email' ? 'Please check your email address.' : 'Please add your name.'; msgEl.hidden = false; return; }
          if (!r.ok || !res || !res.ok) throw new Error(r.status);
        } catch (e) {
          try { await fallback(payload); finish("I got your answers, but the PDF email didn't go out. I'll send your leak map by hand within a day."); }
          catch (e2) { finish("Your results are below, but nothing could be sent just now. For a PDF copy, email rudra@f1rstword.com."); }
          return;
        }
        finish(res.visitor === false ? "I got your answers, but the PDF email to you didn't go out. I'll send it by hand within a day."
                                     : 'Your PDF copy is on its way. Check your inbox (and spam, just in case).');
      });
      go(0, false);
    })();
'''

# shared data for the page and the Worker
DATA = dict(cal=CAL, order=['aware', 'edu', 'select', 'commit', 'onboard', 'impact', 'growth', 'data'],
            stages={k: dict(name=v[0], group=v[1], means=v[2], fix=v[3], metric=v[4]) for k, v in STAGES.items()},
            questions=[{k: v for k, v in q.items() if v is not None} for q in DATA_Q])
open(DATA_JS, 'w', encoding='utf-8').write('// Generated by scripts/build_assessment.py. Do not edit.\nexport const DATA = ' + json.dumps(DATA, indent=1, ensure_ascii=False) + ';\n')
core = open(CORE, encoding='utf-8').read()
core = re.sub(r'^export ', '', core, flags=re.M)
core = '\n'.join('      ' + l if l.strip() else '' for l in core.split('\n'))
JS = JS.replace('__DATA__', json.dumps(DATA, ensure_ascii=False)).replace('__CORE__', core)

# ---------------------------------------------------------------- assemble
s = open(SHELL, encoding='utf-8').read()
head, rest = s.split('  <main id="main">', 1)
_, tail = rest.split('  </main>\n', 1)

old_title = re.search(r'<title>(.*?)</title>', head).group(1)
head = head.replace(old_title, e(TITLE, quote=False))
head = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m.group(1) + e(DESC), head)
head = head.replace('https://f1rstword.com/revenue-systems"', URL + '"')
schema = {
    '@context': 'https://schema.org', '@graph': [
        {'@type': 'WebPage', '@id': URL + '#webpage', 'url': URL, 'name': TITLE, 'description': DESC,
         'isPartOf': {'@id': 'https://f1rstword.com/#website'}, 'author': {'@id': 'https://f1rstword.com/#person'},
         'about': 'B2B revenue systems: targeting, outreach, follow-up, CRM, onboarding, retention and expansion'},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': 'https://f1rstword.com/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Revenue Systems', 'item': 'https://f1rstword.com/revenue-systems'},
            {'@type': 'ListItem', 'position': 3, 'name': 'Self-assessment', 'item': URL}]}]}
head = re.sub(r'<script type="application/ld\+json">.*?</script>',
              lambda m: '<script type="application/ld+json">\n' + json.dumps(schema, indent=2, ensure_ascii=False) + '\n  </script>', head, count=1, flags=re.S)
head = head.replace('</head>', '  <style>' + CSS + '</style>\n</head>')
# the modal on this page should not point back here
tail = re.sub(r'\s*<a class="modal-assess"[^>]*>.*?</a>', '', tail, flags=re.S)
tail = tail.replace('    /* ---------- MODAL ---------- */', JS + '\n    /* ---------- MODAL ---------- */', 1)
open(OUT, 'w', encoding='utf-8').write(head + main + tail)
print(f'self-assessment.html: {TOTAL} questions')

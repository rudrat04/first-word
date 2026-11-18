#!/usr/bin/env python3
"""Build the four GTM Systems part pages.

Content lives in content/gtm-parts/parts.json. The page shell (head, CSS, nav,
footer, contact modal, scripts) is copied from gtm-systems.html, so re-run this
after any site-wide edit to that page.

    python3 scripts/build_parts.py
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://f1rstword.com'
HUB = ROOT / 'gtm-systems.html'
DATA = ROOT / 'content' / 'gtm-parts' / 'parts.json'
OUT = ROOT / 'gtm-systems'

HUB_TITLE = 'GTM Systems: Revenue Systems, Signals, Outbound and Evals | Rudra Trivedi'
HUB_DESC_RE = r'<meta name="description" content="([^"]+)">'

PART_CSS = (
    '.hero-art.has-mock{height:auto;width:min(100%,360px);padding:1.1rem;display:block}'
    '.hero-art.has-mock .mock{max-width:none;transform:none}'
    '.hero-eyebrow a{color:inherit;text-decoration:none;border-bottom:1.5px solid currentColor}'
    '.answer-box{background:#FFFDF9;border:2px solid var(--ink);border-radius:22px;box-shadow:5px 5px 0 var(--ink);padding:1.5rem 1.75rem;max-width:860px;margin:0 auto}'
    '.answer-box h2{font-family:"Fraunces",serif;font-weight:800;font-size:clamp(1.35rem,2.6vw,1.75rem);line-height:1.2;margin:.15rem 0 .6rem}'
    '.answer-box p{color:var(--ink-soft);line-height:1.65;font-size:1rem}'
    '.get-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem}'
    '.get-item{background:var(--cream-2);border:2px solid var(--ink);border-radius:18px;box-shadow:4px 4px 0 var(--ink);padding:1rem 1.1rem 1.1rem}'
    '.get-item h3{font-weight:700;font-size:1rem;margin-bottom:.35rem;padding-left:1.3rem;position:relative}'
    '.get-item h3::before{content:"";position:absolute;left:0;top:.3em;width:.65rem;height:.65rem;border-radius:50%;background:var(--coral);border:1.5px solid var(--ink)}'
    '.get-item p{font-size:.88rem;line-height:1.5;color:var(--ink-soft)}'
        '.example-wrap{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:2rem;align-items:center;padding:1.75rem;border:2px solid var(--ink);border-radius:24px;box-shadow:5px 5px 0 var(--ink);background-image:radial-gradient(rgba(26,21,35,.16) 1.2px,transparent 1.2px);background-size:12px 12px}'
    '.example-wrap .mock{max-width:none;font-size:.86rem}'
    '.example-notes{list-style:none;padding:0;margin:0;display:grid;gap:.9rem}'
    '.example-notes li{background:#FFFDF9;border:2px solid var(--ink);border-radius:16px;padding:.8rem 1rem}'
    '.example-notes strong{display:block;margin-bottom:.2rem}.example-notes span{font-size:.88rem;color:var(--ink-soft);line-height:1.5}'
    '.service-section .price-grid{max-width:760px}.tool-note{margin-top:.7rem;font-size:.88rem;color:var(--ink-soft)}'
    '.proof-links{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem}'
    '.pl-card{display:flex;flex-direction:column;text-decoration:none;color:inherit;background:var(--cream-2);border:2px solid var(--ink);border-radius:20px;box-shadow:5px 5px 0 var(--ink);overflow:hidden;transition:transform .2s ease}'
    '.pl-card:hover{transform:translateY(-4px)}'
    '.pl-top{padding:1rem 1.1rem;background:linear-gradient(160deg,#EAB4A8 0%,#C6A3D6 60%,#8FA9DA 100%);border-bottom:2px solid var(--ink)}'
    '.pl-top span{display:inline-block;font-size:.72rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;background:#FFFDF9;border:1.5px solid var(--ink);border-radius:999px;padding:.12rem .6rem}'
    '.pl-body{padding:1rem 1.1rem 1.15rem;display:flex;flex-direction:column;flex:1}'
    '.pl-body h3{font-family:"Fraunces",serif;font-weight:800;font-size:1.1rem;line-height:1.25;margin-bottom:.35rem}'
    '.pl-body p{font-size:.88rem;line-height:1.5;color:var(--ink-soft);margin-bottom:.8rem}'
    '.pl-body .go{margin-top:auto;font-weight:700;color:var(--coral-dark);font-size:.9rem}'
    '.needs-card{background:#FFFDF9;border:2px solid var(--ink);border-radius:20px;box-shadow:4px 4px 0 var(--ink);padding:1.2rem 1.4rem}'
    '.needs-card ul{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:1fr 1fr;gap:.6rem 1.5rem}'
    '.needs-card li{position:relative;padding-left:1.3rem;font-size:.92rem;line-height:1.45}'
    '.needs-card li::before{content:"✓";position:absolute;left:0;font-weight:700;color:var(--coral-dark)}'
    '.fits{display:grid;grid-template-columns:1fr auto 1fr;gap:.8rem;align-items:stretch}'
    '.fit-box{display:flex;flex-direction:column;text-decoration:none;color:inherit;background:var(--cream-2);border:2px solid var(--ink);border-radius:18px;box-shadow:4px 4px 0 var(--ink);padding:1rem 1.1rem}'
    'a.fit-box:hover{transform:translateY(-3px)}'
    '.fit-box.this{background:#FFD5A0}'
    '.fit-box .fb-dir{font-size:.68rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--coral-dark);margin-bottom:.3rem}'
    '.fit-box h3{font-family:"Fraunces",serif;font-weight:800;font-size:1.02rem;line-height:1.25;margin-bottom:.35rem}'
    '.fit-box p{font-size:.86rem;line-height:1.5;color:var(--ink-soft)}'
    '.fits .arrow{align-self:center;font-weight:700;font-size:1.3rem}'
    '.part-pager{display:flex;flex-wrap:wrap;gap:.6rem;margin-top:1.25rem}'
    '.part-pager a{text-decoration:none;color:var(--ink);background:#FFFDF9;border:2px solid var(--ink);border-radius:999px;padding:.4rem .9rem;font-weight:700;font-size:.85rem;box-shadow:3px 3px 0 var(--ink)}'
    '.part-pager a[aria-current]{background:var(--coral-dark);color:#FFFDF9}'
    '@media (max-width:900px){.get-grid{grid-template-columns:1fr 1fr}.example-wrap{grid-template-columns:1fr}.fits{grid-template-columns:1fr}.fits .arrow{justify-self:center;transform:rotate(90deg)}}'
    '@media (max-width:560px){.get-grid{grid-template-columns:1fr}.needs-card ul{grid-template-columns:1fr}.example-wrap{padding:1rem}.answer-box{padding:1.2rem}}'
)


def esc(s):
    return html.escape(s, quote=False)


def inr(n):
    s = str(n)
    last, rest, groups = s[-3:], s[:-3], []
    while len(rest) > 2:
        groups.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.insert(0, rest)
    return ','.join(groups + [last])


def price_span(i, u):
    return f'<span class="price" data-inr="{i}" data-usd="{u}">₹{inr(i)} / ${u:,}</span>'


def mock(m, ex=True):
    rows = ''.join(
        f'<div class="mock-row"><span>{a}</span>' + (f'<span class="mb {c}">{esc(b)}</span>' if b else '') + '</div>'
        for a, b, c in m['rows'])
    tag = '<span class="mock-ex">Example</span>' if ex else ''
    return f'<div class="mock"><div class="mock-title"><span>{esc(m["title"])}</span>{tag}</div>{rows}</div>'


def shell():
    t = HUB.read_text()
    head = t[:t.index('  <!-- NAVBAR -->')]
    nav = t[t.index('  <!-- NAVBAR -->'):t.index('  <!-- HERO -->')]
    tail = t[t.index('  <section class="final-cta">'):]
    assert head.count(HUB_TITLE) == 3
    hub_desc = re.search(HUB_DESC_RE, head).group(1)
    assert head.count(hub_desc) == 4
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '@@JSONLD@@', head, count=1, flags=re.S)
    assert '@@JSONLD@@' in head
    i = head.index('</style>')
    head = head[:i] + PART_CSS + head[i:]
    return head, hub_desc, nav, tail


def build(p, parts, head, hub_desc, nav, tail):
    slug, n, name = p['slug'], p['n'], p['name']
    url = f'{SITE}/gtm-systems/{slug}'
    title, desc = p['title'], p['description']
    h = head.replace(HUB_TITLE, esc(title)).replace(hub_desc, esc(desc).replace('"', '&quot;'))
    for a in ('<link rel="canonical" href="https://f1rstword.com/gtm-systems">',
              '<meta property="og:url" content="https://f1rstword.com/gtm-systems">',
              '<meta property="twitter:url" content="https://f1rstword.com/gtm-systems">'):
        assert h.count(a) == 1, a
        h = h.replace(a, a.replace('https://f1rstword.com/gtm-systems', url))
    graph = {
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'Service', '@id': f'{url}#service', 'name': name, 'url': url,
             'serviceType': name, 'description': desc,
             'provider': {'@id': f'{SITE}/#org'}, 'areaServed': 'Worldwide',
             'isPartOf': {'@id': f'{SITE}/gtm-systems#service'},
},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': f'{SITE}/'},
                {'@type': 'ListItem', 'position': 2, 'name': 'Services', 'item': f'{SITE}/what-i-do'},
                {'@type': 'ListItem', 'position': 3, 'name': 'GTM Systems', 'item': f'{SITE}/gtm-systems'},
                {'@type': 'ListItem', 'position': 4, 'name': name, 'item': url}]},
            {'@type': 'FAQPage', '@id': f'{url}#faq', 'mainEntity': [
                {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
                for q, a in p['faq']]},
        ]}
    h = h.replace('@@JSONLD@@', '<script type="application/ld+json">\n' + json.dumps(graph, indent=2, ensure_ascii=False) + '\n  </script>')

    link = f'<li class="dd-sub"><a href="/gtm-systems/{slug}">'
    assert nav.count(link) == 1
    nv = nav.replace(link, f'<li class="dd-sub"><a href="/gtm-systems/{slug}" aria-current="page">')

    get = ''.join(f'\n          <div class="get-item reveal"><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in p['get'])
    steps = ''.join(
        f'\n          <div class="process-step reveal delay-{i + 1}">\n            <div class="step-top"><span class="step-num">0{i + 1}</span>'
        f'<span class="step-when">{esc(w)}</span></div>\n            <h3>{esc(a)}</h3>\n            <p>{esc(b)}</p>\n          </div>'
        for i, (w, a, b) in enumerate(p['steps']))
    notes = ''.join(f'<li><strong>{esc(a)}</strong><span>{esc(b)}</span></li>' for a, b in p['example']['notes'])
    tools = ''.join(f'<span>{esc(x)}</span>' for x in p['tools'])
    proof = ''.join(
        f'\n          <a class="pl-card reveal" href="{x["href"]}"><div class="pl-top"><span>{esc(x["tag"])}</span></div>'
        f'<div class="pl-body"><h3>{esc(x["title"])}</h3><p>{esc(x["text"])}</p><span class="go">Read more →</span></div></a>'
        for x in p['proof'])
    needs = ''.join(f'<li>{esc(x)}</li>' for x in p['needs'])
    pager = ''.join(
        f'<a href="/gtm-systems/{q["slug"]}"' + (' aria-current="page"' if q['slug'] == slug else '') + f'>{q["n"]}. {esc(q["name"])}</a>'
        for q in parts)
    pr = p['price']
    audit_card = ''
    if n == 1:
        audit_card = ('\n          <div class="price-card">\n            <span class="p-label">Start here</span>\n            <h3>Positioning + GTM Audit</h3>\n'
                      f'            <div class="p-amount">{price_span(20000, 500)}<small>fixed</small></div>\n'
                      '            <p>About two weeks: a leak map and a 90-day plan. The fee comes off the build within 30 days.</p>\n          </div>')
    whole_card = '' if n == 1 else ('          <div class="price-card">\n            <span class="p-label">End to end</span>\n            <h3>The whole system</h3>\n'
                                     f'            <div class="p-amount"><span class="p-from">from</span>{price_span(100000, 2500)}</div>\n'
                                     '            <p>Parts 1 to 3 built end to end, then Evals on the monthly retainer.</p>\n          </div>\n')
    whole_line = ('<p class="parts-note">Want all four parts? <a href="/gtm-systems#pricing">The whole system</a> starts from '
                  + price_span(100000, 2500) + '.</p>') if n == 1 else ''
    faq = ''.join(f'\n      <details class="faq-item">\n        <summary>{esc(q)}</summary>\n        <p>{esc(a)}</p>\n      </details>' for q, a in p['faq'])
    fr, to = p['from'], p['to']
    band_end = '    </div>\n  </section>\n'

    def band(bid, kicker, title, sub, alt):
        sp = f'\n        <p>{esc(sub)}</p>' if sub else ''
        return (f'  <section class="band{" alt" if alt else ""}" id="{bid}" aria-labelledby="{bid}-h">\n    <div class="service-inner">\n'
                f'      <div class="band-head reveal">\n        <span class="bh-kicker">{kicker}</span>\n        <h2 id="{bid}-h">{title}</h2>{sp}\n      </div>')

    body = f'''  <!-- HERO -->
  <section class="hero">
    <div class="hero-eyebrow"><span class="dot"></span> <a href="/gtm-systems">GTM Systems</a> · Part {n} of 4</div>
    <h1 class="hero-headline">{esc(p['h1'])}</h1>
    <p class="hero-sub">{esc(p['sub'])}</p>
    <div class="hero-art has-mock tint-{p['tint']}" aria-hidden="true">{mock(p['hero_mock'])}</div>
  </section>

  <svg class="wave-divider" viewBox="0 0 1440 60" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
    <path d="M0,30 C360,60 1080,0 1440,30 L1440,60 L0,60 Z" fill="#FFF6EE"/>
  </svg>

  <section class="service-section is-active" aria-label="{esc(name)}">
    <div class="service-inner">
      <div class="answer-box reveal">
        <span class="proof-kicker">The short answer</span>
        <h2>{esc(p['question'])}</h2>
        <p>{esc(p['answer'])}</p>
      </div>
    </div>
  </section>

{band('get', 'What you get', f'What {esc(name)} delivers', '', True)}
      <p class="swipe-hint" aria-hidden="true">Swipe for more →</p>
      <div class="get-grid snap-row">{get}
      </div>
{band_end}
{band('build', 'How I build it', 'From kickoff to running', 'Typical timings. The audit or diagnostic confirms them for your setup.', False)}
      <div class="process-steps steps" style="--n:{len(p['steps'])}">{steps}
      </div>
{band_end}
{band('example', 'What it looks like', 'An example of the output', 'Made-up companies, real format.', True)}
      <div class="example-wrap tint-{p['tint']} reveal">
        <div aria-hidden="true">{mock(p['example'])}</div>
        <ul class="example-notes">{notes}</ul>
      </div>
{band_end}
{band('proof', 'Built before', 'Proof from my own work', '', False)}
      <div class="proof-links{' snap-row' if len(p['proof']) > 1 else ''}">{proof}
      </div>
      <h3 class="mini-head">Tools I use for this part</h3>
      <div class="fit-chips" aria-label="Tools">{tools}</div>
{band_end}
{band('fit', 'Before we start', 'What it needs from you', '', True)}
      <div class="needs-card reveal"><ul>{needs}</ul></div>
      <h3 class="mini-head">Where this part fits</h3>
      <div class="fits reveal">
        <a class="fit-box" href="{fr['href']}"><span class="fb-dir">Receives from</span><h3>{esc(fr['label'])}</h3><p>{esc(fr['text'])}</p></a>
        <span class="arrow" aria-hidden="true">→</span>
        <a class="fit-box" href="{to['href']}"><span class="fb-dir">Hands over to</span><h3>{esc(to['label'])}</h3><p>{esc(to['text'])}</p></a>
      </div>
      <nav class="part-pager" aria-label="GTM Systems parts">{pager}<a href="/gtm-systems#connect">How they connect</a></nav>
{band_end}
{band('pricing', 'Pricing', 'Scoped after the audit', 'Every market is different, so this part is quoted once the audit shows what you need.', False)}
      <div class="price-wrap reveal">
        <div class="price-grid">
          <div class="price-card featured">
            <span class="p-label">Start here</span>
            <h3>Positioning + GTM Audit</h3>
            <div class="p-amount">{price_span(20000, 500)}<small>fixed</small></div>
            <p>About two weeks: a leak map and a 90-day plan. The fee comes off the build within 30 days.</p>
          </div>
          <div class="price-card">
            <span class="p-label">{'Monthly' if n == 4 else 'End to end'}</span>
            <h3>{'Evals retainer' if n == 4 else 'The whole system'}</h3>
            <div class="p-amount">{'<span class="p-scope">Scoped to your volume</span>' if n == 4 else '<span class="p-from">from</span>' + price_span(100000, 2500)}</div>
            <p>{esc(pr['text'])}</p>
          </div>
        </div>
        <p class="price-note">Prices exclude taxes. INR for Indian clients, USD for international. Tools are paid by you, directly to the vendor. <strong>Founding clients:</strong> 25% off the first project.</p>
        <p class="price-cta"><a class="calc-btn" href="/pricing#calculator">Estimate cost &amp; ROI →</a><button type="button" class="cta-btn" onclick="openContactModal()">Book a free diagnostic <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M5 12h14M13 6l6 6-6 6" /></svg></button></p>
      </div>
{band_end}
  <section class="faq" id="faq" aria-labelledby="faq-heading">
    <div class="faq-inner">
      <h2 id="faq-heading">Questions about {esc(name)}</h2>{faq}
    </div>
  </section>

'''
    page = h + nv + body + tail
    (OUT / f'{slug}.html').write_text(page)
    return page


def main():
    parts = json.loads(DATA.read_text())
    head, hub_desc, nav, tail = shell()
    OUT.mkdir(exist_ok=True)
    for p in parts:
        build(p, parts, head, hub_desc, nav, tail)
        print(f'gtm-systems/{p["slug"]}.html')


if __name__ == '__main__':
    main()

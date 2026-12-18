# CLAUDE.md: f1rstword.com (Rudra Trivedi's site)

Personal brand and portfolio site for **Rudra Trivedi**, a freelance GTM engineer in Mumbai. It serves two audiences equally: **potential clients** (founders, business owners, sales/marketing heads) and **recruiters**. The site leads with *who he is* (character, beliefs), then shows proof (work) and services.

- Live: https://f1rstword.com · Repo: `rudrat04/first-word` (branch `main`)
- Contact: rudra@f1rstword.com · LinkedIn: linkedin.com/in/rudra-trivedi-t04 · X: x.com/rudra__04 (footer icon, `sameAs`, `twitter:site`/`twitter:creator`)
- Org name in schema: **Firstword** (`alternateName` f1rstword). Project/product: **f1rstword** (account copilot for B2B sales).

## Stack, commands, deploy

Plain static HTML/CSS/JS. **No framework, no build step, no bundler** for pages. One exception (10 Dec 2026): a small Cloudflare Worker in `worker/` answers **only `/api/*`** (`run_worker_first` in `wrangler.jsonc`); every other path is still served as static files through `env.ASSETS`.

### Worker: self-assessment email + PDF (`/api/assessment`)

- Files: `worker/index.js` (route, checks, sending), `worker/core.js` (**the one scoring/verdict/fit source**: inlined into `self-assessment.html` by `build_assessment.py`, imported by the Worker), `worker/data.js` (**generated** by `build_assessment.py`, do not edit), `worker/pdf.js` (pdf-lib, standard fonts, every string passed through `clean()` so non-WinAnsi input cannot crash it), `worker/emails.js` (visitor copy + Rudra's lead email; all user input HTML-escaped). Edit questions in `build_assessment.py`, logic in `core.js`, then rerun the build.
- Flow: the page POSTs JSON (or a plain form post without JS, answered with an HTML page). The Worker re-scores on the server, then sends **Rudra's email first** (all answers, leak map, verdict, internal fit, PDF, reply-to = visitor), then the **visitor's email** (verdict, Cal booking button for "now"/"diy", top 3 fixes, PDF, reply-to = Rudra). If Rudra's send fails the page falls back to Formspree `xbdnlrwr`, so the lead is never lost; if only the visitor's fails, Rudra gets a "send it by hand" note.
- Abuse limits: same-origin check, 20 KB body cap, every required answer must be a known label, email format check, honeypot `_gotcha`, Workers rate limits `RL_IP` (4/min) and `RL_EMAIL` (2/min). These are per-minute throttles counted per Cloudflare location, not a daily cap: a determined sender could still mail one address ~120 times an hour. Real fixes if abuse appears (both need Rudra's OK): a daily per-address cap in KV, or Cloudflare Turnstile (adds a third-party script).
- Email: **Resend**, from `results@f1rstword.com` (`MAIL_FROM`, `OWNER_EMAIL` are plain vars in `wrangler.jsonc`). The **`RESEND_API_KEY` secret** lives in `.dev.vars` locally (gitignored and in `.assetsignore`; never print it) and in the Cloudflare dashboard (Workers > firstword > Settings > Variables and Secrets) in production. Never put it in `wrangler.jsonc`.
- Local test: `npm run worker` (Wrangler on :8787 serves the whole site plus the API). With `DRY_RUN=1` in `.dev.vars` the API returns the PDF (base64) and both emails as JSON and sends nothing. `npm run dev` (serve on :8765) has no API, so the page falls back to Formspree there. Never send real test emails to anyone but Rudra.
- Booking link for the assessment: Cal.com `https://cal.com/rudra-trivedi-gtm/30min` (only `?notes=` with the top leak, never name or email). Every booking link on the site (nav CTA, contact modal, success screens) uses the same Cal.com link since 10 Dec 2026; HubSpot Meetings is retired.
- Verdicts (page, email and PDF): **now** (B2B, 3+ leaks or blind spots, or 2+ and wants it this month/quarter, not just exploring) shows a big coral Cal button; **diy** a small "second pair of eyes" link; **good** and **nofit** (consumer/local, or solo founder with no customers) no booking ask. Fit (High/Medium/Low out of 9) is internal only.

```bash
npm install          # once (only dev dependency: serve)
npm run dev          # serve . -l 8765 -c serve.json  ->  http://localhost:8765
```

- `serve.json`: `cleanUrls: true`, 301s for old URLs. Production uses `_redirects` (and `wrangler.jsonc`, Cloudflare Workers static assets, `html_handling: auto-trailing-slash`, `404.html` for not found).
- Cloudflare Workers Builds installs `package.json` deps (pdf-lib, wrangler) and bundles `worker/` on deploy: check the first deploy's build log after the Worker was added.
- **Deploy = push to `main`.** Cloudflare redeploys in about 40 seconds. Never push unless Rudra asks; he often says "keep it local until I'm sure".
- `.assetsignore` keeps repo files out of the published site (config, `package*.json`, `*.md`, `node_modules`). This file (`CLAUDE.md`) is not published.
- `_headers`: `/assets/*` is `Cache-Control: immutable, max-age=1 year`. **When you change a file in `/assets/` that is already live, rename it or bump its query string** (for example `guide.js?v=8` -> `v=9` on every page that links it; it is `v=10` now; the resume PDF is linked as `Rudra-Trivedi-Resume.pdf?v=2`, bump it when the PDF changes). Other headers: HSTS, nosniff, strict-origin referrer.
- `_redirects`: 301 from every `/x.html` to `/x`. **Add a line for each new page.** Old service slugs redirect to the current pages.
- Clean URLs everywhere: link to `/about`, never `/about.html`.

## Pages

| Route | File | Purpose |
|---|---|---|
| `/` | `index.html` | **v2, 9 Dec 2026**: hero (photo, name, promise line, "Book a free diagnostic" + "See my work" buttons, a small "Hiring? My experience · Resume" line), `#services` "I build revenue systems for B2B." with a lean SVG bowtie `#mbt` (7 SVG stage tabs, one leak + one metric per stage copied word for word from /revenue-systems, all panels show without JS) + 3-step how strip, `#projects` work tabs `#wk` (Client work 3 / Things I built 4, plain grids, both show without JS), proof strip (100+ demos, 36.5% acceptance, 300+ lost leads, 4 tools built; each links to its source), `#about` Who I am (traits, `#beliefs` mini list, Experience card), `#writing` Latest writing (2 newest posts between `home-posts:start/end`, filled by `build_blog.py`) + Follow on X/LinkedIn, final CTA with "Say hi on X". Motion: `fwAuto` advances the bowtie every ~3s (stops on first tap) and `fwRoll` auto-scrolls the work grids as swipe carousels at 640px and below (pauses 6s after a touch); both are off for reduced motion and only run on screen. Revenue Systems uses the same helpers for its bowtie and the `#proof` stories on mobile. Keep the four anchor IDs: every nav links them |
| `/about` | `about.html` | Story, beliefs, outside work, four-AI character cards, Right now note, experience timeline, skills, resume, jump links |
| `/revenue-systems` | `revenue-systems.html` | **The one service page** (v3, 9 Dec 2026; copy source `plans/revenue-systems-v3-copy.md`). Outcome-led, no deliverable lists, no prices; specifics only in Proof. Order: hero (H1 "Fix the leaks. Build the system. Grow the revenue.", CTA "Find my leaks: free 30-min call"), `#picture` the bigger picture (revenue leaks quietly; interactive bowtie `#bowtie`, after Jacco van der Kooij's bowtie model (credited under the card): 7 SVG stages Awareness, Education, Selection, Commit, Onboarding, Impact, Growth grouped as Demand / Acquisition / Retention / Expansion; tapping a stage or its tab shows "Sound familiar?" leaks and 3 metrics to watch (names and definitions only, never numbers). Tabs follow the ARIA tab pattern; without JS all 7 panels show), `#fix-or-build` (two ways in), `#changes` before/after, `#how` (4 principle titles + 3-step path), `#proof` (two before/after story cards), mid CTA `#start` (above the FAQ), `#why-me` (photo + founder's-office line), `#faq` (4 questions). Kept deliberately short (about 400 visible words, trimmed 9 Dec 2026 because Rudra found it too wordy): one line per idea, principles as titles only, no fit-check section. All page CSS is inline |
| `/self-assessment` | `self-assessment.html` | **Generated** by `python3 scripts/build_assessment.py` (questions, scoring, result copy and page shell copied from `revenue-systems.html`; rebuild after site-wide edits). 21 questions in 4 parts; scored questions map to the 7 bowtie stages + Data and reporting, bands Leaking / Patchy / Solid / Can't see it ("Not sure") / Not yet ("doesn't apply"), no invented benchmarks. Results are **gated** (10 Dec 2026, Rudra's call): after the last question a "Where should I send your results?" step asks name + email (website optional); submitting sends to the Worker and then reveals the leak map, even if sending fails. Results include a verdict ("Do you need me?"). The details step posts to the Worker `/api/assessment` (see Worker section): PDF to the visitor, full answers to Rudra; Formspree `xbdnlrwr` is only the fallback. Form fields are named by question id (`sell`, `s_target`...). Linked from every contact modal (`.modal-assess`, removed on this page), the home and Revenue Systems CTAs, the footer and the guide. Never test by submitting for real: stub `fetch` |
| `/case-studies` | `case-studies.html` | **Client work only** (AI B2B startup outbound, AI Reply Brief, Sales pipeline rebuild); hero links to /projects |
| `/projects` | `projects.html` | **Own builds only** (f1rstword, Air Waterfall, Outflank, Tell), made from case-studies.html on 9 Dec 2026 |
| `/case-study-ai-startup` (was `/case-study-mpleai`), `/case-study-ai-reply-brief`, `/case-study-sales-pipeline` (case studies, root files); `/projects/f1rstword`, `/projects/air-waterfall`, `/projects/outflank`, `/projects/tell` (files in `projects/`, moved 9 Dec 2026 from `/f1rstword` and `/case-study-*`, old URLs 301) | see routes | Project write-ups. Each ends with a `.svc-bridge` card ("The service behind this project") linking to GTM Systems |
| `/blog`, `/blog/<slug>` | `blog.html`, `blog/*.html` | Blog index and posts, generated (see Blog below) |
| `404` | `404.html` | Not found (no nav, no guide) |

Services were collapsed into **one service, Revenue Systems** on 9 Dec 2026: end to end B2B revenue systems (RevOps + GTM engineering, leaning RevOps), covering top of funnel (ICP, signals, outbound) and bottom of funnel (lead routing, follow-ups, CRM, pipeline reporting). `/what-i-do`, `/gtm-systems` and its four part pages, `/workflow-automation` and `/pricing` were deleted and 301 to `/revenue-systems` (in `_redirects` and `serve.json`), as do all older service slugs. Their generators (`build_parts.py`, `build_pricing.py`, `calc.js`, `content/gtm-parts/`) were removed; git history has them. Do not re-add part pages, Workflow Automation, a websites service or a pricing page unless Rudra asks.

**No prices anywhere on the site** (removed 9 Dec 2026 at Rudra's request): pricing is "quoted after the free diagnostic". Do not publish prices, a calculator or an ROI button unless Rudra asks. The main CTA everywhere is a **free 30-minute diagnostic** (contact modal + Cal.com link `cal.com/rudra-trivedi-gtm/30min`); case study closing CTAs say "Book a free diagnostic". The contact modal asks "What do you need help with?" with problem options (right accounts, outreach, leads going cold, CRM and pipeline reporting, the whole system, not sure).

Shared UI assets: `assets/ui.css?v=1` (bands, step cards, carousels) and `assets/ui.js?v=1` (carousel arrows/dots, hidden when nothing overflows) are linked on home, Revenue Systems and Tell. `assets/offer.css` (fit cards) is used by Revenue Systems; `assets/offer.js` (currency toggle) is now a no-op since no prices remain. Bump `?v=` everywhere after editing. Tell (`rudrat04/Tell---Lead-Intelligence`) is a public repo with **no license**: never call it open source.

Other files: `sitemap.xml`, `robots.txt`, `llms.txt`, `llms-full.txt`, `site.webmanifest`, `.well-known/security.txt`, `assets/` (images, favicons, resume PDF, `fonts/`, `guide.js`, `guide.css`).

Nav: Home ▾ (Who I am, My work, What I do, What I believe, Home page) · About ▾ (My story, What I believe, Experience) · Revenue Systems (plain link to `/revenue-systems`, renamed from Services 9 Dec 2026; 901 to 1100px uses tighter link padding so it fits) · Work ▾ (two groups: Case studies: AI B2B startup, AI Reply Brief, Sales pipeline, All case studies; Projects: f1rstword, Air Waterfall, Outflank, Tell, All projects; group headings are `li.dd-group`) · Blog (plain link) · Resume (plain link) · Free diagnostic (mobile header: "Free call"). Footer has a Navigate column and a Revenue Systems column (Overview, Self-assessment, How we start, Common questions). Case-study `.svc-bridge` cards point to Revenue Systems with chips Targeting / Outreach / Follow-up / CRM & pipeline, and project tags say "Revenue Systems".

Projects: Air Waterfall's repo (`rudrat04/air-waterfall`) is **private**, so link its live app `https://enrich.f1rstword.com`, not the code. Outflank (`rudrat04/outflank`, template `rudrat04/outflank-template`) is public, MIT.

## Blog (`/blog`, added Nov 2026)

- Source: `content/blog/<slug>/article.md` (front matter: slug, title, seo_title, description, date, updated, tags, optional project + project_url) and original PNGs in `images/`. `content/` and `scripts/` are in `.assetsignore`.
- Images: convert each to `assets/blog/<slug>/<name>.webp` with `cwebp -quiet -resize 1600 0 -q 80 -m 6`, and make a 1200x630 `og.jpg` from the hero with `sips`. Every image needs alt text (the build fails without it); alt doubles as the caption.
- Build: `python3 scripts/build_blog.py` writes `blog/<slug>.html`, `blog.html`, `blog/feed.xml`, the home page `home-posts` block, and the `blog:start/end` blocks in `sitemap.xml`, `llms.txt`, `llms-full.txt`. The page shell (CSS, nav, footer, modal, svc-bridge) is copied from `projects/air-waterfall.html`, so rebuild after site-wide edits.
- Shortcut: the `content-studio` skill (`~/.claude/skills/content-studio`) writes posts in this format, and `python3 ~/.claude/skills/content-studio/scripts/publish_to_site.py <content-folder>` does the copy, WebP, og.jpg, redirect and rebuild in one go.
- Each new post also needs a `_redirects` line (`/blog/<slug>.html`). Posts are written by Rudra; the byline links `/about` and his LinkedIn. Cross-post to Substack a few days later with an "Originally published on f1rstword.com" link.

## Critical architecture fact

**Every page is self-contained.** Each HTML file inlines its own `<style>`, nav, footer, contact modal and script. There is no shared stylesheet or partial (except `assets/guide.css/js`). So:

- A site-wide change (nav link, footer text, a new CSS rule) must be applied to **every page**. Do it with a small Python script that asserts each replacement matches exactly once, then verify with grep. Skip `404.html` unless it is relevant.
- A new page should be created by copying the closest existing page (service page for content pages, `about.html` for card-heavy pages), then editing. Keep the nav, footer, modal and script blocks identical.
- Scratch scripts used earlier lived outside the repo; the 31 icon SVGs are inline in `about.html` and the case study pages. Copy from there.

## Logo (9 Dec 2026)

Logo E, "RT in a bubble": a coral speech bubble (2px ink outline, hard ink shadow, tilted -4deg) with cream Fraunces 900 "RT", next to the wordmark "Rudra" (Fraunces) + "Trivedi" (Caveat, coral-dark). The nav `.mark` and footer `.mark-sm` hold it as an inline SVG. Favicons: `assets/favicon-v2.ico` and `favicon-v2-{16,32,48,180,192,512}.png` (180 has a cream background; 16 to 48 are flat, no tilt or shadow). Concepts and the canvas renderer that made the PNGs are in `plans/logo-concepts.html` and `plans/render-logo.html` (not committed).

## Design system

Visual language: **sunset-gradient "sticker" style**. Cream paper background, thick ink outlines, hard offset shadows (no blur), rounded shapes, hand-drawn flat illustrations, a handwritten accent font. Friendly, confident, a bit playful, never corporate.

### Tokens (`:root`, defined in every page)

```css
--sky-1:#F4A896; --sky-2:#E8A0C4; --sky-3:#B8A9D9; --sky-4:#7FA8D9;
--ink:#1A1523;   --ink-soft:#453B52;
--coral:#FF5233; --coral-dark:#C23A20;   /* coral-dark for text on cream (contrast) */
--cream:#FFF6EE; --cream-2:#FBEEE0;      /* alternating section backgrounds */
--line:rgba(26,21,35,0.12);
```

Extra pastel tints used for card panels and icon circles: peach `#FFD5A0`, pink `#E7A7BE`, lilac `#C6A3D6`, sky `#8FA9DA`, yellow `#FFF1B8`, plus `#FFFDF9` (card white) and `#FFEDD9` (hero text fill). Sunset gradient: `linear-gradient(160deg,#EAB4A8 0%,#C6A3D6 60%,#8FA9DA 100%)` (stat panels). Hero gradient: `#EAB4A8 → #E7A7BE 28% → #C6A3D6 55% → #8FA9DA 85% → #6C97D2`; the final CTA uses the reverse.

### Typography (self-hosted woff2 in `assets/fonts/`, declared inline, `font-display: swap`)

- **Fraunces**: all headings (700 to 900), italic 500 for accents. Hero names/headlines use weight 900, fill `#FFEDD9`, `-webkit-text-stroke: 2px var(--ink)`, and a short stack of crisp coral-dark `text-shadow` offsets for the 3D sticker look: 1px to 3px on page headlines and final CTAs, 1px to 4px on the big Home/About name, no blur (lightened 9 Dec 2026 because heavier stacks hurt readability).
- **Space Grotesk**: body, buttons, UI (400 to 700).
- **Caveat** (600/700): handwritten accents only (hello, photo caption, "Right now" note, guide label). Do not use for body text.
- Section kicker: `.82rem`, 700, uppercase, `letter-spacing .14em`, `color: var(--coral-dark)`.

### Shape and surface rules (the "sticker" signature)

- Borders: **2px solid `--ink`** (1.5px for small pills/chips). Radius: cards 18 to 26px, buttons/pills 999px, photo frame 14px.
- Shadows: **hard offset only**, e.g. `4px 4px 0 var(--ink)`; hover lifts `translate(-2px,-2px)` and grows the shadow; active presses `translate(1px,1px)`. Cards hover `translateY(-4px)`.
- Section rhythm: alternating `--cream` / `--cream-2`, `border-top: 1.5px dashed var(--line)`, padding `clamp(2.75rem,5vw,4rem) 1.5rem`, inner `max-width: 1120px; margin: 0 auto`.
- Heroes: gradient background, floating pill navbar, optional tilted white illustration card (`.hero-art`, rotate -2deg), a wave SVG divider into the cream area.
- Dotted textures (`radial-gradient(rgba(26,21,35,.16) 1.2px, transparent 1.2px)` at 12px) on icon panels; dashed lines for flows and trails.
- Motion: scroll reveal classes `.reveal`, `.reveal-left`, `.reveal-right`, `.reveal-scale` with `.delay-1` to `.delay-5`, toggled by an `IntersectionObserver` (`.visible`). A global `prefers-reduced-motion` rule disables animations and transitions, so **never rely on an animation to make content visible** (the end state must be the default state).
- Breakpoints used: 900 (nav collapses, grids go 2 or 1 col), 860, 760, 640, 560, 520, 480. Always design for 375px first; no horizontal scroll.

### Component catalogue (reuse these class names, do not invent new looks)

| Component | Classes | Notes |
|---|---|---|
| Navbar | `.navbar`, `.nav-links`, `.has-dd` + `.dd-menu` | Frosted pill, dropdowns on hover/focus; mobile menu scrolls (`100dvh`) |
| Hero | `.hero`, `.hero-eyebrow`, `.hero-headline`, `.hero-sub`, `.hero-art` | Content pages. Home/About use `.hero.hero-me` with polaroid `.photo-frame` |
| Section heading | `.section-heading` > `.kicker` + `h2`, `.section-sub` | Centered |
| **Standard card** | `.project-card` | Cream-2, 2px ink, 22px radius, `5px 5px 0` shadow |
| **Illustrated card** | `.project-card.art-card` > `.card-art.tint-*` + `.card-body` | Coloured panel with SVG on top, text below. Variants: `.card-num` (outlined number), `.art-tag` (pill), `.art-metric` (big stat on sunset gradient) |
| Link card | `.project-card.link` | Whole card is an `<a>`, with a `.go` "Read more →" line |
| Deliverable card | `.deliverable-card` > `.d-art` + h3 + p | Dotted pastel panel with a 62px icon; 4-up grid |
| Process steps | `.process-steps`, `.process-step`, `.step-num` | Coloured numbered circles joined by a dashed line |
| Flow | `.flow` > `.flow-step` (icon, h4, p) | Case study "how it works", 4 columns with arrows |
| Proof card | `.proof-card` > `.proof-stat` (`.big-num`, `.proof-label`) + `.proof-text` | Sunset stat panel + text |
| Chips / speech chips | `.chips span`, `.q-chips span` | Pills / speech bubbles |
| Disclosure | `details.more-toggle` | Pill summary with +/−; use to collapse technical detail |
| FAQ | `.faq` > `details.faq-item` | Must mirror FAQPage JSON-LD exactly |
| Timeline | `.timeline` > `.job` | Dashed vertical line, coral dot |
| Experience card | `.exp-card` | Icon circle + kicker + bold line + coral button |
| Trait list | `.trait-list li` > `.t-icon` | Pastel tiles with icon circles |
| Jump links | `.jump-links a` | Pill row for in-page anchors; `.jl-main` is the coral one |
| Buttons | `.cta-btn` (coral, primary), `.cta-btn-ghost`, `.svc-btn` (cream, small; `.primary` coral), `.text-link` | All pill-shaped with hard shadow |
| Final CTA | `.final-cta` | Reverse sunset gradient, big Fraunces headline, opens contact modal |
| Service bridge | `.svc-bridge` > `.svc-bridge-note` (Caveat tag) + `.svc-bridge-art.tint-*` (service's 240x128 SVG from the home card) + `.svc-bridge-body` (kicker, h3, `.svc-bridge-chips`, `.svc-bridge-btns`) | End of each case study; CSS inlined on those pages |
| Project wordmark | `.cs-wordmark` (case study header), `.cb-wordmark` (case studies banner) | Sticker-style Fraunces name for projects with no logo |
| Contact modal | `#contactModal`, `openContactModal()` | Formspree `xbdnlrwr`; asks service, business type, team size, what's not working; Cal.com booking link |
| Footer | `footer`, `.footer-top`, `.footer-cols` | Ink background |

### Illustration system (all inline SVG, no image files, no stock art)

- Flat, chunky shapes. Shared classes: `.sh` (3px ink stroke, round joins), `.ln` (stroke-only line), fills `.fc` coral, `.fw` white, `.fy` yellow, `.fi` ink, `.fb` sky.
- Icons use `viewBox="0 0 64 64"`, panel illustrations `0 0 240 128`. Put each on a pastel `.tint-*` panel with a 2px ink border-bottom.
- Existing icon set (reuse by copying): search, map, bolt, robot, chat, target, compass, megaphone, phone, folder, pen, rocket, bell, inbox, receipt, chart, watch, id-card, office, bulb, shield, pin, person, loop, clipboard, calendar, gear, hand, ruler.
- **Never use logos, show/player images, brand crests or photos of third parties** (copyright). One exception Rudra approved on 9 Dec 2026: the full-colour tool logos in `assets/logos/` (Simple Icons, or each tool's official site icon), used only in the "Tools I work with" scrolling strip `#tools` on /revenue-systems. Konnector.ai has no logo file (its site was down) and shows an ink monogram. Real Madrid, CM Punk, TV characters are referenced in **text only**, drawn as generic symbols (football, microphone, pitch).
- Real photos: only Rudra's portrait (`assets/rudra*.webp`) and client logos already in `assets/`.

### Positioning (set 19 Nov 2026, keep every page aligned)

- Role: **GTM & Revenue Systems Builder** (matches his LinkedIn headline). Use it in titles, schema `jobTitle`, the photo sticker and bios. "GTM engineer" stays only as an SEO term (for example the What I do FAQ).
- One-line promise: "I build revenue systems for B2B companies: the right accounts, outreach that lands, and no lead lost between first reply and closed deal."
- Short line: "Smarter B2B growth systems." Footer: "GTM & revenue systems builder from Mumbai. I build smarter B2B growth systems. Curious, hands on, straight talking."
- One service: Revenue Systems, with two ways in: **Fix** (a system that leaks money) and **Build** (outgrown founder-led sales and spreadsheets). Hero: "Fix the leaks. Build the system. Grow the revenue." Lead with the bigger picture (revenue leaks quietly across targeting, messaging, follow-up and existing customers, and nobody owns the whole picture), not a list of what gets built.
- Hero titles are short and outcome-led. Bottom-of-funnel work Rudra has really built (confirmed 9 Dec 2026): lead routing and handoff, follow-up automation, CRM setup and cleanup, pipeline reporting. Do not invent numbers for these. The one bottom-of-funnel story is the AI B2B startup sales sheet rebuild, written up at `/case-study-sales-pipeline` (9 Dec 2026; outcomes qualitative only) (see Copy and tone rules).
- Home order (v2): Hero, What I do (lean bowtie + how strip), My work (tabs), proof strip, Who I am (traits + beliefs + experience), Latest writing + follow, CTA.

### Copy and tone rules

- Plain, direct English; short sentences; honest ("if I'm not the right person, I'll say so"). Rudra writes "go to market" (no hyphens) and the site avoids em dashes.
- **Never invent facts, numbers, prices or quotes.** Known personal facts that may be used: Mumbai, middle-class family, wanted to be a geologist (movie *2012*), B.E. in AI and ML, PM and Founder's Associate at an AI B2B startup (Sep 2024 to Aug 2026; **never name the company on the site**, removed 9 Dec 2026 at Rudra's request, write "an AI B2B startup"), Real Madrid fan since La Decima (Ramos equaliser came from a Modric **corner**), CM Punk as role model, Fede Valverde "plays anywhere", would read books all day on a mountain, friends come to him for life advice. Beliefs: "1% chance, 99% faith", "Be yourself and say it without fear", "Play wherever the team needs you". Traits: curious, problem solver, hands-on builder, straight talker. The site markets freelance work only; the "open to full-time" messaging was removed in Nov 2026 (do not re-add it unless Rudra asks).
- Four AIs' character picks for him (Gemini: Ted Mosby, Claude: Tom Haverford, ChatGPT: Mike Ross, Grok: Patrick Jane). He thinks Ted is closest and Tom the most wrong.
- Proof numbers already on the site (match the resume, set 18 Dec 2026): 100+ demos booked in **four months** (not 3, not "qualified leads") from 4,181+ LinkedIn outreaches, 36.5% connection acceptance, 31.6% reply rate, 30 min research saved per lead, f1rstword inbound lead scored in about 10 seconds.
- Bottom-of-funnel proof (from Rudra, Dec 2026; on `/revenue-systems` as `#proof-bof`): at the AI B2B startup, year two, no CRM; sales ran on a shared sheet the founder gatekept until a head of sales joined. Rudra found 300+ leads never logged, mixed USD/INR amounts and garbled fields, and rebuilt it: source mapping from his lead sheet, daily automatic data-quality fixes, an activity log, lead routing, acquisition and retention metrics, and customer routing to CS after onboarding with activation and renewal tracking. 5 reps (2 senior, 3 SDRs), about 50 customers. Outcomes are qualitative only (faster follow-up, cleaner sales-to-CS handoffs, quicker renewal activation, funnel visible for the first time): never add a number to them. Rudra plans small bottom-of-funnel projects as more proof.

## SEO and AEO conventions (already in place, keep consistent)

- `<title>`: `Topic: benefit | Rudra Trivedi`; one `<meta name="description">`; `<link rel="canonical">`; full Open Graph and Twitter tags; `og-image-v2.jpg` 1200x630 (logo + hero lines, made 9 Dec 2026); `theme-color #FF5233`.
- JSON-LD `@graph` per page. Shared IDs: `https://f1rstword.com/#person`, `#org`, `#website`. Service pages: `Service` + `BreadcrumbList` + `FAQPage`. Case studies: `Article` + `BreadcrumbList`. About: `ProfilePage`.
- **FAQ rule:** every FAQ in JSON-LD must also appear as visible text on the page, and vice versa. Do not repeat the page's own "Best for" or "What you get" copy as FAQ answers.
- Content must be real HTML in the initial response (no JS-rendered content). All links are crawlable `<a href>`.
- Every new page: add to `sitemap.xml` (with `lastmod`), `llms.txt`, `llms-full.txt`, `_redirects` (`.html` 301), nav/footer on all pages, and internal links from related pages.
- Headings: one `<h1>` (hero), then logical `h2`/`h3`. Images need `alt`, width/height, and `loading="lazy"` below the fold.
- Performance: no third-party scripts, fonts or embeds. Keep pages light.

## Site guide widget ("Feeling lost?")

`assets/guide.js` + `assets/guide.css`, loaded with `?v=N` on every page except 404. A small pill fixed bottom-left fades in about 2s after load (600ms on later pages in the same session), rotates a few prompts (Feeling lost? / Looking for my resume? / Want proof it works? / Not sure where to start?) and opens a panel: **"I run a business"** or **"I'm hiring"**, each with 4 to 5 links (case studies, services, about, experience, resume download, contact modal). The panel closes on Esc or outside click.
- Storage: `localStorage fwg-hidden` ("Don't show again"); `sessionStorage fwg-seen`, `fwg-role`. `?guide=1` on any URL resets them.
- It once had a flying paper-plane version; Rudra asked to remove the flying. Do not re-add motion without being asked.
- If you add a page the guide should route to, edit the `ROLES` lists in `guide.js` and bump `?v=` everywhere.

## What has been built (history in short)

1. Revamped the site from "what I do" to **"who I am"**: new `/about`, much shorter home, beliefs and traits sections, nav About dropdown, jump links, Experience link in nav, footer and home card.
2. Applied the illustrated-card design system to home, About, service pages, case studies and project pages (31 custom icons, tinted panels, flow diagrams, speech chips).
3. Cut text: removed duplicate intros, shortened AI-reply-brief and f1rstword pages, collapsed technical detail, trimmed repeated FAQs (and their schema).
4. Fixed mobile nav height (`100dvh`, scroll containment).
5. Added the "Feeling lost?" guide (see above).
6. Updated `sitemap.xml`, `_redirects`, `llms.txt`, `llms-full.txt` for `/about`.
7. Nov 2026: services restructured to three offers with pricing and a free diagnostic CTA (see Pages).
8. Nov 2026: added Air Waterfall and Outflank case studies (built from `f1rstword.html`), five project cards on home, a Home nav dropdown, and the `.svc-bridge` service card at the end of every case study.

## Working rules for Claude in this repo

- Plan first for big changes; Rudra reviews. **Do not commit or push unless asked.** When asked, commit with the attribution line from the session reminder and push to `main`.
- After UI changes, **verify in a browser** at 1280px and 375px: no horizontal scroll, no console errors, nothing overlapping. The preview pane throttles animation frames, so screenshots may show half-faded states.
- Validate HTML nesting and JSON-LD (`json.loads`) after scripted edits. Check all internal links return 200 on the dev server.
- Prefer scripted, assert-exactly-once edits for anything repeated across pages. Keep `.claude/` (local preview config) out of commits.
- Ask before adding anything outward-facing (new third-party services, analytics, forms, affiliate links).

---

# NEXT TO BUILD: Resources page

**Goal:** a curated **GTM / RevOps / Product Marketing resource hub** that earns organic search traffic (SEO) and gets cited by AI answer engines (AEO), while showing Rudra's taste and depth to clients and recruiters. Rudra will paste this into a fresh chat to start the task. Use the **existing design system above** (illustrated cards, tinted panels, pill buttons, hard shadows, Fraunces/Space Grotesk/Caveat). No new visual language.

## Where it goes

- Route **`/resources`** (`resources.html`). Consider hub-and-spoke for SEO depth later: `/resources` hub plus category pages such as `/resources/tools`, `/resources/books`. Decide with Rudra at the start; the default is **one hub page with category sections and anchors**, structured so a section can be split into its own page without rewriting.
- Add a **Resources** link to the nav on all pages (between Projects and Resume, or as a dropdown listing the categories as anchors), to the footer Navigate column, to `sitemap.xml`, `llms.txt`, `llms-full.txt`, `_redirects` (`/resources.html`), and a `BreadcrumbList` (Home > Resources).
- Add internal links in: home (small strip or card), service pages ("Learn more" box), About (skills), and the guide panel (`ROLES` in `guide.js`, then bump `?v=`).

## Content scope

Topics (tag every item): **GTM**, **RevOps**, **Product Marketing**.

Categories (one section each, each with a 40 to 60 word direct-answer intro):

1. **Articles**
2. **Lectures** (courses, talks, workshops)
3. **Videos**
4. **Newsletters**
5. **Podcasts**
6. **Books to read**
7. **Tools** with **pricing** and **MCP support** (does the tool offer an MCP server?)

Each resource card: title, author or source, type, topic tags, one-line "why it's worth your time" written by Rudra's voice ("My take"), and an outbound link (`target="_blank" rel="noopener"`; do not mark as `sponsored`/`nofollow` unless it is an affiliate link, and affiliate links need Rudra's approval and a visible disclosure).

**Tools cards/table** additionally show: what it does, best for, pricing (free tier yes/no, starting price, billing model, link to pricing page), **MCP: yes / no / community** (with link to the official MCP docs or server), category (CRM, enrichment, outbound, analytics, automation...), and a **"Last verified: <date>"** stamp.

## Design

- Page structure like `about.html`: gradient hero with `.hero-art` illustration, `.jump-links` row for the 7 categories, alternating `.section-wrap` / `.section-wrap.alt` sections, `.final-cta`.
- Cards: `.project-card.art-card` with a tinted `.card-art` panel and category icon (book, mic, play, mail, graduation cap, wrench, document; draw in the existing SVG style). Use a different tint per category. Tool cards can add pricing and MCP **pills** (reuse `.chips` / `.art-tag` styling); for comparison, add a responsive **comparison table** styled with the same borders and shadow (becomes stacked cards below 640px).
- Optional filter chips (Topic: All / GTM / RevOps / Product Marketing) as **progressive enhancement only**: all items are in the HTML and visible by default; JS merely hides non-matching ones.
- No thumbnails, logos or screenshots from third parties; no embedded players (no YouTube iframes). Use text and the site's own icons. This keeps the page fast and copyright-safe.

## SEO and AEO plan

- Title around "GTM, RevOps and Product Marketing Resources (Tools, Books, Podcasts) | Rudra Trivedi"; description with the real categories; canonical; OG tags.
- **Structured data (`@graph`)**: `CollectionPage`; `ItemList` per category (each `ListItem` with `name` and `url`); `Book` for books; `SoftwareApplication` for tools with `offers` only when the price is verified; `BreadcrumbList`; `FAQPage` mirroring a visible FAQ; `author`/`publisher` pointing at `#person`/`#org`; `dateModified` matching the visible "Last updated".
- **AEO**: answer-first intros per section ("The best tools for outbound are..."), definition blocks ("What is RevOps?", "What is an MCP server and why do GTM tools offer one?"), comparison tables with consistent columns, short Q&A, and clear entity names. Keep sentences quotable and factual.
- Publish **"Last updated"** at the top and per-tool "Last verified"; refresh quarterly.
- Update `llms.txt` / `llms-full.txt` with a Resources section (summary and links), and add to `sitemap.xml`.
- Internal linking: each service page links to the relevant resource sections; resources link back to services and case studies where Rudra has real experience (HubSpot, Clay, Apollo, Instantly, HeyReach, Konnector, Supabase, Claude Code, are on his skills list).

## Data and accuracy rules (important)

- **Do not guess pricing or MCP support.** Verify each tool from its official pricing page and MCP docs (web search/fetch at build time), record the source URL and date, and write "Check pricing page" when unclear. Prices and MCP availability change often.
- Write all descriptions in original words; do not copy text from the linked sites. Quote nothing beyond a few words.
- Only mark something "I use this" or "My pick" if Rudra says it is true. Ask him for his shortlist and his one-line take per item; propose candidates but let him confirm.
- Keep resources reputable and still maintained; check that every link returns 200 before publishing.
- Suggested workflow for a static site: keep the curated list in one data file (for example `resources/data.json`, ignored by the publish step via `.assetsignore`) and generate the HTML with a small Python script so updates are a data edit plus a rebuild. The generated HTML is what ships.

## Decisions to settle at the start of the new chat

1. One hub page or hub plus category pages (best for SEO depth)?
2. Rudra's shortlist per category and his "my take" lines (or let Claude research candidates and he approves).
3. Tools list: which tools, and are any affiliate links involved?
4. Filters on or off in v1?
5. Where the Resources link sits in the nav (single link vs dropdown with anchors).
6. How often to refresh and who owns the "last verified" dates.

**Definition of done:** page live at `/resources`, mobile and desktop verified, JSON-LD valid, FAQ mirrored in schema, sitemap/llms/redirects/nav/footer/guide updated, all outbound links return 200, all prices and MCP claims carry a source and date, nothing committed or pushed until Rudra approves.

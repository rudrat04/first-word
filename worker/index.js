// f1rstword.com Worker. Only /api/* reaches this code (see run_worker_first in wrangler.jsonc);
// everything else is served from static assets.
//
// POST /api/assessment: re-scores the self-assessment on the server, builds the PDF and sends two
// emails through Resend: Rudra's copy first (so a lead is never lost), then the visitor's.
// Secrets: RESEND_API_KEY (dashboard or .dev.vars). DRY_RUN=1 builds everything but sends nothing.
import {DATA} from './data.js';
import {validate, evaluate} from './core.js';
import {buildPdf} from './pdf.js';
import {visitorEmail, ownerEmail} from './emails.js';

const ORIGINS = ['https://f1rstword.com', 'https://www.f1rstword.com'];
const MAX_BODY = 20000;
const EMAIL_RE = /^[^\s@<>()[\]\\,;:"']{1,64}@[a-z0-9.-]{1,180}\.[a-z]{2,24}$/i;

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/api/assessment' || url.pathname === '/api/assessment/') return assessment(request, env, url);
    if (url.pathname.startsWith('/api/')) return json({ok: false, error: 'not_found'}, 404);
    return env.ASSETS.fetch(request);
  },
};

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {status, headers: {'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store'}});
}

// Plain page for visitors without JavaScript (the form then posts here directly).
function page(title, msg, status = 200) {
  const e = s => s.replace(/[&<>]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;'}[c]));
  return new Response(`<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${e(title)} | Rudra Trivedi</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#FFF6EE;color:#1A1523;font:17px/1.55 system-ui,sans-serif;padding:1.5rem}main{max-width:520px;background:#FFFDF9;border:2px solid #1A1523;border-radius:22px;box-shadow:5px 5px 0 #1A1523;padding:1.6rem}h1{font-family:Georgia,serif;margin:0 0 .5rem}a{color:#C23A20;font-weight:700}</style></head>
<body><main><h1>${e(title)}</h1><p>${e(msg)}</p><p><a href="/self-assessment">Back to the self-assessment</a> · <a href="/">Home</a></p></main></body></html>`,
    {status, headers: {'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store'}});
}

async function sendEmail(env, msg) {
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: {Authorization: 'Bearer ' + env.RESEND_API_KEY, 'Content-Type': 'application/json'},
    body: JSON.stringify(msg),
  });
  if (!r.ok) console.log('resend error', r.status, (await r.text()).slice(0, 300));
  return r.ok;
}

async function assessment(request, env, url) {
  const wantsJson = (request.headers.get('Accept') || '').includes('application/json');
  const fail = (status, error, msg) => wantsJson ? json({ok: false, error}, status) : page("That didn't go through", msg, status);

  if (request.method !== 'POST') return fail(405, 'method', 'Please use the form on the self-assessment page.');
  const origin = request.headers.get('Origin');
  if (origin && origin !== url.origin && !ORIGINS.includes(origin)) return fail(403, 'origin', 'Please use the form on f1rstword.com.');
  if (+(request.headers.get('Content-Length') || 0) > MAX_BODY) return fail(413, 'too_large', 'That was too much text. Please shorten your answer and try again.');
  const body = await request.text();
  if (body.length > MAX_BODY) return fail(413, 'too_large', 'That was too much text. Please shorten your answer and try again.');

  // ---- parse (JSON from the page script, or a plain form post without JavaScript)
  let raw;
  const type = request.headers.get('Content-Type') || '';
  try {
    if (type.includes('application/json')) raw = JSON.parse(body);
    else if (type.includes('application/x-www-form-urlencoded')) {
      const f = new URLSearchParams(body), answers = {};
      for (const q of DATA.questions) answers[q.id] = q.kind === 'check' ? f.getAll(q.id) : f.get(q.id);
      raw = {answers, name: f.get('name'), email: f.get('email'), website: f.get('website'), from: f.get('from'), _gotcha: f.get('_gotcha')};
    } else return fail(415, 'type', 'Please use the form on the self-assessment page.');
  } catch (e) { return fail(400, 'parse', 'Something in the form was garbled. Please try again.'); }
  if (!raw || typeof raw !== 'object') return fail(400, 'parse', 'Something in the form was garbled. Please try again.');

  // ---- spam trap: pretend it worked
  if (raw._gotcha) return wantsJson ? json({ok: true}) : page('Sent', 'Check your inbox.');

  // ---- contact details
  const str = (v, max) => (typeof v === 'string' ? v : '').replace(/[\u0000-\u001f\u007f<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, max);
  const contact = {name: str(raw.name, 100), email: str(raw.email, 200).toLowerCase(), website: str(raw.website, 200)};
  if (contact.name.length < 2) return fail(400, 'name', 'Please add your name.');
  if (!EMAIL_RE.test(contact.email)) return fail(400, 'email', 'Please check your email address.');

  // ---- answers: every required question, known labels only
  const v = validate(raw.answers && typeof raw.answers === 'object' ? raw.answers : {}, DATA);
  if (!v.ok) return fail(400, 'answers', 'Some answers were missing. Please go back and answer every question.');

  // ---- rate limits (per IP, then per recipient)
  const ip = request.headers.get('CF-Connecting-IP') || 'local';
  if (env.RL_IP && !(await env.RL_IP.limit({key: ip})).success) return fail(429, 'rate', 'Too many tries. Please wait a minute and try again.');
  if (env.RL_EMAIL && !(await env.RL_EMAIL.limit({key: contact.email})).success) return fail(429, 'rate', 'Too many tries. Please wait a minute and try again.');

  // ---- build
  const result = evaluate(v.answers, DATA);
  const from = typeof raw.from === 'string' && /^\/[\w\-/.]{0,100}$/.test(raw.from) ? raw.from : '';
  const meta = {from, country: request.cf && request.cf.country};
  const date = new Intl.DateTimeFormat('en-GB', {day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Asia/Kolkata'}).format(new Date());
  const pdf = await buildPdf(result, contact, DATA, date);
  const slug = contact.name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'results';
  const attachments = [{filename: `revenue-leak-map-${slug}.pdf`, content: pdf}];
  const owner = ownerEmail(result, contact, v.answers, DATA, meta);
  const visitor = visitorEmail(result, contact, DATA);

  if (env.DRY_RUN === '1') {
    return json({ok: true, dryRun: true, verdict: result.verdict.key, fit: result.fit.text, owner, visitor, pdf});
  }
  if (!env.RESEND_API_KEY) return fail(503, 'not_configured', 'Email is not set up yet. Please email rudra@f1rstword.com.');

  // ---- send: Rudra first, then the visitor
  const ownerOk = await sendEmail(env, {from: env.MAIL_FROM, to: [env.OWNER_EMAIL], reply_to: contact.email,
    subject: owner.subject, html: owner.html, text: owner.text, attachments});
  if (!ownerOk) return fail(502, 'send', 'Email failed. Please try again, or email rudra@f1rstword.com.');

  const visitorOk = await sendEmail(env, {from: env.MAIL_FROM, to: [contact.email], reply_to: env.OWNER_EMAIL,
    subject: visitor.subject, html: visitor.html, text: visitor.text, attachments});
  if (!visitorOk) {
    await sendEmail(env, {from: env.MAIL_FROM, to: [env.OWNER_EMAIL], reply_to: contact.email,
      subject: 'Their PDF copy failed: ' + contact.name + ' <' + contact.email + '>',
      text: "The visitor's copy of the self-assessment did not send. Their answers are in the previous email. Please send the PDF by hand.", attachments});
  }
  return wantsJson ? json({ok: true, visitor: visitorOk})
    : page(visitorOk ? 'Sent. Check your inbox.' : 'Got it.', visitorOk
      ? 'Your leak map is on its way as a PDF. If it is not there in a few minutes, check your spam folder.'
      : "I got your answers, but the email to you didn't go out. I'll send your leak map by hand within a day.");
}

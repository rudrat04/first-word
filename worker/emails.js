// The two emails: the visitor's copy (with the PDF) and Rudra's lead notification.
import {bookingUrl} from './core.js';

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
const BAND_BG = {leak: '#FF5233', patch: '#FFD5A0', solid: '#8FA9DA', unk: '#FFFDF9', na: '#FBEEE0'};
const BAND_FG = {leak: '#FFFDF9', patch: '#1A1523', solid: '#1A1523', unk: '#1A1523', na: '#453B52'};
const FONT = "font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif";

const shell = (inner, pre) => `<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"></head>
<body style="margin:0;padding:0;background:#FFF6EE;${FONT};color:#1A1523">
<span style="display:none;max-height:0;overflow:hidden">${esc(pre)}</span>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#FFF6EE"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#FFFDF9;border:2px solid #1A1523;border-radius:18px">
<tr><td style="padding:26px 26px 22px;font-size:15px;line-height:1.55">${inner}</td></tr></table>
<p style="font-size:12px;color:#453B52;margin:14px 0 0">Rudra Trivedi · GTM &amp; revenue systems · <a href="https://f1rstword.com" style="color:#C23A20">f1rstword.com</a></p>
</td></tr></table></body></html>`;

const mapTable = rows => `<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse;margin:6px 0 4px">${rows.map(r =>
  `<tr><td style="padding:6px 0;border-bottom:1px dashed #E3D6C8;font-size:14px"><b>${esc(r.name)}</b> <span style="color:#453B52;font-size:11px;text-transform:uppercase;letter-spacing:.06em">${esc(r.group)}</span></td>
  <td align="right" style="padding:6px 0;border-bottom:1px dashed #E3D6C8"><span style="display:inline-block;padding:2px 9px;border:1.5px solid #1A1523;border-radius:999px;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;background:${BAND_BG[r.band]};color:${BAND_FG[r.band]}">${esc(r.label)}${r.pct === null ? '' : ' ' + r.pct + '%'}</span></td></tr>`).join('')}</table>`;

const button = (href, label) => `<table role="presentation" cellpadding="0" cellspacing="0" style="margin:18px 0 6px"><tr><td style="background:#FF5233;border:2px solid #1A1523;border-radius:999px">
<a href="${esc(href)}" style="display:inline-block;padding:12px 22px;color:#FFFDF9;font-weight:700;font-size:15px;text-decoration:none">${esc(label)} &rarr;</a></td></tr></table>`;

export function visitorEmail(result, contact, DATA) {
  const v = result.verdict, first = String(contact.name || '').trim().split(/\s+/)[0] || 'there';
  const book = bookingUrl(result, DATA), showBook = v.key === 'now' || v.key === 'diy';
  const topHtml = result.top.map(r => `<li style="margin:0 0 10px"><b>${esc(r.name)}</b> (${esc(r.label.toLowerCase())})<br>
    <span style="color:#453B52">First fix:</span> ${esc(r.fix)}</li>`).join('');
  const inner = `<p style="margin:0 0 4px;font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#C23A20">Your revenue leak map</p>
<p style="margin:0 0 14px">Hi ${esc(first)},</p>
<p style="margin:0 0 14px">Thanks for taking the self-assessment. Your full leak map is attached as a PDF. Here's the short version.</p>
<div style="background:${v.key === 'now' ? '#FFEDD9' : v.key === 'diy' ? '#FFF1B8' : '#FBEEE0'};border:2px solid #1A1523;border-radius:14px;padding:14px 16px;margin:0 0 16px">
<p style="margin:0 0 4px;font-family:Georgia,serif;font-size:20px;font-weight:700">${esc(v.title)}</p><p style="margin:0">${esc(v.line)}</p></div>
${showBook ? button(book, v.key === 'now' ? v.cta : 'Book 30 min about your ' + (result.top[0] ? result.top[0].name.toLowerCase() : 'leaks')) +
  `<p style="margin:0 0 18px;font-size:13px;color:#453B52">${v.key === 'now' ? esc(v.ctaSub) : 'Optional. Try the first fix below first.'}</p>` : ''}
${result.top.length ? `<p style="margin:6px 0 8px;font-weight:700">Where to start</p><ol style="margin:0 0 14px;padding-left:20px">${topHtml}</ol>` : ''}
<p style="margin:6px 0 4px;font-weight:700">Stage by stage</p>${mapTable(result.rows)}
<p style="margin:16px 0 0">If anything here doesn't match what you see, reply to this email. I read every one.</p>
<p style="margin:12px 0 0">Rudra</p>`;
  const text = [`Hi ${first},`, '', 'Your full leak map is attached as a PDF. The short version:', '', v.title, v.line, '',
    ...(showBook ? ['Book 30 min: ' + book, ''] : []),
    ...(result.top.length ? ['Where to start:', ...result.top.map((r, i) => `${i + 1}. ${r.name} (${r.label.toLowerCase()}). First fix: ${r.fix}`), ''] : []),
    'Stage by stage:', ...result.rows.map(r => `- ${r.name}: ${r.label}${r.pct === null ? '' : ' (' + r.pct + '%)'}`), '',
    "If anything doesn't match what you see, reply to this email.", '', 'Rudra', 'f1rstword.com'].join('\n');
  return {subject: 'Your revenue leak map: ' + v.title.replace(/\.$/, ''), html: shell(inner, v.title + ' ' + v.line), text};
}

export function ownerEmail(result, contact, answers, DATA, meta) {
  const v = result.verdict;
  const site = contact.website ? ` (${contact.website})` : '';
  const rows = DATA.questions.map(q => {
    const a = answers[q.id]; const val = Array.isArray(a) ? a.join(', ') : a || '-';
    return `<tr><td style="padding:6px 8px 6px 0;vertical-align:top;font-size:13px;color:#453B52;width:52%">${String(q.n).padStart(2, '0')}. ${esc(q.q)}</td><td style="padding:6px 0;vertical-align:top;font-size:13px;font-weight:600">${esc(val)}</td></tr>`;
  }).join('');
  const inner = `<p style="margin:0 0 4px;font-size:12px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:#C23A20">New self-assessment · ${esc(result.fit.level)} fit</p>
<p style="margin:0 0 2px;font-family:Georgia,serif;font-size:21px;font-weight:700">${esc(contact.name)}${esc(site)}</p>
<p style="margin:0 0 14px"><a href="mailto:${esc(contact.email)}" style="color:#C23A20">${esc(contact.email)}</a> · reply goes straight to them</p>
<div style="background:#FFF1B8;border:2px solid #1A1523;border-radius:14px;padding:12px 14px;margin:0 0 14px;font-size:14px">
<b>Verdict shown:</b> ${esc(v.title)}<br><b>Fit (internal):</b> ${esc(result.fit.text)}<br><b>Top leaks:</b> ${esc(result.topText)}<br>
<b>Not sure answers:</b> ${result.notSure}<br><b>Came from:</b> ${esc(meta.from || '(direct or another site)')}${meta.country ? ' · ' + esc(meta.country) : ''}</div>
${answers.pain ? `<p style="margin:0 0 4px;font-weight:700">In their words</p><p style="margin:0 0 14px;padding:10px 12px;border-left:4px solid #FF5233;background:#FFF6EE">${esc(answers.pain)}</p>` : ''}
<p style="margin:0 0 4px;font-weight:700">Leak map</p>${mapTable(result.rows)}
<p style="margin:16px 0 4px;font-weight:700">All answers</p><table role="presentation" width="100%" cellpadding="0" cellspacing="0">${rows}</table>
<p style="margin:14px 0 0;font-size:12px;color:#453B52">They got the PDF attached here${meta.visitorSent === false ? ' <b style="color:#C23A20">(their copy FAILED to send: email it by hand)</b>' : ''}.</p>`;
  const text = [`${result.fit.level} fit: ${contact.name}${site} <${contact.email}>`, `Verdict: ${v.title}`, `Fit: ${result.fit.text}`,
    `Top leaks: ${result.topText}`, `Leak map: ${result.mapText}`, `Not sure: ${result.notSure}`, `Came from: ${meta.from || '(direct)'}`, '',
    ...DATA.questions.map(q => { const a = answers[q.id]; return `${String(q.n).padStart(2, '0')}. ${q.q}\n   ${Array.isArray(a) ? a.join(', ') : a || '-'}`; })].join('\n');
  return {subject: result.subject + site, html: shell(inner, result.fit.text), text};
}

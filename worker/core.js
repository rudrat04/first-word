// Self-assessment scoring, verdict and fit: ONE source for the page and the Worker.
// scripts/build_assessment.py inlines this file into self-assessment.html (with `export` stripped)
// and writes the question data to worker/data.js. Edit here, then rebuild the page.

export const LABEL = {leak: 'Leaking', patch: 'Patchy', solid: 'Solid', unk: "Can't see it", na: 'Not yet'};
const RANK = {leak: 0, unk: 1, patch: 2, solid: 3, na: 4};

// Check raw answers ({id: label | [labels] | text}) against the question data. Only known labels pass.
export function validate(raw, DATA) {
  const answers = {}, errors = [];
  for (const q of DATA.questions) {
    let v = raw[q.id];
    const labels = q.opts.map(o => o.label);
    if (q.kind === 'text') {
      v = typeof v === 'string' ? v.trim().slice(0, 1200) : '';
      if (v) answers[q.id] = v;
    } else if (q.kind === 'check') {
      const arr = (Array.isArray(v) ? v : v ? [v] : []).filter(x => typeof x === 'string');
      const ok = [...new Set(arr)].filter(x => labels.includes(x));
      if (ok.length !== arr.length) errors.push(q.id);
      if (ok.length) answers[q.id] = ok;
    } else {
      if (Array.isArray(v)) v = v[0];
      if (typeof v !== 'string' || !labels.includes(v)) { if (q.req || v) errors.push(q.id); continue; }
      answers[q.id] = v;
    }
  }
  return {ok: errors.length === 0, errors, answers};
}

export function evaluate(answers, DATA) {
  const S = DATA.stages, per = {};
  let notSure = 0;
  DATA.order.forEach(k => per[k] = {sum: 0, n: 0, ns: 0, na: 0});
  for (const q of DATA.questions) {
    if (!q.stage || !answers[q.id]) continue;
    const o = q.opts.find(x => x.label === answers[q.id]), p = per[q.stage];
    if (!o) continue;
    if (o.t === 'ns') { p.ns++; notSure++; } else if (o.t === 'na') p.na++; else { p.sum += o.s / 3; p.n++; }
  }
  const rows = DATA.order.map(k => {
    const p = per[k], s = p.n ? p.sum / p.n : null;
    let band;
    if (s === null) band = p.ns ? 'unk' : 'na';
    else if (p.ns) band = s >= .75 ? 'patch' : 'leak';       // a "not sure" caps a stage at patchy
    else band = s >= .75 ? 'solid' : s >= .45 ? 'patch' : 'leak';
    return {k, s, pct: s === null ? null : Math.round(s * 100), band, label: LABEL[band], ...S[k]};
  });
  const count = b => rows.filter(r => r.band === b).length;
  const counts = {leak: count('leak'), patch: count('patch'), solid: count('solid'), unk: count('unk'), na: count('na')};
  const issues = counts.leak + counts.unk;
  const top = rows.filter(r => r.band === 'leak' || r.band === 'unk' || r.band === 'patch')
    .sort((a, b) => RANK[a.band] - RANK[b.band] || (a.s ?? 0) - (b.s ?? 0)).slice(0, 3);

  const a = id => answers[id] || '';
  const sell = a('sell'), team = a('team'), custs = a('custs'), when = a('when'), deal = a('deal');
  const topName = top[0] ? top[0].name.toLowerCase() : '';

  // ---- verdict: does this visitor need Rudra?
  let verdict;
  if (/consumer|local/i.test(sell)) {
    verdict = {key: 'nofit', short: 'not a fit (consumer or local)', title: "I'm probably not the right person.",
      line: 'I build revenue systems for B2B teams. For a consumer or local business, someone else will help you more. The map below still shows where to look.'};
  } else if (team === 'Just the founder' && custs === 'None yet') {
    verdict = {key: 'nofit', short: 'too early', title: 'Too early for a system.',
      line: 'Win your first customers by hand and write down what worked. That becomes your system. Come back when you have a few.'};
  } else if (issues === 0 && counts.patch <= 2) {
    verdict = {key: 'good', short: 'good shape', title: "You're in good shape.",
      line: 'Nothing big is leaking. The next step is to measure it, so you know it stays that way.'};
  } else if (when && when !== 'Just exploring' && !(team === 'Just the founder' && /None|1 to 10/.test(custs)) &&
             (issues >= 3 || (issues >= 2 && /month|quarter/.test(when)))) {
    verdict = {key: 'now', short: 'needs help now', title: 'You need help now.',
      line: 'Several stages leak at once, and they feed each other. This is more than a quick fix.',
      cta: 'Book 30 min about your ' + topName, ctaSub: 'Bring this map. We start at the fix, not with discovery questions.'};
  } else {
    verdict = {key: 'diy', short: 'fix it yourself first', title: 'Fix it yourself first.',
      line: (top.length ? 'Start with ' + topName + ': the first fix is below. ' : '') + "You can do this yourself. If it's still leaking in a month, talk to me.",
      cta: 'Want a second pair of eyes? Book 30 min'};
  }

  // ---- internal fit flag for Rudra (never shown to the visitor)
  let pts = 0; const why = [];
  if (/B2B|businesses/.test(sell)) { pts += 2; why.push('B2B'); } else why.push(sell ? 'not B2B (' + sell + ')' : 'not B2B');
  if (/25k to|Over/.test(deal)) { pts += 2; why.push('deal ' + deal); } else if (/5k to/.test(deal)) { pts += 1; why.push('deal ' + deal); }
  if (/1 or 2|3 to 10/.test(team)) pts += 2; else if (team) pts += 1;
  if (team) why.push(team.toLowerCase());
  if (/month|quarter/.test(when)) { pts += 2; why.push('wants it ' + when.toLowerCase()); } else if (/year/.test(when)) pts += 1;
  if (issues >= 3) { pts += 1; why.push(issues + ' leaks or blind spots'); }
  const level = verdict.key === 'nofit' ? 'Low' : pts >= 7 ? 'High' : pts >= 4 ? 'Medium' : 'Low';

  const summary = counts.leak + ' leaking, ' + counts.patch + ' patchy, ' + counts.solid + ' solid' +
    (counts.unk ? ', and ' + counts.unk + " you can't see yet" : '') + '.';
  const subject = (level === 'High' ? '🔥 ' : '') + level + ' fit: ' +
    (top[0] ? top[0].name + ' ' + top[0].label.toLowerCase() : 'no clear leak') + ', ' + issues + ' leak' + (issues === 1 ? '' : 's') +
    ', ' + (when ? (when === 'Just exploring' ? 'just exploring' : 'wants it ' + when.toLowerCase()) : verdict.short);

  return {
    rows, top, counts, issues, notSure, verdict, summary, subject,
    fit: {level, pts, why, text: level + ' (' + pts + '/9): ' + why.join(', ')},
    mapText: rows.map(r => r.name + ': ' + r.label + (r.pct === null ? '' : ' (' + r.pct + '%)')).join(' | '),
    topText: top.map(r => r.name + ' (' + r.label + ')').join(', ') || 'none',
  };
}

// Booking link. Only the top leak goes in the URL, never a name or email.
export function bookingUrl(result, DATA) {
  const t = result.top[0];
  return DATA.cal + (t ? '?notes=' + encodeURIComponent('From the self-assessment. Top leak: ' + t.name + ' (' + t.label + ')') : '');
}

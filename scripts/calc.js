/* Pricing and ROI calculator for /pricing.
   Source file: scripts/calc.js. build_pricing.py inlines it into pricing.html.
   All pricing assumptions live in CFG. Only FLOOR, the audit, the workflow tiers and the
   care plan are published prices; the scope adjustments were approved by Rudra on 19 Nov 2026. */
(function (root) {
  var CFG = {
    usdRate: 40,              // site-wide INR:USD ratio
    floor: 100000,            // whole GTM system, smallest scope (published "from" price)
    rangeHigh: 1.3,           // top of the estimate range = estimate x 1.3
    segmentAdd: 0.12,         // +12% for each ICP segment beyond the first
    accountsBase: 2000,       // market size included in the floor
    accountsStep: 5000,       // every extra 5,000 accounts ...
    accountsAdd: 0.06,        // ... adds 6%
    channelsBoth: 0.15,       // email and LinkedIn together
    crm: { ok: 0, cleanup: 0.10, migrate: 0.20 },
    workflows: [0, 20000, 40000, 50000], // published: one from 20,000, three for 50,000
    carePlan: 10000,          // published, per month
    horizon: 36               // months simulated for payback
  };

  function round5k(n) { return Math.round(n / 5000) * 5000; }

  function compute(s) {
    var build = 0;
    if (s.gtm) {
      var extraAcc = Math.max(0, Math.ceil((s.accounts - CFG.accountsBase) / CFG.accountsStep));
      var mult = 1 + CFG.segmentAdd * (s.segments - 1) + CFG.accountsAdd * extraAcc +
        (s.channels === 'both' ? CFG.channelsBoth : 0) + (CFG.crm[s.crm] || 0);
      build = round5k(CFG.floor * mult);
    }
    var wf = CFG.workflows[s.workflows] || 0;
    var low = build + wf;
    var high = (build ? round5k(build * CFG.rangeHigh) : 0) + wf;
    var mid = (low + high) / 2;
    var running = s.running + (s.care ? CFG.carePlan : 0);
    var deals = s.meetings * s.close / 100;
    var gp = deals * s.deal * s.margin / 100;
    var cum = -mid, payback = null, months = [];
    for (var m = 1; m <= CFG.horizon; m++) {
      cum += (m > s.ramp ? gp : 0) - running;
      if (m <= 12) months.push(cum);
      if (payback === null && cum >= 0) payback = m;
    }
    var gp12 = gp * Math.max(0, 12 - s.ramp);
    var cost12 = mid + running * 12;
    return {
      low: low, high: high, mid: mid, running: running, deals: deals, gp: gp,
      payback: payback, gp12: gp12, cost12: cost12,
      roi: cost12 > 0 ? gp12 / cost12 : 0, net12: gp12 - cost12, months: months
    };
  }

  root.FWCalc = { CFG: CFG, compute: compute };
  if (typeof document === 'undefined') return;

  var DEALS = [25000, 50000, 75000, 100000, 150000, 200000, 300000, 500000, 750000, 1000000, 1500000, 2500000, 5000000];
  var ACCOUNTS = [1000, 2000, 5000, 10000, 20000, 50000];
  var form = document.getElementById('calcForm');
  if (!form) return;

  function readCur() { try { return localStorage.getItem('fw-cur'); } catch (e) { return null; } }
  function guessCur() {
    try { var tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; if (tz === 'Asia/Kolkata' || tz === 'Asia/Calcutta') return 'inr'; } catch (e) {}
    return 'usd';
  }
  var cur = readCur(); if (cur !== 'inr' && cur !== 'usd') cur = guessCur();

  function money(inr) {
    if (cur === 'usd') return '$' + Math.round(inr / CFG.usdRate).toLocaleString('en-US');
    return '₹' + Math.round(inr).toLocaleString('en-IN');
  }
  function val(name) { return form.elements[name]; }
  function radio(name) { var r = form.querySelector('input[name="' + name + '"]:checked'); return r ? r.value : ''; }

  function state() {
    return {
      gtm: val('gtm').checked,
      segments: +val('segments').value,
      accounts: ACCOUNTS[+val('accounts').value],
      channels: radio('channels'),
      crm: radio('crm'),
      workflows: +radio('workflows'),
      care: val('care').checked,
      running: +val('running').value,
      deal: DEALS[+val('deal').value],
      meetings: +val('meetings').value,
      close: +val('close').value,
      margin: +val('margin').value,
      ramp: +val('ramp').value
    };
  }

  function setOut(id, text, input) {
    var o = document.getElementById(id); if (o) o.textContent = text;
    if (input) input.setAttribute('aria-valuetext', text);
  }
  function fill(input) {
    var p = (input.value - input.min) / (input.max - input.min) * 100;
    input.style.setProperty('--p', p + '%');
  }

  function render() {
    var s = state(), r = compute(s);
    setOut('o-segments', s.segments + (s.segments === 1 ? ' segment' : ' segments'), val('segments'));
    setOut('o-accounts', s.accounts.toLocaleString('en-IN') + ' accounts', val('accounts'));
    setOut('o-running', money(s.running) + ' / month', val('running'));
    setOut('o-deal', money(s.deal), val('deal'));
    setOut('o-meetings', s.meetings + ' a month', val('meetings'));
    setOut('o-close', s.close + '%', val('close'));
    setOut('o-margin', s.margin + '%', val('margin'));
    setOut('o-ramp', s.ramp === 0 ? 'Right away' : s.ramp + (s.ramp === 1 ? ' month' : ' months'), val('ramp'));
    form.querySelectorAll('input[type=range]').forEach(fill);
    form.querySelectorAll('.gtm-only').forEach(function (el) { el.classList.toggle('is-off', !s.gtm); });

    var empty = r.low === 0;
    var range = empty ? 'Pick something to build' : (r.low === r.high ? money(r.low) : money(r.low) + ' to ' + money(r.high));
    setOut('s-build', range);
    setOut('mini-build', range);
    setOut('s-running', money(r.running) + ' a month');
    setOut('s-deals', (Math.round(r.deals * 10) / 10).toLocaleString('en-IN') + ' a month');
    setOut('s-gp', money(r.gp) + ' a month');
    var pb = r.payback === null ? (r.gp <= r.running ? 'Not at these numbers' : 'After ' + CFG.horizon + ' months') : 'Month ' + r.payback;
    setOut('s-payback', empty ? 'n/a' : pb);
    setOut('mini-payback', empty ? 'n/a' : pb);
    setOut('s-roi', empty ? 'n/a' : (Math.round(r.roi * 10) / 10) + '×');
    setOut('s-net', empty ? '' : (r.net12 >= 0 ? 'Net gain in year one: ' : 'Net cost in year one: ') + money(Math.abs(r.net12)));

    var bar = document.getElementById('s-bar');
    if (bar) {
      bar.innerHTML = '';
      r.months.forEach(function (c, i) {
        var d = document.createElement('span');
        d.className = c >= 0 ? 'pos' : 'neg';
        if (r.payback === i + 1) d.className += ' hit';
        d.title = 'Month ' + (i + 1) + ': ' + (c >= 0 ? 'ahead by ' : 'behind by ') + money(Math.abs(c));
        bar.appendChild(d);
      });
    }
  }

  form.addEventListener('input', render);
  form.addEventListener('change', render);
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.cur-toggle button');
    if (b) { cur = b.getAttribute('data-cur'); render(); }
  });
  form.classList.add('is-live');
  render();
})(typeof window !== 'undefined' ? window : globalThis);

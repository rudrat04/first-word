/* Carousel controls for .carousel and .snap-row (ui.js?v=1).
   Every card stays in the HTML and the track scrolls natively without JS.
   This adds arrows, dots and a counter, and hides them when nothing overflows. */
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';

  document.querySelectorAll('.carousel, .snap-row').forEach(function (track, t) {
    var items = Array.prototype.slice.call(track.children);
    if (items.length < 2) return;
    // Slides off to the side never intersect the viewport, so show them now.
    items.forEach(function (it) { it.classList.add('visible'); });

    var label = track.getAttribute('aria-label') || 'Cards';
    var cc = document.createElement('div');
    cc.className = 'cc';
    cc.hidden = true;
    var dots = document.createElement('div');
    dots.className = 'cc-dots';
    var count = document.createElement('span');
    count.className = 'cc-count';
    var btns = document.createElement('div');
    btns.className = 'cc-btns';
    var prev = document.createElement('button');
    var next = document.createElement('button');
    prev.type = next.type = 'button';
    prev.className = next.className = 'cc-btn';
    prev.setAttribute('aria-label', 'Previous: ' + label);
    next.setAttribute('aria-label', 'Next: ' + label);
    prev.innerHTML = ARROW.replace('<svg', '<svg style="transform:rotate(180deg)"');
    next.innerHTML = ARROW;
    btns.appendChild(prev);
    btns.appendChild(next);

    var dotEls = items.map(function (it, i) {
      var d = document.createElement('button');
      d.type = 'button';
      d.className = 'cc-dot';
      d.setAttribute('aria-label', 'Show card ' + (i + 1) + ' of ' + items.length);
      d.addEventListener('click', function () { go(i); });
      dots.appendChild(d);
      return d;
    });
    dots.appendChild(count);
    cc.appendChild(dots);
    cc.appendChild(btns);
    track.parentNode.insertBefore(cc, track.nextSibling);

    function padLeft() { return parseFloat(getComputedStyle(track).paddingLeft) || 0; }
    function offsetOf(it) { return it.getBoundingClientRect().left - track.getBoundingClientRect().left + track.scrollLeft - padLeft(); }
    function go(i) {
      i = Math.max(0, Math.min(items.length - 1, i));
      track.scrollTo({ left: offsetOf(items[i]), behavior: reduce ? 'auto' : 'smooth' });
    }
    function current() {
      var best = 0, dist = Infinity;
      items.forEach(function (it, i) {
        var d = Math.abs(offsetOf(it) - track.scrollLeft);
        if (d < dist) { dist = d; best = i; }
      });
      return best;
    }
    function update() {
      var over = track.scrollWidth > track.clientWidth + 4;
      cc.hidden = !over;
      if (!over) return;
      var i = current();
      dotEls.forEach(function (d, k) { d.setAttribute('aria-current', k === i ? 'true' : 'false'); });
      count.textContent = (i + 1) + ' / ' + items.length;
      prev.disabled = track.scrollLeft <= 2;
      next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 2;
    }
    prev.addEventListener('click', function () { go(current() - 1); });
    next.addEventListener('click', function () { go(current() + 1); });
    var raf = 0;
    track.addEventListener('scroll', function () {
      if (raf) return;
      raf = requestAnimationFrame(function () { raf = 0; update(); });
    }, { passive: true });
    if (window.ResizeObserver) new ResizeObserver(update).observe(track);
    else window.addEventListener('resize', update);
    update();
  });
})();

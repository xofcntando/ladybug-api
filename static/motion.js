/* Ladybug motion layer v1.0 - no dependencies, safe to load deferred.
   Adds: aurora background, scroll progress, scroll-reveal for dynamically rendered
   tiles/cards, cursor spotlight, button ripple, page-swap animation, smooth theme
   switch and a tiny ladybug that crawls along the bottom edge. Respects
   prefers-reduced-motion. If anything here fails the site simply stays static. */
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var doc = document, root = doc.documentElement;

  // elements that get the reveal treatment (the console renders them after load)
  var REVEAL = '.tile,.task,.step,.why-card,.anime-card,.kd-card,.card,.cin-strip,.recent-chip,.fav-chip,' +
    '.navgroup,.toolhead,.panel,.pr-tester-card,.pr-tester-section,.pr-hero,.pr-btn';
  var SPOT = '.tile,.card,.why-card,.task,.anime-card,.kd-card';

  function mk(tag, attrs) {
    var e = doc.createElement(tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    return e;
  }

  function init() {
    root.classList.add('mo-ready');
    if (reduce) { return; }

    // ---- aurora + progress bar + crawling bug
    var aur = mk('div', { id: 'lb-aurora', 'aria-hidden': 'true' });
    aur.innerHTML = '<i></i><i></i><i></i>';
    doc.body.prepend(aur);

    var bar = mk('div', { id: 'lb-progress', 'aria-hidden': 'true' });
    doc.body.append(bar);
    var ticking = false;
    function onScroll() {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        var h = root.scrollHeight - root.clientHeight;
        bar.style.transform = 'scaleX(' + (h > 0 ? Math.min(1, root.scrollTop / h) : 0) + ')';
        ticking = false;
      });
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();

    if (doc.getElementById('lb-mark')) {
      var bug = mk('div', { id: 'lb-bug', 'aria-hidden': 'true' });
      bug.innerHTML = '<svg viewBox="0 0 64 64"><use href="#lb-mark"/></svg>';
      doc.body.append(bug);
    }

    // ---- scroll reveal
    var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('mo-in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 }) : null;

    function tag(node) {
      if (node.nodeType !== 1) return;
      var list = node.matches && node.matches(REVEAL) ? [node] : [];
      if (node.querySelectorAll) list = list.concat([].slice.call(node.querySelectorAll(REVEAL)));
      list.forEach(function (el) {
        if (el.__mo) return;
        el.__mo = true;
        // never hide something that is nested inside an element that already animates in
        if (el.parentElement && el.parentElement.closest('.mo') && !el.matches('.tile,.card,.task,.step,.why-card')) return;
        var sib = el.parentElement ? [].indexOf.call(el.parentElement.children, el) : 0;
        el.style.setProperty('--mo-i', Math.min(sib, 10));
        el.classList.add('mo');
        if (!io) el.classList.add('mo-in'); else io.observe(el);
        if (el.matches(SPOT) && !el.querySelector(':scope>.mo-spot')) {
          if (getComputedStyle(el).position === 'static') el.style.position = 'relative';
          el.appendChild(mk('i', { class: 'mo-spot', 'aria-hidden': 'true' }));
        }
      });
    }

    var mo = new MutationObserver(function (muts) {
      muts.forEach(function (m) { m.addedNodes.forEach(tag); });
    });
    mo.observe(doc.body, { childList: true, subtree: true });
    tag(doc.body);

    // ---- page swap animation when the console changes tool
    window.addEventListener('hashchange', function () {
      var t = doc.getElementById('tool');
      if (!t) return;
      t.classList.remove('mo-swap'); void t.offsetWidth; t.classList.add('mo-swap');
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    // ---- cursor spotlight
    doc.addEventListener('pointermove', function (e) {
      var t = e.target.closest && e.target.closest(SPOT);
      if (!t) return;
      var r = t.getBoundingClientRect();
      t.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      t.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });

    // ---- ripple on buttons
    doc.addEventListener('pointerdown', function (e) {
      var b = e.target.closest && e.target.closest('button.ghost,.go,.cta,.freekey,.pr-btn');
      if (!b || b.disabled) return;
      var r = b.getBoundingClientRect();
      var s = mk('span', { class: 'mo-ripple' });
      s.style.left = (e.clientX - r.left) + 'px';
      s.style.top = (e.clientY - r.top) + 'px';
      if (getComputedStyle(b).position === 'static') b.style.position = 'relative';
      b.style.overflow = 'hidden';
      b.appendChild(s);
      setTimeout(function () { s.remove(); }, 700);
    }, { passive: true });

    // ---- smooth light/dark switch
    doc.addEventListener('click', function (e) {
      if (!(e.target.closest && e.target.closest('#themebtn'))) return;
      root.classList.add('mo-theme');
      setTimeout(function () { root.classList.remove('mo-theme'); }, 500);
    });
  }

  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', init); else init();
})();

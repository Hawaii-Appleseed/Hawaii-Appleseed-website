// Live estimates: fills the numbers on a page from tax-fairness/data/estimates.json, which the
// Mac mini rewrites when the tax model publishes new results. Load it after the page's markup:
//   <div data-est-page="tax-credits"> ... <span data-est="all_total">$82.8M</span> ... </div>
//   <script defer src="https://hawaii-appleseed.github.io/Hawaii-Appleseed-website/tax-fairness/estimates.js"></script>
//
// The number already in the HTML is the fallback: if the file can't load, or lacks any key the
// page uses, the page is left exactly as pasted, never half updated.
//   data-est="key"          text
//   data-est-w="key"        style.width, percent
//   data-est-flex="key"     style.flex
//   data-est-title="..."    title attribute; {key} is replaced
(function () {
  'use strict';
  var self = document.currentScript ? document.currentScript.src : 'estimates.js';
  var url = new URL('data/estimates.json', self).href;

  function fill(root, page) {
    var jobs = [];
    var complete = true;
    function each(attr, from, apply) {
      root.querySelectorAll('[' + attr + ']').forEach(function (el) {
        var v = from(el.getAttribute(attr));
        if (v === undefined) complete = false;
        else jobs.push(function () { apply(el, v); });
      });
    }
    function text(k) { return page.text[k]; }
    function size(k) { return page.size[k]; }
    each('data-est', text, function (el, v) {
      var t = el.querySelector('.tfc-pp-num') || el; // the build wraps some amounts in a styled span
      el.setAttribute('data-est-value', v); // for scripts that animate the number
      if (t.textContent !== v) t.textContent = v;
    });
    each('data-est-w', size, function (el, v) { el.style.width = v + '%'; });
    each('data-est-flex', size, function (el, v) { el.style.flex = String(v); });
    each('data-est-title', function (tpl) {
      var ok = true;
      var s = tpl.replace(/\{(\w+)\}/g, function (_, k) { if (text(k) === undefined) ok = false; return text(k); });
      return ok ? s : undefined;
    }, function (el, v) { el.title = v; });
    if (complete) jobs.forEach(function (j) { j(); });
    else console.error('estimates.js: the data file lacks a value this page uses; keeping the built-in numbers');
  }

  function start() {
    var roots = document.querySelectorAll('[data-est-page]');
    if (!roots.length) return;
    fetch(url)
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error('HTTP ' + r.status)); })
      .then(function (data) {
        roots.forEach(function (root) {
          var page = data.pages[root.getAttribute('data-est-page')];
          if (page) fill(root, page);
        });
      })
      .catch(function (err) { console.error('estimates.js: keeping the built-in numbers', err); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();

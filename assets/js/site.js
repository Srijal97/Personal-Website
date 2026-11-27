// Colour theme switch in the footer: Auto (follows the device), Light or Dark.
// The choice is kept in localStorage ("fn-theme"); a small script in the <head> applies it before the page paints.
(function () {
  var g = document.querySelector('.theme');
  if (!g) return;
  g.hidden = false;
  var d = document.documentElement, b = g.querySelectorAll('button');
  function set(t) {
    if (t === 'auto') delete d.dataset.theme; else d.dataset.theme = t;
    try { t === 'auto' ? localStorage.removeItem('fn-theme') : localStorage.setItem('fn-theme', t); } catch (e) {}
    b.forEach(function (x) { x.setAttribute('aria-pressed', x.dataset.t === t ? 'true' : 'false'); });
  }
  b.forEach(function (x) { x.addEventListener('click', function () { set(x.dataset.t); }); });
  set(d.dataset.theme || 'auto');
})();

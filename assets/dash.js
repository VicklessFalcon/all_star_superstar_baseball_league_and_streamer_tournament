// A tiny stand-in for the dashboard runtime: loads the JSON files named in
// window.DASH_SOURCES, then runs every registered drawing on the page.
window.dash = (function () {
  const sources = window.DASH_SOURCES || {};
  const cache = {}, failed = {}, draws = {};
  const params = Object.assign({}, window.DASH_PARAMS || {});
  new URLSearchParams(location.search).forEach((v, k) => { if (k in params) params[k] = v; });

  function data(id) {
    if (id in cache) return { status: 'ok', data: cache[id] };
    if (failed[id]) return { status: 'error', data: [] };
    return { status: 'loading', data: [] };
  }
  function run(name) {
    document.querySelectorAll(`[data-draw="${name}"]`).forEach((el) => {
      try { draws[name](el); } catch (e) { console.error(name, e); }
    });
  }
  function runAll() { Object.keys(draws).forEach(run); }
  function draw(name, fn) { draws[name] = fn; run(name); }
  function setParams(p) {
    Object.assign(params, p);
    const q = new URLSearchParams(location.search);
    Object.entries(p).forEach(([k, v]) => q.set(k, v));
    history.replaceState(null, '', '?' + q.toString());
    runAll();
  }
  Promise.all(Object.entries(sources).map(([id, url]) =>
    fetch(url, { cache: 'no-cache' }).then((r) => r.json()).then((j) => { cache[id] = j; }).catch(() => { failed[id] = true; })
  )).then(runAll);
  let t; window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(runAll, 150); });
  return {
    data, draw, setParams, params: () => params,
    colors: ['#3b82f6', '#e8743b', '#19a979', '#c9a227'],
    onData: (fn) => fn()
  };
})();

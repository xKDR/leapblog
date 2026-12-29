/* The mockup bar: switch between the six directions and between each one's
   Home and Article view. Not part of any design.

   It must work when a page is opened on its own (the app's Files pane shows a
   page without its folder, and may not give it a normal address), so the
   Home / Article switch keeps its state here and never relies on the URL. */
(function () {
  const DIRS = [
    ['01', 'Tune-up', '01-tune-up.html'],
    ['02', 'Contents page', '02-contents-page.html'],
    ['03', 'Broadsheet', '03-broadsheet.html'],
    ['04', 'Three verticals', '04-three-verticals.html'],
    ['05', 'Working paper', '05-working-paper.html'],
    ['06', 'The issue', '06-the-issue.html']
  ];
  const L = window.LEAP;
  L.dirs = DIRS;
  const here = document.documentElement.dataset.file || location.pathname.split('/').pop();
  const bare = /[?&]bare\b/.test(location.search);            // build.py's screenshots
  const linked = /^(https?|file):$/.test(location.protocol);   // other pages reachable by link
  const views = () => document.querySelectorAll('[data-view]');
  let view = location.hash === '#article' ? 'article' : 'home';

  function show(v) {
    view = v === 'article' ? 'article' : 'home';
    views().forEach(el => { el.hidden = el.dataset.view !== view; });
    document.querySelectorAll('.mockbar [data-go]').forEach(b => b.classList.toggle('on', b.dataset.go === view));
    document.querySelectorAll('.mockbar a[data-dir]').forEach(a => { a.href = a.dataset.dir + '#' + view; });
    try { history.replaceState(null, '', '#' + view); } catch (e) { /* no address to update */ }
    window.scrollTo(0, 0);
  }
  L.show = show;

  document.addEventListener('DOMContentLoaded', () => {
    if (bare) { document.body.classList.add('embedded'); show(view); return; }
    const bar = document.createElement('nav');
    bar.className = 'mockbar';
    const dirs = DIRS.map(d => {
      const on = d[2] === here ? 'on' : '';
      return linked ? `<a data-dir="${d[2]}" href="${d[2]}" class="${on}">${d[0]} ${d[1]}</a>`
                    : `<span class="d ${on}">${d[0]} ${d[1]}</span>`;
    }).join('');
    bar.innerHTML =
      (linked ? `<a class="all" href="index.html">Leap mockups</a>` : `<span class="all d">Leap mockups</span>`) +
      `<span class="lbl">·</span>` + dirs +
      (linked ? '' : `<span class="lbl">each direction is its own file</span>`) +
      (views().length ? `<span class="sep"></span><span class="lbl">Page</span>
        <button data-go="home">Home</button><button data-go="article">Article</button>` : '');
    document.body.prepend(bar);
    bar.querySelectorAll('[data-go]').forEach(b => b.addEventListener('click', () => show(b.dataset.go)));
    show(view);
  });

  /* links inside a mockup ("#article", "#home") switch the view in place */
  document.addEventListener('click', e => {
    const a = e.target.closest && e.target.closest('a[href="#article"], a[href="#home"]');
    if (!a) return;
    e.preventDefault();
    show(a.getAttribute('href').slice(1));
  });
  window.addEventListener('hashchange', () => {
    const v = location.hash === '#article' ? 'article' : 'home';
    if (v !== view) show(v);
  });
})();

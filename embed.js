/* Sal App — páginas abertas dentro do app (Início, Como usar, Privacidade, Novidades)
   Quando a página está dentro do app, esconde o cabeçalho próprio e faz os links
   entre páginas navegarem no app, mantendo a barra lateral. */
(function () {
  var inApp = false;
  try { inApp = window.top !== window && window.top.location.origin === location.origin; } catch (e) {}
  if (!inApp) return;
  document.documentElement.classList.add('embed');
  var PAGES = /\/(inicio|ajuda|privacidade|novidades)\.html$/;
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || a.target === '_blank') return;
    var u = new URL(a.href, location.href);
    if (u.origin !== location.origin) return;
    if (u.pathname === location.pathname && u.hash) return; // âncora na mesma página
    var m = u.pathname.match(PAGES);
    if (m) { e.preventDefault(); window.top.location.hash = m[1] + (u.hash ? '/' + u.hash.slice(1) : ''); return; }
    if (/\/$|\/index\.html$/.test(u.pathname)) { e.preventDefault(); if (window.top.salHidePage) window.top.salHidePage(); }
  });
})();

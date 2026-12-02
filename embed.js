/* Sal App — páginas abertas dentro do app (Início, Como usar, Privacidade, Novidades)
   Quando a página está dentro do app, esconde o cabeçalho próprio e faz os links
   entre páginas navegarem no app, mantendo a barra lateral. */
(function () {
  var inApp = false;
  try { inApp = window.top !== window && window.top.location.origin === location.origin; } catch (e) {}
  if (!inApp) return;
  document.documentElement.classList.add('embed');
  // Usa as mesmas cores do app (tema, paleta e fundo claro/escuro escolhidos lá)
  try {
    var cs = window.top.getComputedStyle(window.top.document.documentElement), root = document.documentElement;
    var map = { '--bg': '--bg', '--paper': '--paper', '--ink': '--ink', '--muted': '--muted', '--line': '--line', '--gold': '--gold', '--gold-deep': '--gold-deep', '--soft': '--gold-soft', '--tint': '--tint' };
    for (var k in map) { var v = cs.getPropertyValue(map[k]).trim(); if (v) root.style.setProperty(k, v); }
    root.style.colorScheme = window.top.document.body.classList.contains('dark') ? 'dark' : 'light';
  } catch (e) {}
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

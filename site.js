(function () {
  'use strict';
  var apkUrl = '';

  function get(id) { return document.getElementById(id); }

  var menu = get('menu');
  var nav = get('nav');
  var mobile = window.matchMedia('(max-width: 760px)');

  function setMenu(open) {
    menu.hidden = !mobile.matches;
    menu.setAttribute('aria-expanded', String(open));
    menu.textContent = open ? 'Закрыть' : 'Меню';
    nav.hidden = mobile.matches && !open;
  }
  menu.onclick = function () { setMenu(nav.hidden); };
  nav.onclick = function () { setMenu(false); };
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && mobile.matches && !nav.hidden) {
      setMenu(false);
      menu.focus();
    }
  });
  mobile.addListener(function () { setMenu(false); });
  setMenu(false);

  if (!apkUrl) return;
  var url;
  try { url = new URL(apkUrl); } catch (error) { return; }
  if (url.protocol !== 'https:' || url.username || url.password ||
      url.search || url.hash || !/\.apk$/i.test(url.pathname)) return;

  get('apk').href = url.href;
  get('availability').hidden = true;
  get('actions').hidden = false;
  if (navigator.clipboard && navigator.clipboard.writeText) {
    get('copy').hidden = false;
    get('copy').onclick = function () {
      navigator.clipboard.writeText(url.href).then(function () {
        get('result').textContent = 'Ссылка скопирована';
      }, function () {
        get('result').textContent = 'Скопируйте ссылку вручную — ' + url.href;
      });
    };
  }
}());

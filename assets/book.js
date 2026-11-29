'use strict';
(() => {
  const ownScript = document.currentScript || Array.from(document.scripts).find(s => /\/assets\/book\.js(?:[?#]|$)/.test(s.src));
  const siteRoot = ownScript ? new URL('../', ownScript.src) : new URL('./', document.baseURI);
  const read = key => {try { return localStorage.getItem(key); } catch (_) { return null; }};
  const write = (key, val) => {try { localStorage.setItem(key, val); } catch (_) { /* Storage is optional. */ }};
  const reader = document.querySelector('.reader');
  const defaultView = window.matchMedia('(max-width: 640px)').matches ? 'zh' : 'both';
  let view = read('poetry-view') || defaultView;
  if (!['zh','en','both'].includes(view)) view = defaultView;
  const setView = value => {
    document.body.dataset.view = value;
    document.querySelectorAll('[data-set-view]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.setView === value)));
    write('poetry-view', value);
  };
  if (reader) setView(view);
  document.querySelectorAll('[data-set-view]').forEach(b => b.addEventListener('click', () => setView(b.dataset.setView)));
  const theme = read('poetry-theme') === 'night' ? 'night' : 'paper';
  const setTheme = value => {
    document.body.dataset.theme = value;
    document.querySelectorAll('[data-theme-toggle]').forEach(b => { b.textContent = value === 'night' ? '浅色 / Light' : '深色 / Dark'; b.setAttribute('aria-pressed', String(value === 'night')); });
    write('poetry-theme', value);
  };
  setTheme(theme);
  document.querySelectorAll('[data-theme-toggle]').forEach(b => b.addEventListener('click', () => setTheme(document.body.dataset.theme === 'night' ? 'paper' : 'night')));
  let size = Number(read('poetry-size')) || 18;
  size = Math.max(16, Math.min(24, size));
  const setSize = value => { size = Math.max(16,Math.min(24,value)); document.documentElement.style.setProperty('--verse-size',`${size}px`); write('poetry-size',String(size)); };
  setSize(size);
  document.querySelectorAll('[data-size]').forEach(b => b.addEventListener('click', () => setSize(size + Number(b.dataset.size))));
  const settings = window.BOOK_SETTINGS || {};
  const support = typeof settings.supportUrl === 'string' ? settings.supportUrl.trim() : '';
  let supportUrl = '';
  if (support) {
    try {
      const u = new URL(support);
      if (u.protocol === 'https:' && u.hostname && !u.username && !u.password && !/\s/.test(support)) {
        supportUrl = u.href;
      }
    } catch (_) { /* Do not expose an invalid payment link. */ }
  }
  const supportQr = Array.isArray(settings.supportQr) ? settings.supportQr.filter(q => {
    if (!q || typeof q.label !== 'string' || !q.label.trim() || typeof q.src !== 'string') return false;
    return /^assets\/support\/[^\\%?#]+\.(?:png|jpe?g|webp|gif)$/i.test(q.src) &&
      !/[\u0000-\u001f]/.test(q.src) && !q.src.split('/').some(part => part === '..' || part === '.' || !part);
  }) : [];
  if (!supportUrl && !supportQr.length) return;

  let dialog;
  let opener;
  const element = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text) node.textContent = text;
    return node;
  };
  const makeDialog = () => {
    const box = element('dialog', 'support-dialog');
    box.setAttribute('aria-labelledby', 'support-title');
    box.setAttribute('aria-describedby', 'support-copy');
    const head = element('div', 'support-heading');
    const title = element('h2', '', '支持创作');
    title.id = 'support-title';
    const close = element('button', 'support-close', '关闭');
    close.type = 'button';
    close.setAttribute('aria-label', '关闭支持创作窗口');
    close.autofocus = true;
    close.addEventListener('click', () => box.close());
    head.append(title, close);
    const intro = element('p', 'support-copy', '谢谢你读到这里。作品始终免费阅读，支持完全自愿。');
    intro.id = 'support-copy';
    const english = element('p', 'support-translation', 'Thank you for reading. All poems remain free to read; support is entirely voluntary.');
    english.lang = 'en';
    box.append(head, intro, english);
    if (supportUrl) {
      const link = element('a', 'support-external', '前往打赏页面 ↗');
      link.href = supportUrl;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      box.append(link);
    }
    if (supportQr.length) {
      const grid = element('div', 'support-qr-grid');
      supportQr.forEach(q => {
        const card = element('figure', 'support-qr');
        const img = element('img');
        img.src = new URL(q.src, siteRoot).href;
        img.alt = q.label + '收款二维码';
        img.width = 240;
        img.height = 240;
        img.decoding = 'async';
        const label = element('figcaption', '', q.label);
        card.append(img, label);
        grid.append(card);
      });
      box.append(grid);
    }
    box.addEventListener('close', () => {
      document.body.classList.remove('support-open');
      if (opener && document.contains(opener)) opener.focus();
    });
    box.addEventListener('click', event => {
      if (event.target !== box) return;
      const rect = box.getBoundingClientRect();
      if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) box.close();
    });
    document.body.append(box);
    return box;
  };
  document.querySelectorAll('[data-support]').forEach(button => {
    button.hidden = false;
    button.addEventListener('click', () => {
      opener = button;
      if (!dialog) dialog = makeDialog();
      dialog.showModal();
      document.body.classList.add('support-open');
    });
  });
})();

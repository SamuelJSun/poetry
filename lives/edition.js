'use strict';
(() => {
  // Keep direct bookmarks to the original home-page table of contents.
  if (document.body.classList.contains('home-page') && location.hash === '#contents') {
    location.replace(new URL('poems/index.html#contents', document.baseURI).href);
    return;
  }
  const menu = document.querySelector('.sources,.small-toc');
  if (menu) {
    document.addEventListener('click', event => {
      if (!menu.contains(event.target) || event.target.closest('a')) menu.open = false;
    });
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && menu.open) {
        menu.open = false;
        menu.querySelector('summary').focus();
      }
    });
  }
  if (!document.querySelector('.long-form')) return;
  const chapters = Array.from(document.querySelectorAll('.long-form h2[id]'));
  const anchors = Array.from(document.querySelectorAll('.wide-toc a, .small-toc a'));
  let active = null;
  let pending = false;
  const track = () => {
    pending = false;
    let id = '';
    for (const h of chapters) {
      if (h.getBoundingClientRect().top > Math.max(100,innerHeight * .21)) break;
      id = '#' + h.id;
    }
    if (id === active) return;
    active = id;
    for (const a of anchors) {
      if (a.getAttribute('href') === id) {
        a.setAttribute('aria-current', 'location');
        const rail = a.closest('.wide-toc');
        if (rail) {
          const r = rail.getBoundingClientRect(), p = a.getBoundingClientRect();
          if (p.bottom > r.bottom || p.top < r.top) rail.scrollTop += (p.top - r.top) - r.height/2;
        }
      } else a.removeAttribute('aria-current');
    }
  };
  const schedule = () => {if (!pending) {pending = true; requestAnimationFrame(track);}};
  window.addEventListener('scroll',schedule,{passive:true});
  window.addEventListener('resize',schedule);
  window.addEventListener('load',schedule);
  track();

  if (!window.HTMLDialogElement || !HTMLDialogElement.prototype.showModal) return;
  const dialog=document.createElement('dialog');
  dialog.className='zoom-dialog';
  dialog.setAttribute('aria-label','放大查看图片');
  dialog.innerHTML='<div><button type="button" autofocus>关闭</button></div><img alt=""><p></p>';
  document.body.appendChild(dialog);
  const image=dialog.querySelector('img');
  const caption=dialog.querySelector('p');
  let trigger;
  dialog.querySelector('button').onclick=()=>dialog.close();
  dialog.addEventListener('click',e=>{if (e.target===dialog) dialog.close();});
  dialog.addEventListener('close',()=>{if (trigger) trigger.focus({preventScroll:true});});
  document.querySelectorAll('figure img').forEach(img=>{
    img.dataset.zoom='';
    img.tabIndex=0;
    img.setAttribute('role','button');
    img.setAttribute('aria-haspopup','dialog');
    img.setAttribute('aria-label','放大查看图片，'+img.alt);
    const show=()=>{
      trigger=img;
      image.alt=img.alt;
      image.src=img.src;
      caption.textContent=img.alt;
      dialog.showModal();
    };
    img.addEventListener('click',show);
    img.addEventListener('keydown',e=>{
      if (e.key==='Enter'||e.key===' ') {e.preventDefault();show();}
    });
  });
})();

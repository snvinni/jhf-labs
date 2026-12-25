// Melhorias opcionais: sem este arquivo, o site continua completo.
document.documentElement.classList.add('js');

// Menu do celular: fecha com Esc ou ao tocar fora
const menu = document.querySelector('.menu');
document.addEventListener('click', (e) => { if (menu?.open && !menu.contains(e.target)) menu.open = false; });
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && menu?.open) { menu.open = false; menu.querySelector('summary').focus(); }
});

// Assuntos do contato
const list = document.querySelector('.subj');
if (list) {
  const tabs = [...list.querySelectorAll('button')];
  const panels = tabs.map((t) => document.getElementById(t.getAttribute('aria-controls')));
  const show = (i, focus) => {
    tabs.forEach((t, k) => {
      t.setAttribute('aria-selected', k === i);
      t.tabIndex = k === i ? 0 : -1;
      panels[k].hidden = k !== i;
    });
    if (focus) tabs[i].focus();
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => show(i));
    t.addEventListener('keydown', (e) => {
      const step = { ArrowDown: 1, ArrowUp: -1 }[e.key];
      if (step) { e.preventDefault(); show((i + step + tabs.length) % tabs.length, true); }
    });
  });
  list.hidden = false;
  show(0);
}

// Página de baixar: no celular, abre direto a loja do aparelho; os botões ficam para quem voltar ou estiver no computador.
// O Google Play recebe a origem que está no endereço. Com ?escolher na ponta, a página não sai do lugar.
const stores = document.querySelector('.stores');
if (stores) {
  const [ios, play] = ['ios', 'play'].map((s) => stores.querySelector(`[data-store=${s}]`));
  const ua = navigator.userAgent;
  const first = /android/i.test(ua) ? play : /iphone|ipad|ipod/i.test(ua) ? ios : null;
  if (first) {
    stores.prepend(first);
    (first === ios ? play : ios).classList.add('other');
  }
  const from = new URLSearchParams(location.search);
  const utm = ['source', 'medium', 'campaign'].map((k) => [`utm_${k}`, from.get(`utm_${k}`)]).filter(([, v]) => /^[\w.-]{1,60}$/.test(v ?? ''));
  if (utm.some(([k]) => k === 'utm_source')) {
    const link = new URL(play.href);
    link.searchParams.set('referrer', new URLSearchParams(utm).toString());
    play.href = link;
  }
  if (first && !from.has('escolher')) location.replace(first.href);
}

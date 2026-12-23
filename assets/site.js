// Melhorias opcionais: sem este arquivo, o site continua completo.
document.documentElement.classList.add('js');

// Filtro do catálogo
const chips = document.querySelectorAll('.chip');
chips.forEach((chip) => chip.addEventListener('click', () => {
  chips.forEach((c) => c.setAttribute('aria-pressed', c === chip));
  document.querySelectorAll('.tile').forEach((t) => {
    t.hidden = Boolean(chip.dataset.f) && t.dataset.t !== chip.dataset.f;
  });
}));
document.querySelector('.filters')?.removeAttribute('hidden');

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

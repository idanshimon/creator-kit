(() => {
  const desk = document.querySelector('.glass-desk');
  const links = [...desk.querySelectorAll('[data-topic]')];
  const cards = [...document.querySelectorAll('.story-card')];
  const keys = links.filter(a => a.matches('.desk-key'));
  let armed = null, selected = null;
  const output = desk.querySelector('output');
  const keyFor = slug => keys.find(k => k.dataset.topic === slug);
  const label = slug => keyFor(slug)?.innerText.replace(/^L\d+\s*/, '') || 'All';
  const update = () => {
    for (const a of links) {
      const ready = a.dataset.topic === armed;
      a.classList.toggle('armed', ready);
      if (a.matches('.glass')) a.style.zIndex = ready ? 9 : 4 - Number(a.style.getPropertyValue('--i'));
      else a.setAttribute('aria-current', String(a.dataset.topic === selected));
    }
    output.textContent = armed ? `${label(armed)} · Press again` : `${label(selected)} · ${cards.filter(c => !c.hidden).length}`;
  };
  function light(slug) { links.forEach(a => a.classList.toggle('lit', a.dataset.topic === slug)); }
  function select(slug) {
    selected = slug; armed = null;
    cards.forEach(card => { card.hidden = !!slug && !card.dataset.desks.split(' ').includes(slug); });
    update();
  }
  for (const a of links) {
    a.addEventListener('pointermove', e => { if (e.pointerType !== 'touch') light(a.dataset.topic); });
    a.addEventListener('focus', () => light(a.dataset.topic));
    a.addEventListener('click', e => {
      if(e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return;
      e.preventDefault();
      const slug = a.dataset.topic;
      if (armed === slug) { select(slug); return; }
      armed = slug; update();
    });
  }
  for (const stage of desk.querySelectorAll('.stack-stage')) stage.addEventListener('pointerleave', () => light(null));
  desk.addEventListener('pointerleave', () => light(null));
  desk.addEventListener('keydown', e => { if (e.key === 'Escape') { armed = null; update(); } });
  desk.addEventListener('focusout', e => { if (!desk.contains(e.relatedTarget)) light(null); });
  desk.querySelector('.all-desks').onclick = () => { select(null); light(null); };
  desk.querySelector('.separate').onclick = e => {
    const spread = desk.classList.toggle('spread');
    e.target.setAttribute('aria-pressed', String(spread));
    e.target.textContent = spread ? 'Collapse layers' : 'Separate layers';
  };
  desk.querySelector('footer').hidden = false;
})();

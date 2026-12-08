(() => {
  const desk = document.querySelector('.glass-desk');
  const links = [...desk.querySelectorAll('[data-topic]')];
  const cards = [...document.querySelectorAll('.story-card')];
  const keys = links.filter(a => a.matches('.desk-key'));
  const light = slug => links.forEach(a => a.classList.toggle('lit', a.dataset.topic === slug));
  function select(key) {
    const slug = key?.dataset.topic;
    cards.forEach(card => { card.hidden = !!slug && !card.dataset.desks.split(' ').includes(slug); });
    keys.forEach(a => a.setAttribute('aria-current', String(a === key)));
    desk.querySelector('output').textContent = `${key?.innerText.replace(/^L\d+\s*/, '') || 'All'} · ${cards.filter(c => !c.hidden).length}`;
  }
  for (const a of links) {
    a.addEventListener('pointerenter', () => light(a.dataset.topic));
    a.addEventListener('focus', () => light(a.dataset.topic));
    a.addEventListener('click', e => {
      if(e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return;
      e.preventDefault(); select(keys.find(k => k.dataset.topic === a.dataset.topic));
    });
  }
  desk.addEventListener('pointerleave', () => light(null));
  desk.addEventListener('focusout', e => { if (!desk.contains(e.relatedTarget)) light(null); });
  desk.querySelector('.all-desks').onclick = () => { select(null); light(null); };
  desk.querySelector('.separate').onclick = e => {
    const spread = desk.classList.toggle('spread');
    e.target.setAttribute('aria-pressed', String(spread));
    e.target.textContent = spread ? 'Collapse layers' : 'Separate layers';
  };
  desk.querySelector('footer').hidden = false;
})();

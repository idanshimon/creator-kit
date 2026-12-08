(() => {
  const desk = document.querySelector('.glass-desk');
  const links = [...desk.querySelectorAll('[data-topic]')];
  const cards = [...document.querySelectorAll('.story-card')];
  const keys = links.filter(a => a.matches('.desk-key'));
  let inspected;
  function light(slug) {
    if (slug === inspected) return;
    inspected = slug;
    links.forEach(a => a.classList.toggle('lit', a.dataset.topic === slug));
    for (const stage of desk.querySelectorAll('.stack-stage')) {
      const plates = [...stage.children], front = plates.find(p => p.dataset.topic === slug);
      const box = stage.getBoundingClientRect();
      const face = front?.getBoundingClientRect();
      // Freeze the picked plate at its *current* painted position, even mid-transition.
      const center = face && face.top + face.height / 2 - box.top;
      let rank = 0;
      for (const plate of plates) {
        plate.classList.toggle('pinned', plate === front);
        if (!front) { plate.style.removeProperty('--slot'); plate.style.zIndex = 4 - plates.indexOf(plate); continue; }
        const n = plate === front ? 0 : ++rank;
        const gap = Math.max(2, Math.min(20, (box.height - face.height/2 - center) / Math.max(1,plates.length-1)));
        plate.style.setProperty('--slot', `${center + n * gap}px`);
        plate.style.zIndex = 8 - n;
      }
    }
  }
  function select(key) {
    const slug = key?.dataset.topic;
    cards.forEach(card => { card.hidden = !!slug && !card.dataset.desks.split(' ').includes(slug); });
    keys.forEach(a => a.setAttribute('aria-current', String(a === key)));
    desk.querySelector('output').textContent = `${key?.innerText.replace(/^L\d+\s*/, '') || 'All'} · ${cards.filter(c => !c.hidden).length}`;
  }
  for (const a of links) {
    a.addEventListener('pointermove', e => { if (e.pointerType !== 'touch') light(a.dataset.topic); });
    a.addEventListener('focus', () => light(a.dataset.topic));
    a.addEventListener('click', e => {
      if(e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return;
      e.preventDefault(); select(keys.find(k => k.dataset.topic === a.dataset.topic));
    });
  }
  for (const stage of desk.querySelectorAll('.stack-stage')) stage.addEventListener('pointerleave', () => light(null));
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

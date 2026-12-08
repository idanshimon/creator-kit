(() => {
  const desk = document.querySelector('.glass-desk');
  const links = [...desk.querySelectorAll('[data-topic]')];
  const cards = [...document.querySelectorAll('.story-card')];
  const keys = links.filter(a => a.matches('.desk-key'));
  // Optical projection is paint, not a second hit target. Each face can ease out
  // from its current opacity when the pointer changes direction mid-transition.
  const lenses = new Map();
  for (const stage of desk.querySelectorAll('.stack-stage')) {
    const film = document.createElement('div'); film.className = 'lens-plane';
    for (const anchor of stage.querySelectorAll('a.glass')) {
      const lens = document.createElement('span'); lens.className = 'glass lens';
      lens.style.setProperty('--i', anchor.style.getPropertyValue('--i'));
      lens.append(...Array.from(anchor.children, child => child.cloneNode(true))); film.append(lens);
      lenses.set(anchor.dataset.topic, lens);
    }
    stage.append(film);
  }
  let armed = null, selected = null, hovered = null;
  function project() {
    for(const [slug,lens] of lenses) {
      lens.classList.toggle('lit', slug === (hovered || armed));
      lens.classList.toggle('latched', slug === armed);
    }
  }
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
    project();
    output.textContent = armed ? `${label(armed)} · Press again` : `${label(selected)} · ${cards.filter(c => !c.hidden).length}`;
  };
  function light(slug) {
    if (slug === hovered) return; hovered = slug;
    links.forEach(a => a.classList.toggle('lit', a.dataset.topic === slug)); project();
  }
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
  const pads=[];
  function toggleStack() {
    const expanded=desk.classList.toggle('spread');
    for (const pad of pads) pad.setAttribute('aria-pressed',String(expanded));
  }
  for(const stage of desk.querySelectorAll('.stack-stage')) {
    stage.removeAttribute('aria-hidden');
    stage.querySelector('.lens-plane').setAttribute('aria-hidden','true');
    const pad=document.createElement('button'); pad.type='button'; pad.className='stack-background';
    pad.setAttribute('aria-label','Separate or collapse glass layers'); pad.setAttribute('aria-pressed','false');
    pad.title='Double-click the background to separate or collapse layers';
    pads.push(pad); stage.append(pad);
    let last=null, touchAt=-Infinity;
    pad.addEventListener('click',e=>{
      if(e.detail===0){toggleStack();return;} // Keyboard or assistive technology
      if(e.pointerType!=='touch')return;
      touchAt=e.timeStamp;
      if(last && touchAt-last.t<430 && Math.hypot(last.x-e.clientX,last.y-e.clientY)<24){last=null;toggleStack();}
      else last={t:touchAt,x:e.clientX,y:e.clientY};
    });
    pad.addEventListener('dblclick',e=>{if(e.timeStamp-touchAt>600)toggleStack();});
  }
  desk.querySelector('footer').hidden = false;
})();

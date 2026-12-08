// No network, timers, or HTML interpolation. Never announce intermediate roulette states.
for (const panel of document.querySelectorAll('.finding')) {
  const items = Array.from(panel.querySelectorAll('template'));
  if (!items.length) continue;
  const button = panel.querySelector('button'), result = panel.querySelector('.finding-result');
  let bag = [], last;
  button.addEventListener('click', () => {
    if (!bag.length) {
      bag = [...items];
      for (let i=bag.length-1;i>0;i--) {
        const j=Math.floor(Math.random()*(i+1)); [bag[i],bag[j]]=[bag[j],bag[i]];
      }
      if (bag.length>1 && bag.at(-1)===last) [bag[0],bag[bag.length-1]]=[bag[bag.length-1],bag[0]];
    }
    last=bag.pop(); result.replaceChildren(last.content.cloneNode(true));
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
      const icon=button.querySelector('svg');
      const transform = getComputedStyle(icon).transform;
      const m = transform === 'none' ? new DOMMatrix() : new DOMMatrix(transform);
      const angle=Math.atan2(m.b,m.a)*180/Math.PI;
      for(const el of [icon,result]) for(const anim of el.getAnimations()) anim.cancel();
      icon.animate([{transform:`rotate(${angle}deg)`},{transform:`rotate(${360+(angle>0?360:0)}deg)`}],{duration:680,easing:'cubic-bezier(.36,0,.18,1)'});
      result.animate([{boxShadow:'0 0 0 2px #38e2d8, 0 0 18px #38e2d87a'},{boxShadow:'none'}],650);
    }
  });
  panel.hidden=false;
}

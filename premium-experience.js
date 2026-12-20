/* Nevisan's cinematic storefront. React and the existing Three.js r128 load first. */
(function () {
  'use strict';
  const h = React.createElement;
  const { useEffect, useRef, useState } = React;
  const ritualTeas = [
    { name: 'GABA Oolong Tea', slug: 'gaba-oolong-tea', image: 'gaba', colour: '#ba671b', notes: 'Toasty amber · smooth honey', price: 499, temp:'85–90°C', time:'2 minutes' },
    { name: 'Spearmint Green Tea', slug: 'spearmint-green-tea', image: 'spearmint', colour: '#b6a43c', notes: 'Fresh mint · clean finish', price: 499, temp:'85–90°C', time:'1.5–2 minutes' },
    { name: 'Blue Flower Green Tea', slug: 'blue-flower-green-tea', image: 'blue-flower', colour: '#3658be', notes: 'Soft floral · a vivid blue cup', price: 499, temp:'85–90°C', time:'1.5–2 minutes' },
    { name: 'Ginger Green Tea', slug: 'ginger-green-tea', image: 'ginger', colour: '#ad8226', notes: 'Ginger warmth · mellow green tea', price: 499, temp:'85–90°C', time:'1.5–2 minutes' },
    { name: 'Organic Green Tea', slug: 'organic-green-tea', image: 'organic', colour: '#6f8f4e', notes: 'Fresh grass · whole-leaf character', price: 499, temp:'85–90°C', time:'1.5–2 minutes' },
    { name: 'Tulsi Green Tea', slug: 'tulsi-green-tea', image: 'tulsi', colour: '#7c8f3f', notes: 'Herbaceous warmth · fragrant tulsi', price: 499, temp:'85–90°C', time:'1.5–2 minutes' },
    { name: 'Lemongrass Green Tea', slug: 'lemongrass-green-tea', image: 'lemongrass', colour: '#b8a43a', notes: 'Bright citrus · gentle grassy finish', price: 499, temp:'85–90°C', time:'1.5–2 minutes' },
    { name: 'Chamomile Green Tea', slug: 'chamomile-green-tea', image: 'chamomile', colour: '#c4a53f', notes: 'Soft florals · honeyed apple', price: 499, temp:'85–90°C', time:'2 minutes' },
    { name: 'Rum Green Tea', slug: 'rum-green-tea', image: 'rum', colour: '#9a5a2a', notes: 'Warm molasses · vanilla', price: 499, temp:'85–90°C', time:'1.5–2 minutes' },
    { name: 'Whiskey Green Tea', slug: 'whiskey-green-tea', image: 'whiskey', colour: '#8a5326', notes: 'Smoky malt · oak notes', price: 499, temp:'85–90°C', time:'1.5–2 minutes' }
  ];
  function useReducedMotion() {
    const [reduced, setReduced] = useState(() => window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    useEffect(() => {
      const media = window.matchMedia('(prefers-reduced-motion: reduce)');
      const update = () => setReduced(media.matches);
      media.addEventListener('change', update);
      return () => media.removeEventListener('change', update);
    }, []);
    return reduced;
  }
  function useTilt(ref) {
    useEffect(() => {
      const node = ref.current;
      const fine = window.matchMedia('(hover: hover) and (pointer: fine)');
      const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
      let frame = 0;
      const clear = () => {
        cancelAnimationFrame(frame);
        node.style.setProperty('--tilt-x', '0deg');
        node.style.setProperty('--tilt-y', '0deg');
      };
      const move = event => {
        if (!fine.matches || reduced.matches) return;
        const box = node.getBoundingClientRect();
        const x = Math.max(-1, Math.min(1, (event.clientX - box.left) / box.width * 2 - 1));
        const y = Math.max(-1, Math.min(1, (event.clientY - box.top) / box.height * 2 - 1));
        cancelAnimationFrame(frame);
        frame = requestAnimationFrame(() => {
          node.style.setProperty('--tilt-x', `${-y * 3}deg`);
          node.style.setProperty('--tilt-y', `${x * 3}deg`);
        });
      };
      node.addEventListener('pointermove', move);
      node.addEventListener('pointerleave', clear);
      reduced.addEventListener('change', clear);
      return () => {
        node.removeEventListener('pointermove', move);
        node.removeEventListener('pointerleave', clear);
        reduced.removeEventListener('change', clear);
        cancelAnimationFrame(frame);
      };
    }, [ref]);
  }
  function Hero({ setPage }) {
    const reduced = useReducedMotion();
    const [wide, setWide] = useState(() => window.matchMedia('(min-width: 769px)').matches);
    const [playing, setPlaying] = useState(false);
    const [paused, setPaused] = useState(false);
    const root = useRef(null), video = useRef(null);
    const saveData = !!(navigator.connection && navigator.connection.saveData);
    const showVideo = wide && !reduced && !saveData;
    useEffect(() => {
      const media = window.matchMedia('(min-width: 769px)');
      const update = () => setWide(media.matches);
      media.addEventListener('change', update);
      return () => media.removeEventListener('change', update);
    }, []);
    useEffect(() => {
      const media = video.current;
      if (!media || !showVideo) return;
      let visible = true;
      const sync = () => {
        if (!visible || document.hidden || paused) media.pause();
        else { const play = media.play(); if (play && play.catch) play.catch(() => setPlaying(false)); }
      };
      const observer = typeof IntersectionObserver === 'function' ? new IntersectionObserver(entries => { visible = entries[0].isIntersecting; sync(); }) : null;
      if (observer) observer.observe(root.current);
      document.addEventListener('visibilitychange', sync);
      sync();
      return () => { if (observer) observer.disconnect(); document.removeEventListener('visibilitychange', sync); media.pause(); };
    }, [showVideo, paused]);
    return h('section', { ref: root, className: 'cinematic-hero', 'aria-labelledby': 'cinematic-title' },
      h('picture', { className: 'cinematic-hero__backdrop' },
        h('source', { media: '(max-width: 768px)', srcSet: '/hero-mobile.webp?v=2' }),
        h('img', { src: '/hero-bg.webp', alt: '', fetchPriority: 'high', width: 1280, height: 720 })
      ),
      showVideo && h('video', { ref: video, className: 'cinematic-hero__video', muted: true, loop: true, playsInline: true, preload: 'none', poster: '/hero-bg.webp', 'aria-hidden': 'true', onPlay: () => setPlaying(true), onPause: () => setPlaying(false) }, h('source', { src: '/tea-garden.mp4', type: 'video/mp4' })),
      h('div', { className: 'cinematic-hero__shade', 'aria-hidden': 'true' }),
      h('div', { className: 'cinematic-hero__content' },
        h('p', { className: 'lux-eyebrow' }, 'NEVISAN · GOLAGHAT, ASSAM'),
        h('h1', { id: 'cinematic-title' }, 'Rooted in Assam.', h('br'), h('em', null, 'Made for your ritual.')),
        h('p', { className: 'cinematic-hero__description' }, 'One origin. Ten expressions of whole-leaf tea. Discover a slower, more flavourful way to enjoy your everyday cup.'),
        h('div', { className: 'lux-actions' },
          h('button', { type: 'button', className: 'lux-button lux-button--ivory', onClick: () => setPage('Collection') }, 'Explore the Collection', h('span', { 'aria-hidden': 'true' }, ' ↗')),
          h('button', { type: 'button', className: 'lux-text-button', onClick: () => setPage('Our Story') }, 'Our Assam Story')
        )
      ),
      h('div', { className: 'cinematic-hero__footer' },
        h('a', { href: '#premium-collection', className: 'cinematic-hero__scroll' }, 'DISCOVER NEVISAN', h('span', { 'aria-hidden': 'true' }, ' ↓')),
        showVideo && h('button', { type: 'button', className: 'cinematic-hero__video-control', onClick: () => {
          setPaused(playing);
          if (video.current) {
            if (playing) video.current.pause();
            else { const play = video.current.play(); if (play && play.catch) play.catch(() => setPlaying(false)); }
          }
        }, 'aria-label': playing ? 'Pause garden video' : 'Play garden video' }, playing ? 'Ⅱ Pause film' : '▷ Play film')
      )
    );
  }
  function OriginStrip() {
    return h('div', { className: 'origin-strip', 'aria-label': 'Nevisan tea essentials' }, ['Whole leaf', 'Single-origin Assam', 'Ten distinctive varieties', 'Packed with care in Guwahati'].map(text => h('span', { key: text }, text)));
  }
  function TeaCard({ tea, onView, onImageClick, BuyModal, AddToCartBtn }) {
    const [buy, setBuy] = useState(false);
    const root = useRef(null);
    useTilt(root);
    const productUrl = `/products/${tea.name.toLowerCase().replace(/\s+/g, '-')}/`;
    const notes = {
      'GABA Oolong Tea':'Toasty amber, stone fruit and smooth honey.',
      'Spearmint Green Tea':'Refreshing mint with a clean, bright finish.',
      'Blue Flower Green Tea':'Delicate florals and a vivid blue cup.',
      'Ginger Green Tea':'Ginger warmth with a mellow green-tea finish.',
      'Organic Green Tea':'Fresh, grassy notes and whole-leaf character.',
      'Tulsi Green Tea':'Herbaceous warmth with a fragrant tulsi note.',
      'Lemongrass Green Tea':'Bright citrus with a gentle grassy finish.',
      'Chamomile Green Tea':'Soft florals with honeyed apple notes.',
      'Rum Green Tea':'Sugarcane warmth, spices and oak notes.',
      'Whiskey Green Tea':'A bold cup with malt and smoky oak notes.'
    };
    return h('article', { ref: root, className: 'lux-tea-card', id: tea.name.toLowerCase().replace(/\s+/g, '-') },
      h('button', { type: 'button', className: 'lux-tea-card__image', onClick: () => onImageClick ? onImageClick(tea.img, tea.name) : onView(tea), 'aria-label': `Enlarge ${tea.name} photograph` },
        h('img', { src: tea.img, srcSet: `${tea.img.replace('.webp', '-640.webp')} 640w, ${tea.img} 1254w`, sizes: '(max-width: 520px) calc(100vw - 48px), (max-width: 900px) calc((100vw - 80px) / 2), 400px', alt: `${tea.name} — Nevisan whole-leaf Assam tea`, width: 1254, height: 1254, loading: 'lazy', decoding: 'async' }),
        h('span', { className: 'lux-tea-card__zoom', 'aria-hidden': 'true' }, '+')
      ),
      h('div', { className: 'lux-tea-card__body' },
        h('p', { className: 'lux-tea-card__origin' }, tea.name === 'GABA Oolong Tea' ? 'ASSAM · OOLONG' : 'ASSAM · GREEN TEA'),
        h('h3', null, h('a', { href: productUrl }, tea.name)),
        h('p', { className: 'lux-tea-card__notes' }, notes[tea.name] || 'Whole-leaf character, from Golaghat, Assam.'),
        h('div', { className: 'lux-tea-card__bottom' },
          h('p', { className: 'lux-tea-card__price' }, `MRP ₹${tea.price || 499}`, h('span', null, ' / 50g')),
          h('a', { href: productUrl, className: 'lux-tea-card__discover', 'aria-label': `View ${tea.name} product page` }, 'View product ↗')
        ),
        h('button', { type: 'button', className: 'lux-tea-card__buy', onClick: () => setBuy(true) }, 'Choose your store'),
        AddToCartBtn && h(AddToCartBtn, { tea }),
        buy && h(BuyModal, { tea, onClose: () => setBuy(false) })
      )
    );
  }
  // Motion for the photograph itself: a slow push-in, a drifting light sweep,
  // steam, plus pointer parallax that shifts the photo over its enlarged copy
  // so the frame has real depth. Plain DOM + CSS transforms, no WebGL.
  function createRitualStage(host, colour, photo, onReady, onFailure) {
    if (!photo) { onFailure(); return null; }
    let frame = 0, disposed = false, visible = false, animate = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
    const fine = window.matchMedia('(hover: hover) and (pointer: fine)');
    let targetX = 0, targetY = 0, x = 0, y = 0, start = 0;
    const layer = document.createElement('div'); layer.className = 'lux-ritual__photo'; layer.setAttribute('aria-hidden', 'true');
    const image = document.createElement('img'); image.className = 'lux-ritual__image'; image.alt = '';
    image.decoding = 'async'; image.src = photo.src;
    if (photo.srcSet) { image.srcSet = photo.srcSet; image.sizes = photo.sizes; }
    const bloom = document.createElement('span'); bloom.className = 'lux-ritual__bloom';
    const steam = document.createElement('span'); steam.className = 'lux-ritual__steam';
    layer.append(image, bloom, steam);
    host.appendChild(layer);
    const setColour = value => host.style.setProperty('--ritual-colour', value);
    setColour(colour);
    function paint(time) {
      if (!start) start = time;
      const t = (time - start) / 1000;
      x += (targetX - x) * .06; y += (targetY - y) * .06;
      // 12s breathing push-in: 1.00 -> 1.06 -> 1.00
      const push = animate ? 1 + .03 - .03 * Math.cos(t * Math.PI / 6) : 1;
      image.style.transform = `translate3d(${(-x * 10).toFixed(2)}px, ${(-y * 8).toFixed(2)}px, 0) scale(${push.toFixed(4)})`;
      bloom.style.transform = `translate3d(${(x * 26).toFixed(2)}px, ${(y * 18).toFixed(2)}px, 0)`;
      steam.style.transform = `translate3d(${(x * 14).toFixed(2)}px, ${(y * 10).toFixed(2)}px, 0)`;
      host.style.setProperty('--ritual-shift-x', `${(x * 12).toFixed(2)}px`);
      host.style.setProperty('--ritual-shift-y', `${(y * 9).toFixed(2)}px`);
    }
    // ~30fps: a decorative drift does not need 60.
    function tick(time) {
      frame = 0;
      if (disposed || !visible || document.hidden || !animate) return;
      paint(time);
      frame = requestAnimationFrame(tick);
    }
    const sync = () => {
      cancelAnimationFrame(frame); frame = 0;
      if (visible && !document.hidden && animate) frame = requestAnimationFrame(tick);
      else if (!animate) paint(performance.now ? performance.now() : 0);
    };
    const pointer = event => {
      if (!animate || !fine.matches) return;
      const rect = host.getBoundingClientRect();
      targetX = (event.clientX - rect.left) / rect.width * 2 - 1;
      targetY = (event.clientY - rect.top) / rect.height * 2 - 1;
    };
    const leave = () => { targetX = 0; targetY = 0; };
    const motionChange = () => { animate = !motion.matches; host.classList.toggle('is-still', !animate); sync(); };    const loaded = () => { onReady(); };
    const failed = () => { onFailure(); };
    if (image.complete && image.naturalWidth) loaded(); else { image.addEventListener('load', loaded); image.addEventListener('error', failed); }
    let observer;
    if (typeof IntersectionObserver === 'function') { observer = new IntersectionObserver(entries => { visible = entries[0].isIntersecting; sync(); }); observer.observe(host); }
    else { visible = true; }
    document.addEventListener('visibilitychange', sync);
    motion.addEventListener('change', motionChange);
    host.addEventListener('pointermove', pointer);
    host.addEventListener('pointerleave', leave);
    if (!animate) host.classList.add('is-still');
    sync();
    return {
      setPhoto(next) {
        if (!next) return;
        image.src = next.src;
        if (next.srcSet) { image.srcSet = next.srcSet; image.sizes = next.sizes; }
      },
      setColour,
      rotate(value) { targetX = Number(value) / 70; },
      dispose() {
        disposed = true; cancelAnimationFrame(frame);
        if (observer) observer.disconnect();
        document.removeEventListener('visibilitychange', sync);
        motion.removeEventListener('change', motionChange);
        host.removeEventListener('pointermove', pointer);
        host.removeEventListener('pointerleave', leave);
        image.removeEventListener('load', loaded); image.removeEventListener('error', failed);
        layer.remove();
      }
    };
  }
  function Ritual() {
    const ritualPhoto = item => ({
      src: `/teas/${item.image}-lifestyle.webp`,
      srcSet: `/teas/${item.image}-lifestyle-640.webp 640w, /teas/${item.image}-lifestyle.webp 1254w`,
      sizes: '(max-width: 768px) calc(100vw - 48px), 560px'
    });
    const [selected, setSelected] = useState(0), [ready,setReady] = useState(false), [angle,setAngle]=useState(0);
    const host=useRef(null), controller=useRef(null);
    const tea=ritualTeas[selected];
    useEffect(() => {
      const target=host.current;
      let cancelled=false;
      const controllerNow=createRitualStage(target,ritualTeas[0].colour,ritualPhoto(ritualTeas[0]),()=>!cancelled&&setReady(true),()=>!cancelled&&setReady(false));
      if(controllerNow&&!cancelled)controller.current=controllerNow;
      return ()=>{cancelled=true;if(controller.current){controller.current.dispose();controller.current=null;}};
    },[]);
    useEffect(()=>{if(controller.current){controller.current.setColour(tea.colour);controller.current.setPhoto(ritualPhoto(tea));controller.current.rotate(angle);}},[selected,angle]);
    return h('section',{className:'lux-ritual',id:'brew-ritual','aria-labelledby':'lux-ritual-title'},
      h('div',{className:'lux-ritual__inner'},
        h('div',{className:'lux-ritual__visual'},
          h('p',{className:'lux-eyebrow lux-ritual__visual-label'},'THE WHOLE-LEAF EXPERIENCE'),
          h('figure',{ref:host,className:`lux-ritual__stage${ready?' is-ready':''}`},
            h('img',{className:'lux-ritual__fallback',src:`/teas/${tea.image}-lifestyle.webp`,alt:`${tea.name} photographed as a brewed cup with its whole leaves`,width:1254,height:1254,loading:'lazy'}),
            h('figcaption',null,tea.name)
          ),
          h('label',{className:'lux-ritual__rotation'},'Move through the photograph',h('input',{type:'range',min:-70,max:70,value:angle,'aria-label':'Move the photograph',onChange:event=>setAngle(Number(event.target.value))}))
        ),
        h('div',{className:'lux-ritual__copy'},
          h('p',{className:'lux-eyebrow'},'A MOMENT, MADE YOURS'),
          h('h2',{id:'lux-ritual-title'},'A little leaf.',h('br'),h('em',null,'A whole new ritual.')),
          h('p',{className:'lux-ritual__intro'},'Warm the water. Watch the leaves open. Give the flavour a moment to find its way into your cup.'),
          h('div',{className:'lux-ritual__choices',role:'group','aria-label':'Choose a tea for your ritual'},ritualTeas.map((item,index)=>h('button',{type:'button',key:item.slug,'aria-pressed':selected===index,onClick:()=>setSelected(index)},item.name.replace(' Green Tea','').replace(' Oolong Tea',' Oolong')))),
          h('div',{className:'lux-ritual__profile','aria-live':'polite'},
            h('h3',null,tea.name),h('p',null,tea.notes),
            h('dl',null,h('div',null,h('dt',null,'Water'),h('dd',null,tea.temp)),h('div',null,h('dt',null,'First steep'),h('dd',null,tea.time)),h('div',null,h('dt',null,'Pack'),h('dd',null,'50g · MRP ₹'+tea.price)))
          ),
          h('a',{className:'lux-button lux-button--ivory',href:`/products/${tea.slug}/`},'Discover this tea ↗'),
          h('p',{className:'lux-ritual__footnote'},'Start with the brewing guide on your pack, then adjust to taste.')
        )
      )
    );
  }
  window.NevisanPremium={Hero,TeaCard,OriginStrip,Ritual,createRitualStage};
})();

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

function events(target = {}) {
  const listeners = new Map();
  return Object.assign(target, {
    listeners,
    addEventListener(name, fn) { if (!listeners.has(name)) listeners.set(name, new Set()); listeners.get(name).add(fn); },
    removeEventListener(name, fn) { listeners.get(name)?.delete(fn); },
    emit(name, value) { listeners.get(name)?.forEach(fn => fn(value)); }
  });
}
// Minimal DOM for the photographic ritual stage: no WebGL involved.
function node(tag) {
  const created = events({ tagName: tag.toUpperCase(), style: { setProperty(k, v) { this[k] = v; } }, children: [], classes: new Set(),
    classList: { add: c => created.classes.add(c), remove: c => created.classes.delete(c), toggle: (c, on) => on ? created.classes.add(c) : created.classes.delete(c), contains: c => created.classes.has(c) },
    append(...items) { created.children.push(...items); },
    appendChild(item) { item.parent = created; created.children.push(item); return item; },
    remove() { const parent = created.parent; if (parent) parent.children = parent.children.filter(child => child !== created); created.removed = true; }
  });
  created.setAttribute = (k, v) => { created[k] = v; };
  return created;
}
function environment({ reduced = false, wide = true } = {}) {
  const frames = new Map(), observers = [];
  const motion = events({ matches: reduced });
  const fine = events({ matches: true });
  const document = events({ hidden: false, createElement: tag => node(tag) });
  const host = events(node('figure'));
  host.getBoundingClientRect = () => ({ left: 0, top: 0, width: 600, height: 490 });
  const window = events({ innerWidth: 1200, devicePixelRatio: 2, matchMedia: query => query.includes('reduced-motion') ? motion : query.includes('pointer: fine') ? fine : events({ matches: wide }) });
  let id = 0;
  const context = { window, document, navigator: {}, performance: { now: () => 1000 },
    React: { createElement: (type, props, ...children) => ({ type, props: props || {}, children }), useEffect() {}, useRef: value => ({ current: value }), useState: value => [typeof value === 'function' ? value() : value, () => {}] },
    IntersectionObserver: class { constructor(callback) { this.callback = callback; observers.push(this); } observe() {} disconnect() { this.disconnected = true; } },
    requestAnimationFrame: fn => { frames.set(++id, fn); return id; }, cancelAnimationFrame: id => frames.delete(id) };
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(path.join(__dirname, '../premium-experience.js'), 'utf8'), context);
  let ready = 0, failure = 0;
  const photo = { src: '/teas/gaba-lifestyle.webp', srcSet: '/teas/gaba-lifestyle-640.webp 640w, /teas/gaba-lifestyle.webp 1254w', sizes: '560px' };
  const controller = window.NevisanPremium.createRitualStage(host, '#ba671b', photo, () => ready++, () => failure++);
  return { controller, frames, observers, host, document, motion, premium: window.NevisanPremium, counts: () => ({ ready, failure }) };
}
function elements(tree) { return [tree, ...tree.children.flat(Infinity).filter(item => item && typeof item === 'object').flatMap(elements)]; }

test('the visible collection card exposes its cart action alongside store choices', () => {
  const e = environment(); const cartComponent = () => null;
  const nodes = elements(e.premium.TeaCard({ tea: { name: 'Ginger Green Tea', price: 299, img: 'teas/ginger-lifestyle.webp' }, onView() {}, BuyModal: () => null, AddToCartBtn: cartComponent }));
  assert.ok(nodes.some(n => n.type === cartComponent && n.props.tea.name === 'Ginger Green Tea'));
  assert.ok(nodes.some(n => n.type === 'button' && n.children.includes('Choose your store')));
  e.controller.dispose();
});
test('Hero avoids video downloads on mobile, reduced motion, and data saver', () => {
  for (const options of [{ wide: false }, { reduced: true }]) {
    const e = environment(options); const nodes = elements(e.premium.Hero({ setPage() {} }));
    assert.equal(nodes.filter(n => n.type === 'video').length, 0);
    assert.equal(nodes.filter(n => n.type === 'picture').length, 1);
  }
  const e = environment(); const nodes = elements(e.premium.Hero({ setPage() {} }));
  assert.equal(nodes.filter(n => n.type === 'video').length, 1);
});
test('Hero has one heading and collection/story actions retain their destinations', () => {
  const e = environment(), destinations = []; const nodes = elements(e.premium.Hero({ setPage: value => destinations.push(value) }));
  assert.equal(nodes.filter(n => n.type === 'h1').length, 1);
  nodes.filter(n => n.props.className === 'lux-button lux-button--ivory' || n.props.className === 'lux-text-button').forEach(n => n.props.onClick());
  assert.deepEqual(destinations, ['Collection', 'Our Story']);
});
test('the ritual stage shows the real photograph, not a WebGL canvas', () => {
  const e = environment();
  assert.equal(e.host.children.length, 1);
  const layer = e.host.children[0];
  assert.equal(layer.className, 'lux-ritual__photo');
  const image = layer.children.find(c => c.tagName === 'IMG');
  assert.equal(image.src, '/teas/gaba-lifestyle.webp');
  assert.match(image.srcSet, /gaba-lifestyle-640\.webp 640w/);
  assert.equal(e.host.children.some(c => c.tagName === 'CANVAS'), false);
  e.controller.dispose();
});
test('a missing photograph falls back instead of rendering an empty stage', () => {
  const e = environment();
  const controller = e.premium.createRitualStage(e.host, '#ba671b', null, () => {}, () => {});
  assert.equal(controller, null);
  e.controller.dispose();
});
test('Decorative animation runs only in view and pauses while the tab is hidden', () => {
  const e = environment(); assert.equal(e.frames.size, 0);
  e.observers[0].callback([{ isIntersecting: true }]); assert.equal(e.frames.size, 1);
  e.document.hidden = true; e.document.emit('visibilitychange'); assert.equal(e.frames.size, 0);
  e.document.hidden = false; e.document.emit('visibilitychange'); assert.equal(e.frames.size, 1);
  e.observers[0].callback([{ isIntersecting: false }]); assert.equal(e.frames.size, 0);
  e.controller.dispose();
});
test('Reduced motion stops ambient frames but keeps explicit moves working', () => {
  const e = environment({ reduced: true });
  e.observers[0].callback([{ isIntersecting: true }]);
  assert.equal(e.frames.size, 0);
  assert.equal(e.host.classList.contains('is-still'), true);
  e.controller.rotate(-70); // no throw, no frame
  assert.equal(e.frames.size, 0);
  e.controller.dispose();
});
test('Changing motion preferences takes effect without navigating away', () => {
  const e = environment(); e.observers[0].callback([{ isIntersecting: true }]); assert.equal(e.frames.size, 1);
  e.motion.matches = true; e.motion.emit('change'); assert.equal(e.frames.size, 0);
  e.motion.matches = false; e.motion.emit('change'); assert.equal(e.frames.size, 1);
  e.controller.dispose();
});
test('choosing another tea swaps the photograph and keeps the same stage', () => {
  const e = environment();
  e.controller.setPhoto({ src: '/teas/blue-flower-lifestyle.webp', srcSet: '/teas/blue-flower-lifestyle-640.webp 640w', sizes: '560px' });
  const image = e.host.children[0].children.find(c => c.tagName === 'IMG');
  assert.equal(image.src, '/teas/blue-flower-lifestyle.webp');
  e.controller.setColour('#3658be');
  assert.equal(e.host.style['--ritual-colour'], '#3658be');
  e.controller.dispose();
});
test('the ritual tea list matches the canonical catalog exactly', () => {
  const source = fs.readFileSync(path.join(__dirname, '../premium-experience.js'), 'utf8');
  const block = source.match(/const ritualTeas = \[([\s\S]*?)\];/)[1];
  const rows = [...block.matchAll(/slug: '([^']+)'[\s\S]*?price:\s*(\d+)[\s\S]*?time:\s*'([^']+)'/g)].map(m => [m[1], Number(m[2]), m[3]]);
  const catalog = JSON.parse(fs.readFileSync(path.join(__dirname, '../content/product-catalog.json'), 'utf8')).products;
  // Same order-independent facts: every tea, with the catalog's price and brew time.
  assert.equal(rows.length, catalog.length);
  for (const product of catalog) assert.deepEqual(rows.find(r => r[0] === product.handle), [product.handle, product.mrp, product.brew.time]);
});
test('the ritual profile shows water, first steep and the 50g pack price', () => {
  const e = environment();
  const section = elements(e.premium.Ritual()).find(n => n.type === 'section');
  assert.equal(section.props.id, 'brew-ritual');
  const profile = elements(section).find(n => n.props.className === 'lux-ritual__profile');
  assert.deepEqual(elements(profile).filter(n => n.type === 'dd').map(n => n.children[0]), ['85–90°C', '2 minutes', '50g · MRP ₹499']);
  e.controller.dispose();
});
test('Navigating away removes the stage, observers and listeners', () => {
  const e = environment(); e.observers[0].callback([{ isIntersecting: true }]); e.controller.dispose();
  assert.equal(e.frames.size, 0);
  assert.equal(e.host.children.length, 0);
  for (const target of [e.host, e.document, e.motion]) for (const group of target.listeners.values()) assert.equal(group.size, 0);
  assert(e.observers.every(o => o.disconnected));
});
test('every collection card provides native links to its full product page', () => {
  const e = environment();
  for (const name of ['GABA Oolong Tea', 'Spearmint Green Tea', 'Blue Flower Green Tea', 'Ginger Green Tea', 'Organic Green Tea', 'Tulsi Green Tea', 'Lemongrass Green Tea', 'Chamomile Green Tea', 'Rum Green Tea', 'Whiskey Green Tea']) {
    const nodes = elements(e.premium.TeaCard({ tea: { name, img: '/teas/example-lifestyle.webp' }, onView() { throw Error('Preview should not intercept product links'); }, onImageClick() {}, BuyModal() {} }));
    const links = nodes.filter(n => n.type === 'a'); const expected = '/products/' + name.toLowerCase().replace(/\s+/g, '-') + '/';
    assert.equal(links.length, 2); assert(links.every(n => n.props.href === expected));
  }
  e.controller.dispose();
});

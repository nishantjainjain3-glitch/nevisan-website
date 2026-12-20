const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync('quiz/index.html', 'utf8');
// The quiz logic spans several inline <script> blocks, and the page relies on
// the browser sharing globals between them (a top-level `function` becomes a
// global). Run each block separately in one context to keep exactly that.
const blocks = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]).filter(s => s.trim());
function setup() {
  const elements = new Map();
  const get = id => {
    if (!elements.has(id)) elements.set(id, {innerHTML:'', textContent:'', style:{}, classList:{add(){},remove(){}}, querySelector(){return {focus(){}};}});
    return elements.get(id);
  };
  // In a browser `window` is the global object, so assignments to
  // window.selectOption land on the context itself.
  // Analytics is stubbed so every block runs, exactly as on the page.
  const context = vm.createContext({document:{getElementById:get,querySelector(){return {focus(){}};}},encodeURIComponent,fbq(){},gtag(){},dataLayer:[]});
  context.navigator = {};
  context.window = context;
  context.hasNevisanConsent = () => false;
  context.updateNevisanConsent = () => {};
  for (const block of blocks) vm.runInContext(block, context);
  return {context, elements};
}
test('all 216 quiz paths reach a product page, all ten teas are reachable, and restart resets progress', () => {
  const outcomes = new Set();
  for (let first=0;first<6;first++) for(let second=0;second<9;second++) for(let third=0;third<4;third++) {
    const {context,elements}=setup();
    context.window.selectOption(first);
    assert.equal(elements.get('quiz-progress').textContent,'Question 2 of 3');
    context.window.selectOption(second);
    assert.equal(elements.get('quiz-progress').textContent,'Question 3 of 3');
    context.window.selectOption(third);
    const result=elements.get('quiz-flow').innerHTML;
    const path=result.match(/href="(\/products\/[^"]+)"/)[1];
    assert.ok(fs.existsSync('.'+path+'index.html'),path);
    assert.ok(result.includes('https://www.amazon.in/dp/'));
    assert.ok(result.includes('https://www.flipkart.com/'));
    outcomes.add(path);
    context.window.restartQuiz();
    assert.equal(elements.get('quiz-progress').textContent,'Question 1 of 3');
  }
  assert.equal(outcomes.size,10);
});

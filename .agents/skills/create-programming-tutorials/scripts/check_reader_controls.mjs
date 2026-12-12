import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import vm from 'node:vm';
const html = readFileSync(new URL('../assets/reader-controls/reader-controls.html', import.meta.url), 'utf8');
const script = readFileSync(new URL('../assets/reader-controls/reader-controls.js', import.meta.url), 'utf8');
assert.match(html, /role="switch"/);
assert.ok(!/type="checkbox"[^>]* checked/.test(html), 'Pinch switch defaults off.');
const presets = [...html.match(/<select id="reader-text-size"[^>]*>([\s\S]*?)<\/select>/)[1].matchAll(/<option[^>]*value="([\d.]+)"/g)].map(m => m[1]);
function harness(saved = {}, blocked = false, caret = false) {
  const events = new Map(), frames = new Map(), classes = new Set(), writes = [];
  let scrollY = 0, nextFrame = 0;
  function node(name, data = {}) {
    return { name, ...data, addEventListener(type, fn, opts) { events.set(name + ':' + type, { fn, opts }); } };
  }
  const custom = node('custom', { value: '', hidden: true });
  const selector = node('selector', { options: [...presets.map(value => ({ value })), custom], value: '' });
  const toggle = node('toggle', { checked: false });
  const root = { dataset: { readerPreferenceKey: 'sample' }, style: {}, classList: { add: x => classes.add(x), remove: x => classes.delete(x), toggle: (x, on) => on ? classes.add(x) : classes.delete(x) } };
  const paragraph = { inside: true, getBoundingClientRect: () => ({ top: Number.parseFloat(root.style.fontSize) * 10 - scrollY, height: 200 }) };
  const textNode = { inside: true, nodeType: 3, length: 100 };
  const textRange = { startContainer: textNode, setStart() {}, setEnd() {}, getBoundingClientRect: () => ({ top: Number.parseFloat(root.style.fontSize) * 20 - scrollY, height: 20 }) };
  const main = node('main', { inside: true, contains: n => Boolean(n?.inside), getBoundingClientRect: paragraph.getBoundingClientRect });
  const panel = { hidden: true }, status = { textContent: '' };
  const ids = { main, 'reader-text-size': selector, 'reader-custom-size': custom, 'reader-pinch-text': toggle, 'reader-size-status': status };
  const win = node('window', { scrollBy: ({ top, behavior }) => { assert.equal(behavior, 'instant'); scrollY += top; } });
  vm.runInNewContext(script, {
    document: { addEventListener: (type, fn, opts) => events.set('document:' + type, { fn, opts }), getElementById: id => ids[id], documentElement: root, querySelector: selector => selector === '[data-reader-content]' ? main : panel, elementFromPoint: () => paragraph,
      ...(caret ? { caretPositionFromPoint: () => ({ offsetNode: textNode, offset: 20 }), createRange: () => textRange } : {}) },
    window: win,
    localStorage: { getItem: key => { if (blocked) throw Error('Storage denied'); return saved[key] ?? null; }, setItem: (key, value) => { if (blocked) throw Error('Storage denied'); writes.push([key, value]); } },
    requestAnimationFrame: fn => { frames.set(++nextFrame, fn); return nextFrame; }, cancelAnimationFrame: id => frames.delete(id)
  });
  function fire(target, type, touches = [], cancelable = true) {
    const event = { touches, cancelable, prevented: false, preventDefault() { this.prevented = true; } };
    events.get(target + ':' + type)?.fn(event); return event;
  }
  function pair(width, ids = [1, 2]) { return ids.map((identifier, i) => ({ identifier, clientX: 100 + i * width, clientY: 200, target: main })); }
  function flush() { for (const [id, fn] of [...frames]) { frames.delete(id); fn(); } }
  function mode(on) { toggle.checked = on; fire('toggle', 'change'); }
  return { root, selector, custom, toggle, panel, status, writes, classes, frames, events, paragraph, textRange, main, fire, pair, flush, mode, get scrollY() { return scrollY; } };
}
const checks = [];
function check(name, fn) { fn(); checks.push(name); }
const sizeKey = 'tutorial-reader:sample:text-size', modeKey = 'tutorial-reader:sample:pinch-text';
check('Default off; native pinch and one-finger move untouched', () => {
  const h = harness(); assert.equal(h.toggle.checked, false); assert.equal(h.root.style.fontSize, '100%'); assert.equal(h.panel.hidden, false);
  assert.equal(h.fire('main', 'touchstart', h.pair(100)).prevented, false);
  assert.equal(h.fire('main', 'touchmove', h.pair(150)).prevented, false);
  assert.equal(h.root.style.fontSize, '100%');
});
check('Stored continuous scale and mode restored; invalid preferences fall back', () => {
  const h = harness({ [sizeKey]: '137.2', [modeKey]: 'true' }); assert.equal(h.root.style.fontSize, '137.2%'); assert.equal(h.toggle.checked, true); assert.equal(h.selector.value, '137.2'); assert.equal(h.custom.hidden, false);
  const bad = harness({ [sizeKey]: 'garbage', [modeKey]: 'garbage' }); assert.equal(bad.root.style.fontSize, '100%'); assert.equal(bad.toggle.checked, false);
});
check('All preset selections persist; mode does not change selected text size', () => {
  const h = harness(); for (const v of presets) { h.selector.value = v; h.fire('selector', 'change'); assert.equal(h.root.style.fontSize, v + '%'); assert.deepEqual(h.writes.at(-1), [sizeKey, v]); }
  h.mode(true); h.mode(false); assert.equal(h.root.style.fontSize, '300%'); assert.deepEqual(h.writes.at(-1), [modeKey, 'false']);
});
check('Two-finger outward pinch scales continuously; paragraph anchor preserved', () => {
  const h = harness(); h.mode(true); const before = h.paragraph.getBoundingClientRect().top;
  assert.equal(h.fire('main', 'touchstart', h.pair(100)).prevented, true);
  assert.equal(h.fire('main', 'touchmove', h.pair(137.2)).prevented, true); h.flush();
  assert.equal(h.root.style.fontSize, '137.2%'); assert.equal(h.paragraph.getBoundingClientRect().top, before);
  h.fire('main', 'touchend', []); assert.deepEqual(h.writes.at(-1), [sizeKey, '137.2']); assert.equal(h.classes.has('reader-pinching'), false);
});
check('Text character anchor used when caret API available', () => {
  const h = harness({}, false, true); h.mode(true); const before = h.textRange.getBoundingClientRect().top;
  h.fire('main', 'touchstart', h.pair(100)); h.fire('main', 'touchmove', h.pair(150)); h.flush();
  assert.equal(h.textRange.getBoundingClientRect().top, before); assert.equal(h.scrollY, 1000);
});
check('Inward pinch reaches below default; bounds75 and300 enforced', () => {
  const h = harness(); h.mode(true); h.fire('main', 'touchstart', h.pair(100));
  h.fire('main', 'touchmove', h.pair(85)); h.flush(); assert.equal(h.root.style.fontSize, '85%');
  h.fire('main', 'touchmove', h.pair(1)); h.flush(); assert.equal(h.root.style.fontSize, '75%');
  h.fire('main', 'touchmove', h.pair(900)); h.flush(); assert.equal(h.root.style.fontSize, '300%');
});
check('One-finger scrolling untouched when enabled; mixed-area gesture ignored', () => {
  const h = harness(); h.mode(true); const one = h.pair(100).slice(0, 1);
  assert.equal(h.fire('main', 'touchstart', one).prevented, false); assert.equal(h.fire('main', 'touchmove', one).prevented, false);
  const mixed = h.pair(100); mixed[1].target = {}; assert.equal(h.fire('main', 'touchstart', mixed).prevented, false);
});
check('Gesture ends by flushing pending update; remaining finger must lift', () => {
  const h = harness(); h.mode(true); h.fire('main', 'touchstart', h.pair(100)); h.fire('main', 'touchmove', h.pair(125));
  h.fire('main', 'touchend', h.pair(100).slice(0,1)); assert.equal(h.root.style.fontSize, '125%'); assert.equal(h.frames.size, 0);
  assert.equal(h.fire('main', 'touchstart', h.pair(200)).prevented, false); h.fire('main', 'touchend', []);
  assert.equal(h.fire('main', 'touchstart', h.pair(100)).prevented, true);
});
check('Third finger cancels; stale pending update does not execute', () => {
  const h = harness(); h.mode(true); h.fire('main', 'touchstart', h.pair(100)); h.fire('main', 'touchmove', h.pair(150));
  const three = [...h.pair(100), { identifier: 3, target: h.main, clientX: 300, clientY: 200 }];
  assert.equal(h.fire('main', 'touchstart', three).prevented, false); h.flush(); assert.equal(h.root.style.fontSize, '100%'); assert.equal(h.frames.size, 0);
});
check('Cancellation, blur and pagehide clean up pending frames and selection lock', () => {
  for (const [target,type] of [['main','touchcancel'],['window','blur'],['window','pagehide']]) {
    const h = harness(); h.mode(true); h.fire('main', 'touchstart', h.pair(100)); h.fire('main', 'touchmove', h.pair(150)); h.fire(target,type); h.flush();
    assert.equal(h.root.style.fontSize, '100%'); assert.equal(h.classes.has('reader-pinching'), false); assert.equal(h.frames.size, 0);
  }
});
check('Unavailable storage does not prevent scaling or switching', () => {
  const h = harness({}, true); h.mode(true); h.fire('main', 'touchstart', h.pair(100)); h.fire('main', 'touchmove', h.pair(200)); h.fire('main','touchend',[]);
  assert.equal(h.root.style.fontSize,'200%'); h.mode(false); assert.equal(h.toggle.checked,false);
});
check('Non-cancelable gestures and changed touch identifiers are safely ignored', () => {
  const h = harness(); h.mode(true); assert.equal(h.fire('main','touchstart',h.pair(100),false).prevented,false);
  h.fire('main','touchstart',h.pair(100)); h.fire('main','touchmove',h.pair(200,[4,5])); h.flush(); assert.equal(h.root.style.fontSize,'100%');
});
check('Final finger lifted outside main unlocks the next pinch', () => {
  const h = harness(); h.mode(true); h.fire('main','touchstart',h.pair(100));
  const outside = { identifier: 3, target: {}, clientX: 10, clientY: 10 };
  h.fire('main','touchmove',[...h.pair(100), outside]);
  h.fire('main','touchend',[outside]);
  h.fire('document','touchend',[]);
  assert.equal(h.fire('main','touchstart',h.pair(100)).prevented,true);
  h.fire('main','touchmove',h.pair(150)); h.flush(); assert.equal(h.root.style.fontSize,'150%');
});
check('Explicit dropdown choice wins over an active pending gesture', () => {
  const h = harness(); h.mode(true); h.fire('main','touchstart',h.pair(100)); h.fire('main','touchmove',h.pair(150));
  h.selector.value = '87.5'; h.fire('selector','change'); h.flush(); assert.equal(h.root.style.fontSize,'87.5%');
});
check('Non-passive touch handlers reserve cancellation only where required', () => {
  const h = harness(); assert.equal(h.events.get('main:touchstart').opts.passive,false); assert.equal(h.events.get('main:touchmove').opts.passive,false);
  assert.equal(h.events.get('main:touchcancel').opts.passive,true);
});
console.log('PASS: ' + checks.length + ' reader behavior checks. Controlled DOM/touch logic only; physical-device testing is separate.');

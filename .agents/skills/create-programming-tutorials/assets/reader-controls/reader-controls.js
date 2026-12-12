(() => {
  const root = document.documentElement;
  const preferenceKey = 'tutorial-reader:' + (root.dataset.readerPreferenceKey || window.location.pathname);
  const key = preferenceKey + ':text-size';
  const modeKey = preferenceKey + ':pinch-text';
  const main = document.querySelector('[data-reader-content]');
  const selector = document.getElementById('reader-text-size');
  const custom = document.getElementById('reader-custom-size');
  const toggle = document.getElementById('reader-pinch-text');
  const status = document.getElementById('reader-size-status');
  const presets = new Set(Array.from(selector.options, option => option.value).filter(Boolean));
  let size = 100, enabled = false, gesture = null, frame = 0, pending = null;
  let waitForRelease = false;
  function read(name) { try { return localStorage.getItem(name); } catch { return null; } }
  function write(name, value) { try { localStorage.setItem(name, value); } catch { /* Optional persistence. */ } }
  function apply(value) {
    const n = Number(value);
    size = Number.isFinite(n) && n >= 75 && n <= 300 ? Math.round(n * 10) / 10 : 100;
    const text = String(size);
    custom.hidden = presets.has(text);
    if (!custom.hidden) { custom.value = text; custom.textContent = text + '% (pinch)'; }
    root.style.fontSize = text + '%';
    selector.value = text;
  }
  function saveSize() {
    write(key, String(size));
    status.textContent = 'Text size ' + size + '%';
  }
  function distance(a, b) { return Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY); }
  function midpoint(a, b) { return { x: (a.clientX + b.clientX) / 2, y: (a.clientY + b.clientY) / 2 }; }
  function anchorAt(point) {
    // Track a character, so reflow within a long paragraph does not move the reading position.
    let range = null;
    if (document.caretPositionFromPoint) {
      const caret = document.caretPositionFromPoint(point.x, point.y);
      if (caret && caret.offsetNode.nodeType === 3 && main.contains(caret.offsetNode)) {
        const node = caret.offsetNode, offset = Math.min(caret.offset, Math.max(0, node.length - 1));
        range = document.createRange(); range.setStart(node, offset);
        range.setEnd(node, Math.min(node.length, offset + 1));
      }
    } else if (document.caretRangeFromPoint) {
      range = document.caretRangeFromPoint(point.x, point.y);
      if (range && !main.contains(range.startContainer)) range = null;
    }
    const element = document.elementFromPoint(point.x, point.y);
    const target = range && range.getBoundingClientRect().height ? range :
      element && main.contains(element) ? element : main;
    return { target, offset: target.getBoundingClientRect().top - point.y };
  }
  function renderPending() {
    frame = 0;
    if (!gesture || !pending) return;
    const update = pending; pending = null;
    apply(update.size);
    const dy = gesture.anchor.target.getBoundingClientRect().top - update.y - gesture.anchor.offset;
    if (Number.isFinite(dy) && Math.abs(dy) > .5) window.scrollBy({ top: dy, left: 0, behavior: 'instant' });
  }
  function finish(flush = true) {
    if (frame) cancelAnimationFrame(frame);
    frame = 0;
    if (flush) renderPending();
    if (gesture) saveSize();
    gesture = null; pending = null;
    root.classList.remove('reader-pinching');
  }
  function setMode(value) {
    finish(); waitForRelease = false;
    enabled = value; toggle.checked = value;
    root.classList.toggle('reader-pinch-text', value);
  }
  apply(read(key));
  setMode(read(modeKey) === 'true');
  selector.addEventListener('change', () => { const selected = selector.value; finish(); apply(selected); saveSize(); });
  toggle.addEventListener('change', () => { setMode(toggle.checked); write(modeKey, String(enabled)); });
  main.addEventListener('touchstart', event => {
    if (!enabled || waitForRelease) return;
    if (event.touches.length > 2) { finish(false); waitForRelease = true; return; }
    if (event.touches.length !== 2 || !event.cancelable) return;
    const [a, b] = Array.from(event.touches);
    if (!main.contains(a.target) || !main.contains(b.target)) return;
    const startDistance = distance(a, b);
    if (startDistance < 10) return;
    event.preventDefault();
    const center = midpoint(a, b);
    gesture = { ids: [a.identifier, b.identifier], startDistance, startSize: size, anchor: anchorAt(center) };
    root.classList.add('reader-pinching');
  }, { passive: false });
  main.addEventListener('touchmove', event => {
    if (!enabled) return;
    if (waitForRelease) { if (event.touches.length < 3 && event.cancelable) event.preventDefault(); return; }
    if (!gesture) return;
    if (event.touches.length !== 2 || !event.cancelable) { finish(false); waitForRelease = true; return; }
    const touches = Array.from(event.touches);
    const a = touches.find(t => t.identifier === gesture.ids[0]);
    const b = touches.find(t => t.identifier === gesture.ids[1]);
    if (!a || !b) { finish(false); waitForRelease = true; return; }
    event.preventDefault();
    pending = { size: Math.max(75, Math.min(300, gesture.startSize * distance(a, b) / gesture.startDistance)), y: midpoint(a, b).y };
    if (!frame) frame = requestAnimationFrame(renderPending);
  }, { passive: false });
  main.addEventListener('touchend', event => {
    if (gesture) { if (event.cancelable) event.preventDefault(); finish(); waitForRelease = event.touches.length > 0; }
    if (!event.touches.length) waitForRelease = false;
  }, { passive: false });
  main.addEventListener('touchcancel', () => { finish(false); waitForRelease = false; }, { passive: true });
  // The final finger may lift outside main after an interrupted multi-touch gesture.
  document.addEventListener('touchend', event => { if (!event.touches.length) waitForRelease = false; }, { passive: true });
  document.addEventListener('touchcancel', () => { finish(false); waitForRelease = false; }, { passive: true });
  window.addEventListener('blur', () => { finish(false); waitForRelease = false; });
  window.addEventListener('pagehide', () => { finish(false); waitForRelease = false; });
  document.querySelector('.reader-settings').hidden = false;
})();

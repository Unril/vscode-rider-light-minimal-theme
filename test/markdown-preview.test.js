const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const test = require('node:test');
const { runInNewContext } = require('node:vm');

const script = readFileSync(join(__dirname, '../src/markdown-preview.js'), 'utf8');

// The webview script's DOM-state decisions can be tested with fixed layout measurements.
class Element {
    constructor(tag, className = '') {
        this.tag = tag;
        this.nodeType = 1;
        this.className = className;
        this.textContent = '';
        this.children = [];
        this.parentElement = null;
        this.clientWidth = 200;
        this.scrollWidth = 200;
        this.rect = { left: 0, right: 200, width: 200 };
        this.attributes = new Map();
        const properties = new Map();
        this.style = {
            setProperty: (name, value) => (value ? properties.set(name, value) : properties.delete(name)),
            getPropertyValue: (name) => properties.get(name) ?? '',
        };
        this.classList = {
            contains: (name) => this.className.split(' ').includes(name),
            toggle: (name, enabled) => {
                const classes = new Set(this.className.split(' ').filter(Boolean));
                if (enabled) {
                    classes.add(name);
                } else {
                    classes.delete(name);
                }
                this.className = [...classes].join(' ');
            },
        };
    }

    matches(selector) {
        return selector.split(', ').some((part) => {
            if (part.startsWith('code > ')) {
                return this.parentElement?.tag === 'code' && this.matches(part.slice('code > '.length));
            }
            return part === this.tag || (part.startsWith('.') && this.classList.contains(part.slice(1)));
        });
    }

    closest(selector) {
        return this.matches(selector) ? this : this.parentElement?.closest(selector);
    }

    querySelector(selector) {
        for (const child of this.children) {
            const match = child.matches(selector) ? child : child.querySelector(selector);
            if (match) return match;
        }
        return null;
    }

    append(child) {
        child.remove();
        child.parentElement = this;
        this.children.push(child);
    }

    insertSibling(child, offset) {
        child.remove();
        const parent = this.parentElement;
        parent.children.splice(parent.children.indexOf(this) + offset, 0, child);
        child.parentElement = parent;
    }

    before(child) {
        this.insertSibling(child, 0);
    }

    after(child) {
        this.insertSibling(child, 1);
    }

    remove() {
        const parent = this.parentElement;
        if (parent) {
            parent.children.splice(parent.children.indexOf(this), 1);
            this.parentElement = null;
        }
    }

    get nextElementSibling() {
        const siblings = this.parentElement.children;
        return siblings[siblings.indexOf(this) + 1] ?? null;
    }

    get firstChild() {
        return this.children[0] ?? null;
    }

    getBoundingClientRect() {
        return this.rect;
    }

    set tabIndex(value) {
        this.setAttribute('tabindex', String(value));
    }

    setAttribute(name, value) {
        this.attributes.set(name, value);
    }

    removeAttribute(name) {
        this.attributes.delete(name);
    }
}

function previewFixture(readyState = 'complete') {
    const body = new Element('body');
    const preview = new Element('div', 'rlm-preview');
    body.append(preview);
    preview.rect = { left: 40, right: 240, width: 200 };
    const documentElement = { clientWidth: 280 };
    const observed = new Set();
    const callbacks = { frames: [] };
    const descendants = (node) => node.children.flatMap((child) => [child, ...descendants(child)]);
    const context = {
        window: {},
        document: {
            body,
            documentElement,
            readyState,
            addEventListener: (event, callback, options) => {
                assert.equal(event, 'DOMContentLoaded');
                assert.equal(options.once, true);
                callbacks.domContentLoaded = callback;
            },
            createElement: (tag) => new Element(tag),
            querySelectorAll: (selector) => {
                if (selector === '.rlm-preview pre > code:has(> .hljs-addition, > .hljs-deletion)') {
                    return descendants(preview).filter(
                        (node) =>
                            node.tag === 'code' &&
                            node.parentElement.tag === 'pre' &&
                            node.children.some((child) => child.matches('.hljs-addition, .hljs-deletion')),
                    );
                }
                assert.equal(selector, '.rlm-preview table:not(.frontmatter)');
                return descendants(preview).filter(
                    (node) => node.tag === 'table' && !node.classList.contains('frontmatter'),
                );
            },
        },
        requestAnimationFrame: (callback) => callbacks.frames.push(callback),
        ResizeObserver: class {
            constructor(callback) {
                callbacks.resize = callback;
            }
            observe(element) {
                observed.add(element);
            }
            unobserve(element) {
                observed.delete(element);
            }
        },
        MutationObserver: class {
            constructor(callback) {
                callbacks.mutation = callback;
            }
            observe(element, options) {
                assert.equal(element, body);
                assert.ok(options.childList && options.characterData && options.subtree);
            }
        },
    };
    return { body, preview, observed, callbacks, start: () => runInNewContext(script, context) };
}

test('shares the diff width without replacing code, losing whitespace or wrapping twice on refresh', () => {
    const { preview, start, callbacks } = previewFixture();
    const pre = new Element('pre');
    const code = new Element('code');
    const button = new Element('button', 'code-block-copy-button');
    const deletion = new Element('span', 'hljs-deletion');
    const newline = new Element('#text');
    newline.textContent = '\n';
    const addition = new Element('span', 'hljs-addition');
    const plain = new Element('code');
    const keyword = new Element('span', 'hljs-keyword');
    plain.append(keyword);
    for (const node of [deletion, newline, addition]) code.append(node);
    pre.append(code);
    pre.append(button);
    preview.append(pre);
    const other = new Element('pre');
    other.append(plain);
    preview.append(other);
    start();

    const lines = code.firstChild;
    assert.equal(lines.className, 'rlm-diff-lines');
    const added = new Element('code');
    added.append(new Element('span', 'hljs-addition'));
    other.append(added);
    callbacks.mutation([{ type: 'childList', target: other, addedNodes: [added], removedNodes: [] }]);
    callbacks.frames.shift()();
    assert.deepEqual(pre.children, [code, button]);
    assert.deepEqual(code.children, [lines]);
    assert.deepEqual(lines.children, [deletion, newline, addition]);
    assert.deepEqual(plain.children, [keyword]);
    assert.equal(added.firstChild.className, 'rlm-diff-lines');
});

test('wraps ordinary raw tables and keeps native frontmatter and outside tables in place', () => {
    const { body, preview, start } = previewFixture();
    const native = new Element('table', 'frontmatter code-line');
    const outside = new Element('table');
    const raw = new Element('table');
    const cell = new Element('td');
    const nested = new Element('table');
    raw.setAttribute('data-line', '12');
    raw.rect.width = 300;
    nested.rect.width = 300;
    raw.append(cell);
    cell.append(nested);
    preview.append(native);
    preview.append(raw);
    body.append(outside);

    start();
    assert.equal(native.parentElement, preview);
    assert.equal(outside.parentElement, body);
    assert.equal(raw.attributes.get('data-line'), '12');
    assert.equal(raw.parentElement.className, 'rlm-table-scroll');
    assert.equal(raw.parentElement.style.getPropertyValue('--preview-table-extra-width'), '48px');
    assert.equal(nested.parentElement.className, 'rlm-table-scroll');
    assert.equal(nested.parentElement.style.getPropertyValue('--preview-table-extra-width'), '');
});

test('reuses a Markdown wrapper and clears its hint and focus state when the table fits', () => {
    const { preview, start, callbacks } = previewFixture();
    const scroller = new Element('div', 'rlm-table-scroll');
    const table = new Element('table');
    table.caption = { textContent: ' Deployment status ' };
    scroller.scrollWidth = 250;
    scroller.append(table);
    preview.append(scroller);

    start();
    const hint = scroller.nextElementSibling;
    assert.equal(table.parentElement, scroller);
    assert.equal(hint.className, 'rlm-table-scroll-hint');
    assert.equal(hint.hidden, false);
    assert.equal(scroller.attributes.get('role'), 'region');
    assert.equal(scroller.attributes.get('tabindex'), '0');
    assert.equal(scroller.attributes.get('aria-label'), 'Deployment status');

    scroller.scrollWidth = scroller.clientWidth;
    callbacks.resize();
    callbacks.frames.shift()();
    assert.equal(hint.hidden, true);
    assert.equal(scroller.className, 'rlm-table-scroll');
    assert.equal(scroller.attributes.size, 0);
});

test('waits for the DOM and labels an overflowing table without a caption', () => {
    const { preview, start, callbacks } = previewFixture('loading');
    const scroller = new Element('div', 'rlm-table-scroll');
    scroller.scrollWidth = 250;
    scroller.append(new Element('table'));
    preview.append(scroller);

    start();
    assert.equal(scroller.nextElementSibling, null);
    assert.equal(callbacks.mutation, undefined);

    callbacks.domContentLoaded();
    assert.equal(scroller.nextElementSibling.hidden, false);
    assert.equal(scroller.attributes.get('aria-label'), 'Scrollable table');
});

test('observes new content and cleans up old tables without initializing twice', () => {
    const { preview, observed, callbacks, start } = previewFixture();
    const original = new Element('table');
    preview.append(original);
    start();
    const scroller = original.parentElement;
    const hint = scroller.nextElementSibling;
    const mutation = callbacks.mutation;
    start();
    assert.equal(callbacks.mutation, mutation);
    assert.equal(preview.children.length, 2);

    const replacement = new Element('table');
    scroller.remove();
    preview.append(replacement);
    mutation([{ type: 'childList', target: preview, addedNodes: [replacement], removedNodes: [scroller] }]);
    callbacks.frames.shift()();
    assert.ok(observed.has(replacement));
    assert.ok(!observed.has(original));
    assert.ok(!observed.has(scroller));
    assert.equal(hint.parentElement, null);
    assert.equal(replacement.parentElement.className, 'rlm-table-scroll');
});

test('removes a whitespace-only scroll container when its table is deleted', () => {
    const { preview, observed, callbacks, start } = previewFixture();
    const scroller = new Element('div', 'rlm-table-scroll');
    const table = new Element('table');
    scroller.scrollWidth = 250;
    scroller.textContent = '\n    ';
    scroller.append(table);
    preview.append(scroller);
    start();
    const hint = scroller.nextElementSibling;
    assert.equal(scroller.attributes.get('tabindex'), '0');

    table.remove();
    callbacks.mutation([{ type: 'childList', target: scroller, addedNodes: [], removedNodes: [table] }]);
    callbacks.frames.shift()();

    assert.equal(scroller.parentElement, null);
    assert.equal(hint.parentElement, null);
    assert.ok(!observed.has(table));
    assert.ok(!observed.has(scroller));
});

test('keeps the name of an overflowing table in sync with caption text edits', () => {
    const { preview, start, callbacks } = previewFixture();
    const scroller = new Element('div', 'rlm-table-scroll');
    const table = new Element('table');
    const caption = new Element('caption');
    table.caption = caption;
    caption.textContent = 'East';
    table.append(caption);
    scroller.scrollWidth = 250;
    scroller.append(table);
    preview.append(scroller);
    start();
    const text = { parentElement: { closest: () => caption } };
    for (const [value, expected] of [
        ['West', 'West'],
        ['', 'Scrollable table'],
    ]) {
        caption.textContent = value;
        callbacks.mutation([{ type: 'characterData', target: text }]);
        assert.equal(scroller.attributes.get('aria-label'), expected);
    }
    assert.equal(callbacks.frames.length, 0);
});

test('ignores unrelated paragraph edits and coalesces table refreshes with resize', () => {
    const { preview, start, callbacks } = previewFixture();
    const table = new Element('table');
    preview.append(table);
    start();
    callbacks.mutation([{ type: 'childList', target: preview, addedNodes: [new Element('p')], removedNodes: [] }]);
    assert.equal(callbacks.frames.length, 0);
    callbacks.mutation([{ type: 'childList', target: table, addedNodes: [new Element('tr')], removedNodes: [] }]);
    callbacks.resize();
    assert.equal(callbacks.frames.length, 1);
});

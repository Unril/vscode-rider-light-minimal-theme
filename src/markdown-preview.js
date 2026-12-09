// Runs in the Markdown webview. Keep the table itself and its source-line attributes intact.
(() => {
    const initialized = Symbol.for('rider-light-minimal.previewTables');
    if (window[initialized]) {
        return;
    }
    window[initialized] = true;

    const PREVIEW_CLASS = 'rlm-preview';
    const TABLE_SCROLL_CLASS = 'rlm-table-scroll';
    const TABLE_OVERFLOW_CLASS = 'rlm-table-overflow';
    const TABLE_HINT_CLASS = 'rlm-table-scroll-hint';
    const EXTRA_WIDTH_VAR = '--preview-table-extra-width';

    const tables = new Map();
    let scheduled = false;
    function scheduleRefresh() {
        if (scheduled) return;
        scheduled = true;
        requestAnimationFrame(() => {
            scheduled = false;
            updateTables();
        });
    }

    const resize = new ResizeObserver(() => {
        // Apply width changes outside the observer's delivery cycle.
        scheduleRefresh();
    });

    function updateOverflow({ scroller, hint }, table) {
        const preview = scroller.parentElement;
        let extraWidth = 0;
        if (preview?.classList.contains(PREVIEW_CLASS)) {
            const { left, right, width } = preview.getBoundingClientRect();
            const sideSpace = Math.min(left, document.documentElement.clientWidth - right);
            // Widen evenly into both gutters, leaving 16px at the pane edge.
            extraWidth = Math.max(0, Math.min(table.getBoundingClientRect().width - width, 2 * (sideSpace - 16)));
        }
        const extra = extraWidth > 0 ? `${extraWidth}px` : '';
        scroller.style.setProperty(EXTRA_WIDTH_VAR, extra);
        hint.style.setProperty(EXTRA_WIDTH_VAR, extra);

        const overflow = scroller.scrollWidth > scroller.clientWidth;
        hint.hidden = !overflow;
        scroller.classList.toggle(TABLE_OVERFLOW_CLASS, overflow);
        if (overflow) {
            scroller.tabIndex = 0;
            scroller.setAttribute('role', 'region');
            setRegionName(scroller, table);
        } else {
            clearScrollRegion(scroller);
        }
    }

    function setRegionName(scroller, table) {
        scroller.setAttribute('aria-label', table.caption?.textContent.trim() || 'Scrollable table');
    }

    function clearScrollRegion(scroller) {
        scroller.removeAttribute('tabindex');
        scroller.removeAttribute('role');
        scroller.removeAttribute('aria-label');
    }

    function updateTables() {
        const current = new Set(document.querySelectorAll(`.${PREVIEW_CLASS} table:not(.frontmatter)`));
        for (const [table, { scroller, hint }] of tables) {
            if (!current.has(table) || table.parentElement !== scroller) {
                resize.unobserve(table);
                resize.unobserve(scroller);
                hint.remove();
                if (scroller.children.length === 0 && !scroller.textContent.trim()) {
                    scroller.remove();
                } else {
                    scroller.style.setProperty(EXTRA_WIDTH_VAR, '');
                    scroller.classList.toggle(TABLE_OVERFLOW_CLASS, false);
                    clearScrollRegion(scroller);
                }
                tables.delete(table);
            }
        }
        for (const table of current) {
            const previous = tables.get(table);
            if (previous) {
                if (previous.scroller.nextElementSibling !== previous.hint) {
                    previous.scroller.after(previous.hint);
                }
                updateOverflow(previous, table);
                continue;
            }

            let scroller = table.parentElement;
            if (!scroller.classList.contains(TABLE_SCROLL_CLASS)) {
                scroller = document.createElement('div');
                scroller.className = TABLE_SCROLL_CLASS;
                table.before(scroller);
                scroller.append(table);
            }
            const hint = document.createElement('div');
            hint.className = TABLE_HINT_CLASS;
            hint.hidden = true;
            hint.textContent = 'Scroll horizontally to see more columns';
            scroller.after(hint);
            const entry = { scroller, hint };
            tables.set(table, entry);
            updateOverflow(entry, table);
            resize.observe(scroller);
            resize.observe(table);
        }
    }

    function onMutations(records) {
        const related = `table, .${TABLE_SCROLL_CLASS}, .${TABLE_HINT_CLASS}`;
        const containsTablePart = (node) =>
            node.nodeType === 1 && (node.matches(related) || node.querySelector(related));
        for (const record of records) {
            if (record.type === 'characterData') {
                const parent = record.target.parentElement;
                const caption = parent?.closest('caption');
                const table = caption?.parentElement;
                const entry = tables.get(table);
                if (entry && table.caption === caption && !entry.hint.hidden) {
                    setRegionName(entry.scroller, table);
                } else if (!caption && parent?.closest('table')) {
                    scheduleRefresh();
                }
            } else if (
                record.target.closest?.(related) ||
                record.previousSibling?.classList?.contains(TABLE_SCROLL_CLASS) ||
                [...record.addedNodes, ...record.removedNodes].some(containsTablePart)
            ) {
                scheduleRefresh();
            }
        }
    }

    function start() {
        updateTables();
        resize.observe(document.documentElement);
        new MutationObserver(onMutations).observe(document.body, {
            childList: true,
            characterData: true,
            subtree: true,
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', start, { once: true });
    } else {
        start();
    }
})();

// @ts-check
const vscode = require('vscode');

const configSection = 'rider-light-minimal';
const enabledKey = 'markdownPreview.enabled';
const fullKey = `${configSection}.${enabledKey}`;
const WRAPPED = Symbol.for('rider-light-minimal.markdownPreviewWrapped');
const PREVIEW_CLASS = 'rlm-preview';
const TABLE_SCROLL_CLASS = 'rlm-table-scroll';

function isEnabled() {
    const settings = vscode.workspace.getConfiguration(configSection, null);
    return settings.get(enabledKey, true);
}

function refreshMarkdownPreview() {
    // Guard against rejection during activation or when the command isn't
    // registered (Web extensions, restricted-mode environments).
    vscode.commands.executeCommand('markdown.preview.refresh').then(undefined, () => {});
}

exports.activate = function (/** @type {vscode.ExtensionContext} */ ctx) {
    ctx.subscriptions.push(
        vscode.workspace.onDidChangeConfiguration((e) => {
            // Narrow to the exact setting so future keys don't trigger
            // needless preview refreshes.
            if (e.affectsConfiguration(fullKey)) {
                refreshMarkdownPreview();
            }
        }),
    );

    return {
        extendMarkdownIt(/** @type {import('markdown-it')} */ md) {
            return md.use(plugin);
        },
    };
};

function plugin(/** @type {import('markdown-it')} */ md) {
    const renderer = md.renderer;
    if (/** @type {any} */ (renderer)[WRAPPED]) {
        return md;
    }

    // Keep nested renders inside the same preview and use the same setting for their table rules.
    let renderingPreview = false;
    const render = renderer.render;
    renderer.render = function (...args) {
        if (renderingPreview || !isEnabled()) {
            return render.apply(this, args);
        }
        renderingPreview = true;
        try {
            return `<div class="${PREVIEW_CLASS}">${render.apply(this, args)}</div>`;
        } finally {
            renderingPreview = false;
        }
    };

    const tableRules = [
        ['table_open', `<div class="${TABLE_SCROLL_CLASS}">`, ''],
        ['table_close', '', '</div>\n'],
    ];
    for (const [name, before, after] of tableRules) {
        const rule = renderer.rules[name];
        renderer.rules[name] = function (tokens, index, options, env, self) {
            const html = rule
                ? rule.call(this, tokens, index, options, env, self)
                : self.renderToken(tokens, index, options);
            return renderingPreview ? before + html + after : html;
        };
    }

    /** @type {any} */ (renderer)[WRAPPED] = true;
    return md;
}

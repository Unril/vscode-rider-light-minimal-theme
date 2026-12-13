# Markdown preview layout checks

Open this file in the built-in Markdown preview. Compare both themes at normal and enlarged text sizes. Narrow the pane to about 320 px, then widen it slowly past 480 px.

## Ordered lists

123456789. All nine digits should remain visible.
123456790. This item should align with the previous one.

- A nested list with a large starting number

  123456789. Keep the text aligned when this item wraps.
  123456790. Keep the number next to the first line.

- A short list should keep its usual indent.
  1. First
  2. Second

42. A loose list starts here.

    The second paragraph should align with the first.

43. Another item follows.

## Links in [headings](#ordered-lists)

Compare [ordinary links](#ordered-lists) in [running text](#code-blocks) with **a [bold link](#ordered-lists)** and [**bold link text**](#code-blocks). Hover the links and tab through them.

> Compare **a [link inside bold text](#code-blocks)** with an [ordinary link](#ordered-lists).

## Code blocks

Hover each block or tab to its copy button. The first line should stay readable. With wrapping off, scroll the second diff to the right edge. Both row backgrounds should still fill the code area.

```diff
- old
+ new
```

```diff
- Use the default settings.
+ Use a narrower preview pane and scroll to the end of this longer line to check that the green background reaches the last word.
```

```js
const description = "This first line should stay readable when the copy button is visible, even in a narrow pane.";
```

## Table gutters

The paragraph and table should keep their width or grow as the pane widens. Only the table should scroll when its contents need more space.

| Environment | Build artifact | Status |
| --- | --- | --- |
| Staging | `preview-service-europe-west-staging-linux-x86_64.tar.gz` | Ready |

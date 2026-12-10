---
title: Generic Markdown
date: 2026-03-19
tags: [example, tokens]
draft: false
---

# Heading 1

## Heading 2

### Heading 3

#### Heading 4

##### Heading 5

###### Heading 6

Body text with **bold**, _italic_, **_bold italic_**, and ~~strikethrough~~.

Inline `code span` and a [link text](https://example.com "title").

Other url <fake@example.com>

> Blockquote with **bold** inside.
>
> > Level 2 nested.
> >
> > > Level 3.
> > >
> > > > Level 4.
> > > >
> > > > > Level 5.
> > > > >
> > > > > > Level 6 maximum depth.

Example [hobbit-hole][123]

- Level 1
  - Level 2
    - Level 3
      - Level 4
        - Level 5
          - Level 6
- Bullet item 2
- Bullet item 3

1. Ordered item
   1. Nested ordered
      1. Deep ordered
         1. Deeper ordered
            1. Even deeper
               1. Maximum depth
2. Second item
   - Mixed nested
     1. Deep ordered
        - Mixed again

- [x] Done task
- [ ] Pending task

| Name | Type | Default |
| --- | :---: | ---: |
| `host` | string | `localhost` |
| port | number | "5432.123" |

```kotlin
val x = 1
```

```java
@Service
public class UserService {
    private final UserRepository repository;

    public Optional<User> findUser(Long id) {
        if (id == null) {
            throw new IllegalArgumentException("ID must not be null");
        }
        return repository.findById(id);
    }
}
```

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Config:
    host: str = "localhost"
    port: int = 5432
    debug: bool = False

def connect(config: Config) -> None:
    print(f"Connecting to {config.host}:{config.port}")
```

```typescript
interface User {
  readonly id: string;
  name: string;
}

const greet = (user: User): string => `Hello, ${user.name}!`;
```

```text
some text
some other text
```

---

Image ref: ![alt text](https://placehold.co/15x15/AE8C41/AE8C41.png)

[123]: https://en.wikipedia.org/wiki/Hobbit#Lifestyle

## Prose and links

Review the [wide table](#wide-table) for the full set of fields, then check the [long code block](#long-code-block) for the exact command. The **required fields** are marked in each row, and **_optional overrides_** are covered in the [quoted instructions](#quoted-instructions). Before signing off, compare the [tight task list](#tight-task-list) and the [loose task list](#loose-task-list), then open the [`--preview-width` example](#long-code-block) to try a narrower layout. The [heading examples](#heading-1) show the same **strong emphasis** next to [ordinary links](#prose-and-links) and plain text.

The **first pass** uses the default font size. The <b>second pass</b> uses a larger font size, and the **_final pass_** uses a narrow preview pane. Compare each emphasized phrase with the surrounding regular text.

## Wide table

This paragraph should fit the preview width even when the table needs horizontal scrolling.

| Environment | Service | Deployment region | Tenant identifier | Version | Health check URL | Worker count | Timeout (ms) | Retry policy | Log level | Build artifact | Last verified | Status |
| --- | --- | --- | --- | :---: | --- | ---: | ---: | --- | --- | --- | --- | --- |
| Production | User Service | Europe Central | `tenant-prod-eu-central-01` | 2.4.0 | `https://api.example.com/v2/health/readiness` | 12 | 30000 | Exponential backoff | Info | `user-service-production-europe-central-release-2026-12-08-build-01742-linux-x86_64.tar.gz` | 2026-12-08 | Ready |
| Staging | User Service | Europe West | `tenant-stage-eu-west-02` | 2.5.0-rc.1 | `https://staging.example.com/v2/health/readiness` | 4 | 15000 | Fixed interval | Debug | `user-service-staging-europe-west-preview-2026-12-08-build-01749-linux-x86_64.tar.gz` | 2026-12-08 | Testing |

This paragraph should remain fully readable after scrolling the table to its last column.

## Candidate descriptions used in the trial

| Skill | Exact candidate |
| --- | --- |
| images | Create, review or convert SVG, PNG and WebP assets, including Godot or ThorVG rendering, nine-slice UI, and palette choices using perceptual color distance or contrast. |
| workstate | Save or restore unfinished work across sessions or agent CLIs, recover after compaction, or produce a requested session handoff. Ordinary continuation in the current turn needs no handoff. |
| search-techniques | Build multi-filter file searches, parse structured JSON/XML/YAML, or scope a large or unusual tree search. An ordinary literal lookup uses the standard search tool directly. |
| vscode-lsp-navigation | Use the VS Code bridge for symbol definitions, types, references and semantic renames, including Kotlin. Plain-text file searches use ordinary search. |
| sem-filter | Find and rank passages by meaning when literal search misses the concept, or compare texts for semantic overlap. |
| md-tools | Format, spell-check or validate Markdown files, tables and links, including heading fragments and a project vocabulary. |

## Long code block

```bash
# Check the preview at a narrow width.
preview-check --theme "${PREVIEW_THEME:-rider-light-minimal-dark}" --preview-width 320 --include wide-table,quoted-lists,nested-tasks,link-heavy-prose --report "output/markdown-preview-layout-check.json"
```

This paragraph should fit the preview width while the command wraps or scrolls according to the preview settings.

## Quoted instructions

> Review the following items in a narrow pane.
>
> - Keep the **quoted list text** consistent with the quoted paragraph.
> - Compare [linked text](#prose-and-links) with `inline code`.
>
> > Check the nested quote independently.
> >
> > 1. Compare the ordered list with the surrounding quote text.
> > 2. Follow the [table link](#wide-table) using the keyboard.

## Task lists

### Tight task list

- [x] Reviewed the page layout
  - [ ] Still open: check [the wide table](#wide-table)
  - [x] Done: check `inline code`
- [ ] Review the remaining cases
  - [x] Done: verify normal-width prose

### Loose task list

- [x] Reviewed the default preview size.

  The parent has a second paragraph linking to the [prose readability examples](#prose-and-links).

  - [ ] Still open: review the enlarged preview size.

    The unchecked child also has a second paragraph.

- [ ] Review keyboard focus.

### Labeled checkboxes

<ul class="contains-task-list">
  <li class="task-list-item">
    <label><input class="task-list-item-checkbox" type="checkbox" checked disabled> Done: review the default font size</label>
    <ul class="contains-task-list">
      <li class="task-list-item">
        <label><input class="task-list-item-checkbox" type="checkbox" disabled> Still open: review the enlarged font size</label>
      </li>
    </ul>
  </li>
</ul>

## Right-to-left layout

<div dir="rtl" lang="ar">
  <blockquote>اقتباس مع <strong><a href="#wide-table">رابط الجدول</a></strong>
    <blockquote>اقتباس متداخل</blockquote>
  </blockquote>
  <table>
    <thead><tr><th>الاسم</th><th style="text-align: center">الوسط</th><th style="text-align: right">اليمين</th></tr></thead>
    <tbody><tr><td>ألف</td><td>باء</td><td>جيم</td></tr></tbody>
  </table>
</div>

## Table sizing examples

### One column

| Release note |
| --- |
| Fixed table sizing. |
| Longer release notes should wrap inside the preview when the editor and preview share a narrow pane. |

### Three columns with prose in the middle

| Option | Description | Default |
| --- | --- | ---: |
| Retries | Number of times the worker can reconnect before it records a failed delivery. | 3 |
| Timeout | Maximum wait for a response from the health endpoint, in seconds. | 30 |

### Four-column review findings

| Finding | Claim | State | What the files say now |
| --- | :---: | :---: | --- |
| 1. Deleted loading procedure | ⚪ | ✅ | The reviewer and planning guides still refer to `00_core_principles.md`. The loading procedure lists the same three steps. |
| 2. Technical-writing presets | ⚪ | ✅ | The README opens with a task table covering tutorials, how-to guides, and API references. Longer runbooks are linked separately. |
| 3. Markdown and PDF versus the scripts | ⬇️ | ⏸️ | The entry describes how `fix_md` checks the current directory and when the command writes changes. |

### Four columns of comparable width

| Draft | Review | Approve | Publish |
| --- | --- | --- | --- |
| Prepare the release notes | Read the sample document | Confirm both previews | Upload the signed package |
| Choose a code sample | Inspect nested lists | Check link contrast | Verify the release tag |

### Five-column review findings

| Finding | Claim | State | What the files say now | Owner |
| --- | :---: | :---: | --- | --- |
| 1. Deleted loading procedure | ⚪ | ✅ | The reviewer and planning guides still refer to `00_core_principles.md`. The loading procedure lists the same three steps. | Docs |
| 2. Technical-writing presets | ⚪ | ✅ | The README opens with a task table covering tutorials, how-to guides, and API references. Longer runbooks are linked separately. | Tools |

### Five columns of comparable width

| Draft | Review | Approve | Publish | Verify |
| --- | --- | --- | --- | --- |
| Prepare the release notes | Read the sample document | Confirm both previews | Upload the signed package | Check the registry entry |
| Choose a code sample | Inspect nested lists | Check link contrast | Verify the release tag | Open the installed theme |

### Six columns of comparable width

| Draft | Review | Approve | Publish | Verify | Announce |
| --- | --- | --- | --- | --- | --- |
| Prepare the release notes | Read the sample document | Confirm both previews | Upload the signed package | Check the registry entry | Share the preview images |
| Choose a code sample | Inspect nested lists | Check link contrast | Verify the release tag | Open the installed theme | Link to the release notes |

### Six columns with a long first column

| Observation | Area | Theme | Zoom | State | Owner |
| --- | --- | --- | ---: | :---: | --- |
| The longest heading wraps onto a second line when the preview shares the window with the editor. | Prose | Light | 150% | ✅ | Docs |
| A wide table can use the space beside the reading column before its horizontal scrollbar appears. | Tables | Dark | 100% | ✅ | UI |

### Six columns with prose in the middle and at the end

| ID | Symptom | Pane&nbsp;(px) | Status | Owner | Expected result |
| ---: | --- | ---: | :---: | --- | --- |
| 12 | A long description wraps while the status column has room to spare. | 980 | ✅ | UI | Short status labels leave enough room for both prose columns to stay readable. |
| 13 | The last columns disappear when the editor and preview share a narrow window. | 400 | ⏸️ | Docs | Focus the table and scroll to its last column while the surrounding paragraphs stay in place. |

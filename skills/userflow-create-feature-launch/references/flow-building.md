# Building a walkthrough draft with create_flow

Read this before the first `create_flow` call. For the full schema, `read_resource` with
`flow-draft-dsl` is authoritative.

## Contents
1. Settings
2. Step layout
3. Moving between steps
4. Element targeting (selectors)
5. Example payload
6. Checking the draft

## 1. Settings

```json
{
  "name": "How to | Reports: export a report to CSV",
  "type": "flow",
  "app_url": "<the product's app URL>",
  "theme_id": "<theme id>",
  "priority": 3,
  "draft": {
    "restart_enabled": true,
    "close_disabled": false,
    "resource_center_public_name": "How to export a report to CSV",
    "steps": [ ... ]
  }
}
```

- `restart_enabled`, `close_disabled` and `steps` live **inside** `draft` only; put them at the
  top level and they are silently dropped. `draft.url_pattern` is also accepted there, but only a
  launcher uses it to decide which page it appears on. It does not limit a flow. A flow's page
  limit is a `{"type": "page", "operator": "url", "url_pattern": {...}}` condition inside a
  Builder-shaped `start_condition` (see `launch-reference.md` section 4; the predicate list rejects
  it). These walkthroughs don't auto-start, so leave that unset.
- `priority` (1–5) only orders flows that auto-start; 3 is a neutral default.
- Don't send the same setting both at the top level and inside `draft` (`conflicting_draft_fields`).
- No `start_frequency` and no `start_condition`: the default `never` means the flow starts only by
  link, Adoption Agent recommendation, launcher, resource center or API.
- `resource_center_public_name` is what end users see in the resource center and Adoption Agent.
  Check it saved; if the field is rejected, remove it and tell the user to set the public title in
  the Builder before publishing.
- Name pattern: `How to | <Feature>: <task in lower case>`. Walkthroughs started by an announcement or reminder always
  use the "How to" prefix; don't ask for a different one.

## 2. Step layout

1. **Intro** – `modal`. `heading2` with the task name, one sentence on what the flow does, and
   anything to have ready (a file, a name). If the task needs a plan or role, say so here ("You'll
   need admin access"). Primary button "Let's go" → `go_to_step` step 2. A walkthrough started by a
   button runs on whatever page the user is on, so unless the first click is in navigation that's
   on every page, put a `navigate` action first (`url`: the feature page's **path**, such as
   `/reports`, not the full address; `navigate_target: "same_tab"`), then the `go_to_step`. This
   saves and reads back as sent; check it in a preview. Never put a part that changes per account
   or record (a workspace name, an id) in the path: see "Account-specific addresses" below.
2. **Open a record (only if needed)** – when the navigate target is a list and the feature is inside
   one item, add a `bubble` with no buttons ("Open the project you want to share"). It moves on when
   the next tooltip's element appears on the page (a `present` trigger, see section 3). Don't use a
   page-address trigger: a pattern like `/projects/*` can miss when the real path has a prefix
   (`/<workspace>/projects/…`), and then users are stuck on that step. The element must only
   exist on the item's page, not on the list: ask the user whether the label also appears on the
   list page. If it does, use a CSS selector that only exists on the item's page, if one can be
   borrowed from a published flow (section 4, option 1). If none can, or the next step's label is
   unknown (it's a `[Point in Builder]` step), give this bubble an "I've opened it" button instead
   and list it in the hand-off to change into the `present` trigger.
3. **One tooltip per click** – `tooltip` pointed at the element being clicked. Short copy:
   "Click **Export** to …" (bold the UI label). Set `tooltip_placement` (`below`, `above`, `left`,
   `right`; never `top`/`bottom`) so it doesn't cover the element. Set `backdrop_mode: "highlight"`
   so users don't click away from the element (without it there's no backdrop; the other values are
   `modal` and `highlight_modal`). Leave `tooltip_target_blocked` off, so the click still reaches
   the element, and check that in a preview.
4. **Choices or typing** – a `tooltip` on the input that moves on when the user clicks the button
   that submits it (a trigger, see section 3). Use a `bubble` with a "Next" button only when there is
   genuinely nothing to click.
5. **Done** – `modal`, `is_goal: true`. `heading2` saying what's done, one line on what to do with it,
   and the most common gotcha from support threads. Primary button "Finish" → `close_flow`.

**No Next-only bubbles for clicks.** A bubble with a "Next" button lets people click through without
doing the task, and the Builder warns about it. When the walkthrough measures adoption, finishing
it must mean the user did the clicks. If a step's element can't be targeted (section 4), make it a
bubble named `[Point in Builder] <step>` and list it in the hand-off to change into a tooltip. Give
that bubble a "Next" button with a `go_to_step` to the following step: it's the only temporary
exception to the rule above, and without it the steps after it are unreachable and the save is
rejected.

**New tab or another site.** A flow stays in the tab it started in. If a click opens a new tab or
another site (for example a print view or a payment page), that click's step is the last real
step: send it to the Done step, and write Done as something the user reads when they come back
("Your report is open in a new tab"). Never add steps for what happens in the other tab. If that
step has to be a `[Point in Builder]` bubble, say in the hand-off that its tooltip must go to Done **when the element
is clicked**, not from a Next button: people who stay in the new tab never come back to press Next,
so they'd never count as completed and the reminder would still find them.

**Page loads between steps.** When a click loads a new page (opening a record, switching screens),
the next tooltip waits for its element only as long as the theme allows (a few seconds on a new
theme). Note those steps in the hand-off so the user can preview them and, if the page is slow,
raise the theme's wait time or add a wait in the Builder.

**Account-specific addresses.** If part of the feature's path changes per account, workspace or
record (a workspace name, a company slug, an id), never copy it into the navigate action: every end
user would be sent to the account in the address the user pasted. Use the first of these that
works:
1. **A "current account" shortcut** the app supports (for example `_` or `current` in place of
   the workspace name), only if the user confirms it exists. It works as created.
2. **No navigate action:** start with a tooltip on the menu item that leads to the page, if that
   menu is on every page. It works as created.
3. **An attribute in the address,** if the app sends the value as a user or company attribute
   (check `list_attribute_definitions`). The MCP can't insert an attribute into a URL: `{{name}}`
   saves as plain text (tested in the Builder), so as created the link sends users to a broken
   address. Write the part as `{{<attribute>}}` so it's easy to spot, and put this in the hand-off as
   a must-do before publishing: "Let's go → Navigate to: replace `{{<attribute>}}` with the
   attribute, using the person icon in the URL field."

Every step needs a fresh UUID as `cross_version_id`, and every step after the first must be reachable
from an earlier step. Content is `rich2` with `paragraph` and `heading2` blocks (never `p`, never
`heading3`); bold UI labels with the `bold` mark.

## 3. Moving between steps

- **User clicks the tooltip's own target:** put `"actions": [{"type": "go_to_step", "step_cvid": "<next>"}]`
  on the step. It fires when the target is clicked. No buttons needed.
- **Tooltip points at one thing but the user moves on by clicking another** (type a name, then click
  Create): point the tooltip at the input and add a trigger. Trigger conditions are **Builder**
  conditions, not the predicate DSL. An element condition needs `type`, `data_type`,
  `element_state` and a manual `selector`:

```json
"triggers": [{
  "condition": {"type": "element", "data_type": "string", "element_state": "click",
                "selector": {"type": "manual", "css": "<create button selector>"}},
  "actions": [{"type": "go_to_step", "step_cvid": "<next>"}]
}]
```

- **Wait for the next page** (the "Open a record" bubble): same trigger shape with
  `"element_state": "present"` and the next tooltip's selector, for example
  `{"type": "manual", "text": "Share"}`. It moves on as soon as that element is on the page, which
  also covers slow page loads. Tested: it saves and reads back as sent, and an unknown
  `element_state` is rejected.

## 4. Element targeting (selectors)

The MCP can't click through the product, record elements or take screenshots. It can only target
with a **manual** selector: `css`, visible `text`, or both. In order of preference:

1. **Borrow from a related published flow.** `get_flow_details` with `include_steps: true` on a flow
   that touches the same screens. Its tooltip steps carry `auto` selectors with an `auto_data` JSON
   string. Inside, find a `cssSelectors` entry in a group with `"cardinality": 1` (it matches exactly
   one element). From `notextGroups`, reuse that CSS alone as `{"type": "manual", "css": "..."}`.
   From `textGroups`, the CSS is unique only together with the text, so always send both `css` and
   the step's visible `text`.
2. **Visible text** for a button or menu item whose label is unique on the screen:
   `{"type": "manual", "text": "Export"}`. Ask the user for the exact label of every click before
   drafting; a label from the help article or PRD is a proposal for them to confirm.
3. **Otherwise a `[Point in Builder]` bubble** (see section 2). A tooltip with no selector is
   rejected (`interactive_selector_required`), so it can't be created now and pointed later.

Add `"minor_version": 2` to every manual selector you send (tooltip targets and element
triggers). Without it, the selector searches only the main page, not iframes or shadow DOM. It
saves and reads back, although `flow-draft-dsl` doesn't list it. Selectors borrowed from a
published flow keep whatever they already have.

Never invent a class name or test id. Never send `type: "auto"`, `auto_data` or screenshot fields;
they're rejected. Keep track of which method each step used, because the hand-off checklist depends
on it.

## 5. Example payload (shortened)

```json
{
  "name": "How to | Reports: export a report to CSV",
  "type": "flow",
  "app_url": "https://app.example.com",
  "theme_id": "<theme id>",
  "draft": {
    "restart_enabled": true,
    "close_disabled": false,
    "resource_center_public_name": "How to export a report to CSV",
    "steps": [
      {
        "cross_version_id": "6f1c1e2a-1d7b-4b0e-9d36-2f6f0b0d1a01",
        "name": "Intro",
        "appearance": "modal",
        "content": {"type": "rich2", "children": [
          {"type": "heading2", "children": [{"text": "Export a report to CSV"}]},
          {"type": "paragraph", "children": [{"text": "We'll walk you through it. It takes under a minute."}]}
        ]},
        "buttons": [{"text": "Let's go", "appearance": "primary",
          "actions": [{"type": "go_to_step", "step_cvid": "6f1c1e2a-1d7b-4b0e-9d36-2f6f0b0d1a02"}]}]
      },
      {
        "cross_version_id": "6f1c1e2a-1d7b-4b0e-9d36-2f6f0b0d1a02",
        "name": "Open Reports",
        "appearance": "tooltip",
        "tooltip_placement": "right",
        "backdrop_mode": "highlight",
        "selector": {"type": "manual", "text": "Reports", "minor_version": 2},
        "content": {"type": "rich2", "children": [
          {"type": "paragraph", "children": [{"text": "Click "}, {"text": "Reports", "bold": true}, {"text": " in the sidebar."}]}
        ]},
        "actions": [{"type": "go_to_step", "step_cvid": "6f1c1e2a-1d7b-4b0e-9d36-2f6f0b0d1a03"}]
      },
      {
        "cross_version_id": "6f1c1e2a-1d7b-4b0e-9d36-2f6f0b0d1a03",
        "name": "Done",
        "appearance": "modal",
        "is_goal": true,
        "content": {"type": "rich2", "children": [
          {"type": "heading2", "children": [{"text": "Your CSV is downloading"}]},
          {"type": "paragraph", "children": [{"text": "Large reports can take a minute to arrive."}]}
        ]},
        "buttons": [{"text": "Finish", "appearance": "primary", "actions": [{"type": "close_flow"}]}]
      }
    ]
  }
}
```

## 6. Checking the draft

Call `get_flow_details` with `env_id`, `include_steps: true`, `include_content: false` and confirm:
- every step, selector, action and trigger saved as sent (a single trigger condition reads back
  wrapped in an `and` clause, and selectors gain `precision`; both are expected)
- every step after the first is reachable, and the Done step is the goal
- every click step is a tooltip with a selector, or a `[Point in Builder]` bubble the user agreed to
- the first-page navigation is there (if planned), and its path has no account- or record-specific
  part, except a `{{…}}` marker flagged for the Builder
- every tooltip has `backdrop_mode`, and every manual selector has `minor_version: 2`
- the public title is set (or flagged for the Builder)

`app_url` isn't returned by `get_flow_details`, so it can't be checked here; the preview in the
hand-off covers it.

`update_flow` gives steps, buttons and actions new `id`s even when you send the old ones; the
`cross_version_id`s and `cvid`s stay the same, and they're what links steps together.

`create_flow` returns `builder_url`; give it to the user. If a save fails, read the error, fix the
draft and retry once. Common errors: `p` instead of `paragraph`, a button with a `type` instead of
`actions`, a `go_to_step` pointing at a step you didn't send, `bottom`/`top` as tooltip placement.

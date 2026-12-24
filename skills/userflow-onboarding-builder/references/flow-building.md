# Building drafts with create_flow

Read this before the first `create_flow` call. For the full schema, `read_resource` with
`flow-draft-dsl` is authoritative.

## Contents
1. Settings
2. Walkthrough step layout
3. Moving between steps
4. Element targeting (selectors)
5. Start conditions
6. Checking a draft
7. Improving a copy of a live walkthrough

## 1. Settings

```json
{
  "name": "Onboarding | Welcome",
  "type": "flow",
  "app_url": "<the product's app URL>",
  "theme_id": "<theme id>",
  "draft": {
    "close_disabled": false,
    "steps": [ ... ]
  }
}
```

- `steps`, `close_disabled`, `restart_enabled` and `url_pattern` go inside `draft` only. At the top
  level they are dropped without an error.
- Don't send the same setting at the top level and inside `draft` (`conflicting_draft_fields`).
- `start_frequency` and `start_condition` are a pair. A flow that starts by itself needs both. A flow
  with `start_frequency: "never"` starts only from another flow's button, a checklist task, a
  launcher, a resource center or a link, and can't have a start condition.
- `throttle_value` and `throttle_unit` together set the minimum gap since the user's last activity in
  any flow. One without the other does nothing.
- A checklist (`type: "checklist"`) takes its settings and tasks in `draft.checklist`. See
  `onboarding-patterns.md`, section 4.
- Never publish. `create_flow` saves a draft and returns its ID and a `builder_url`. Keep the ID: the
  welcome message and the nudges need it for their `start_flow` buttons.

**Name pattern:** `Onboarding | <what it is>`, for example `Onboarding | Welcome`,
`Onboarding | Connect your data`, `Onboarding | Nudge: finish setup`,
`Onboarding | After first win: invite a teammate`.

**Steps.** Every step needs a fresh UUID as `cross_version_id`, and every step after the first must
be reachable from an earlier one through a `go_to_step` action. Content is `rich2`:

```json
{"type": "rich2", "children": [
  {"type": "heading2", "children": [{"text": "Welcome"}]},
  {"type": "paragraph", "children": [{"text": "Let's get you to your first result."}]}
]}
```

Use `paragraph` and `heading2` (never `p`, never `heading3`). Bold a UI label with `"bold": true` on a
text node.

- **Appearance:** `modal`, `bubble`, `tooltip` or `hidden`. There is no hotspot appearance.
- **Buttons** go in `buttons`; the behavior lives in `actions`. A button with only a `type` does
  nothing.
  `{"text": "Next", "appearance": "primary", "actions": [{"type": "go_to_step", "step_cvid": "<next>"}]}`
- **Action types:** `go_to_step` (`step_cvid`), `close_flow`, `navigate` (`url`, `navigate_target`),
  `start_flow` (`other_flow_id`, the ID of a flow that already exists), `set_attribute`
  (`attribute_fqn`, `attribute_operation`, `attribute_value` as a string).

## 2. Walkthrough step layout

1. **Intro:** `modal`. `heading2` with the task, one sentence on what the flow does, and anything to
   have ready. Primary button "Let's go" with a `go_to_step` to step 2. A walkthrough started by a
   button runs on whatever page the user is on, so unless the first click is in navigation that's on
   every page, put a `navigate` action first (`url`: the page's **path**, such as `/projects`, not
   the full address; `navigate_target: "same_tab"`), then the `go_to_step`. Never put a part that
   changes per account or record (a workspace name, an ID) in the path. If the path needs one, leave
   the `navigate` out and start with a tooltip on a menu item that is on every page, or ask the
   customer for a "current account" shortcut their app supports.
2. **One tooltip per click:** `tooltip` pointed at the element being clicked. Short copy: "Click
   **Connect** to add your data". Set `tooltip_placement` (`below`, `above`, `left`, `right`; never
   `top` or `bottom`) so it doesn't cover the element. Set `backdrop_mode: "highlight"` so users don't
   click away from the element. Leave `tooltip_target_blocked` off, so the click still reaches the
   element.
3. **Typing, then clicking a button:** a `tooltip` on the input that moves on when the user clicks
   the button that submits it (a trigger, section 3). Use a `bubble` with a "Next" button only when
   there is genuinely nothing to click.
4. **Done:** `modal`, `is_goal: true`. `heading2` saying what's done and one line on what to do next.
   Primary button "Finish" with `close_flow`.

**No Next-only bubbles for clicks.** A bubble with a "Next" button lets people click through without
doing the task, so finishing the walkthrough would no longer mean the user did it. If a step's
element can't be targeted (section 4), make it a bubble named `[Point in Builder] <step>` and list it
in the hand-off to change into a tooltip. Give that bubble a "Next" button with a `go_to_step` to the
following step: it's the only temporary exception, and without it the steps after it are unreachable
and the save is rejected.

**Page loads between steps.** When a click loads a new page, the next tooltip waits for its element
only as long as the theme allows (a few seconds on a new theme). List those steps in the hand-off so
the customer can preview them and, if the page is slow, raise the theme's wait time.

## 3. Moving between steps

- **User clicks the tooltip's own target:** put `"actions": [{"type": "go_to_step", "step_cvid": "<next>"}]`
  on the step itself. It fires when the target is clicked. No buttons needed.
- **Tooltip points at one thing but the user moves on by clicking another** (type a name, then click
  Create): point the tooltip at the input and add a trigger. Trigger conditions use the Builder
  format, not the predicate format of start conditions:

```json
"triggers": [{
  "condition": {"type": "element", "data_type": "string", "element_state": "click",
                "selector": {"type": "manual", "css": "<create button selector>", "minor_version": 2}},
  "actions": [{"type": "go_to_step", "step_cvid": "<next>"}]
}]
```

- **Wait for the next page:** the same trigger with `"element_state": "present"` and the next
  tooltip's selector. It moves on as soon as that element is on the page.

## 4. Element targeting (selectors)

The MCP can't click through the product, record elements or take screenshots. It can only target
with a **manual** selector: `css`, visible `text`, or both. In order of preference:

1. **A selector the customer gives you.**
2. **Borrow from a related published flow.** `get_flow_details` with `include_steps: true` on a flow
   that touches the same screens. Its tooltip steps carry `auto` selectors with an `auto_data` JSON
   string. Inside, find a `cssSelectors` entry in a group with `"cardinality": 1` (it matches exactly
   one element). From `notextGroups`, reuse that CSS alone as `{"type": "manual", "css": "..."}`.
   From `textGroups`, the CSS is unique only together with the text, so send both `css` and the
   step's visible `text`.
3. **Visible text** for a button or menu item whose label is unique on the screen:
   `{"type": "manual", "text": "Connect"}`. Ask the customer to confirm the exact label.
4. **Otherwise a `[Point in Builder]` bubble** (section 2). A tooltip with no selector is rejected
   (`interactive_selector_required`), so it can't be created now and pointed later.

Add `"minor_version": 2` to every manual selector you send (tooltip targets and triggers). Without
it, the selector searches only the main page, not iframes or shadow DOM. Selectors borrowed from a
published flow keep what they already have.

Never invent a class name or test ID. Never send `type: "auto"`, `auto_data` or screenshot fields;
they're rejected. Keep track of which method each step used, for the hand-off.

## 5. Start conditions

Conditions use the predicate format: `{"predicates": [ ... ]}`, combined with AND at the top level.
Use real names from `list_event_definitions` and `list_attribute_definitions`.

- An attribute: `{"type": "attribute", "fqn": "signed_up_at", "op": "within_days", "value": 7}`
- Did an event: `{"type": "event", "event_name": "<name>", "time_op": "any", "event_actor": "current_user"}`
- Never did an event: `{"type": "not_event", "event_name": "<name>", "time_op": "any", "event_actor": "current_user"}`
- Did an event more than a day ago: `{"type": "event", "event_name": "<name>", "time_op": "older_than", "relative_value": 1, "relative_unit": "day", "event_actor": "current_user"}`

The MCP can't count who matches a `not_event` rule: counting tools return 0 for it, and for an
`event` rule with `frequency_op: "eq"` and `count: 0`. Follow the "Has not done" counts rule in
`SKILL.md` (Step 5): size the audience by subtraction, never from that 0.

This skill doesn't set page limits. If the customer wants a draft limited to certain pages, give
them the Builder step: Start condition, then Current page, then URL contains. After that, never
replace the start condition with `update_flow`, or the page rule is lost.

## 6. Checking a draft

Call `get_flow_details` with `include_steps: true` and confirm:

- every step, selector, action, trigger and condition saved as sent (a single condition reads back
  wrapped in an `and` clause, and selectors gain `precision`; both are expected);
- every step after the first is reachable, and the last step of a walkthrough is the goal;
- every click step is a tooltip with a selector, or a `[Point in Builder]` bubble the customer agreed
  to;
- every tooltip has `backdrop_mode`, and every manual selector has `minor_version: 2`;
- every `start_flow` action holds the `other_flow_id` of an existing flow.
- the checklist has every task, each with its `completed_condition` and, where it starts something,
  its action (a condition sent as predicates reads back as a clause of conditions; that's expected).

`app_url` isn't returned by `get_flow_details`, so it can't be checked here; the preview in the
hand-off covers it. `update_flow` gives steps, buttons and actions new `id`s even when you send the
old ones; the `cross_version_id`s and `cvid`s stay the same, and they're what links steps together.

If a save fails, read the error, fix the draft and retry once. Common errors: `p` instead of
`paragraph`, a button with a `type` instead of `actions`, a `go_to_step` that points at a step you
didn't send, `top` or `bottom` as a tooltip placement.

## 7. Improving a copy of a live walkthrough

When the customer chose "improve as a separate draft" for a walkthrough that is already live:

1. `duplicate_flow` with the walkthrough's id as `source_flow_id` and a `name` that follows this
   skill's naming and ends in `(improved)`. It copies the **draft** into a new unpublished flow and
   never touches the original. If the original's `draft_dirty` is true, tell the customer the copy
   starts from the unpublished draft, not from what users see today.
2. `get_flow_details` on the copy with `include_steps: true`. It returns every step, and the
   `edited_at` that `update_flow` needs as `expected_edited_at`.
3. Look at each step's `selector`. One with `"type": "auto"` was recorded in the Builder, and
   `update_flow` refuses it (`interactive_selector_required`) even when it is sent back unchanged.
   - **Any step has an `auto` selector:** don't send `steps` at all. An `update_flow` without
     `draft.steps` keeps every step and its recorded target. Change the settings (step 4) and list
     the step changes the plan asks for (new text, added or removed steps) in the hand-off, for the
     customer to make in the Builder. Never swap a recorded target for a manual selector to get
     the write through.
   - **No step has one:** send the **whole** step list. `steps` is a full replacement, so a step
     you leave out is deleted. Send each step back as it was returned, with its `cross_version_id`
     and its manual selector, and change only what the plan says. A new or changed selector has to
     be manual (section 4).
4. The copy carries the original's settings. Set the start condition and frequency the plan says
   (section 5), so the copy and the original can't both start for the same users. A
   `start_condition` you send replaces the whole condition, so a rule you don't send again is
   removed. If the original's start condition holds a rule this skill doesn't write (a page rule,
   for example), leave the start condition alone and put the change in the hand-off.
5. Check the copy as in section 6, and say in the hand-off that the original must be unpublished
   when the copy goes live. The customer does both.

If `duplicate_flow` isn't available (a connector that hasn't been updated), build a new draft
instead and tell the customer the recorded element targets couldn't be carried over.

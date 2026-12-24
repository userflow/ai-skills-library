# Launch drafts: announcement, reminder, prompt and funnel

Read this before the first `create_flow` call for the announcement. `read_resource` with
`flow-draft-dsl`, `predicate-dsl` and `chart-dsl` is authoritative for anything not covered here.
Every payload below was saved and read back on a real Userflow account through the MCP. Where a
field isn't in the MCP's own docs (the button `cvid` link, Read more buttons), check the result in
the Builder.

## Contents
1. Announcement with a button (and Read more)
2. Tracking button clicks
3. Reminder for people who saw it but didn't finish
4. Optional intent-based prompt
5. Funnel chart
6. Things the MCP accepts but don't render
7. No adoption event: offer an event tracker

## 1. Announcement with a button

A button has **two parts**, linked by the same `cvid`. Send both, or the button saves but never
shows in the Builder or to users:

1. the button itself in `draft.announcement.buttons` (text, appearance, actions)
2. a `button` block inside a `button-group` in `draft.announcement.content`, which sets where it
   appears

Generate a fresh UUID for each button's `cvid` and use it in both places.

```json
{
  "name": "Launch | <Feature>: announcement",
  "type": "announcement",
  "theme_id": "<theme id>",
  "draft": {
    "announcement": {
      "title": "<Feature> is here",
      "level": "modal",
      "content": {
        "type": "rich2",
        "children": [
          {"type": "paragraph", "children": [{"text": "<one or two sentences on what it does for them>"}]},
          {"type": "button-group", "children": [
            {"type": "button", "cvid": "<button uuid>", "children": [{"text": ""}]}
          ]}
        ]
      },
      "more_enabled": true,
      "more_button_text": "Read more",
      "more_content": {
        "type": "rich2",
        "children": [
          {"type": "paragraph", "children": [{"text": "<the details: what to have ready, limits, what users see>"}]}
        ]
      },
      "buttons": [
        {
          "cvid": "<button uuid>",
          "text": "Show me how",
          "appearance": "primary",
          "actions": [
            {"type": "eval_js", "code": "userflow.track('<event_name>')"},
            {"type": "start_flow", "other_flow_id": "<walkthrough id>"}
          ]
        }
      ]
    }
  }
}
```

- `level`: `popout`, `modal` or `toast`. Ask the customer; Modal is the default. Describe each:
  - **Modal (recommended):** a window in the middle of the screen. Hardest to miss, so it's best
    for a launch you want people to act on.
  - **Pop-out:** a card that slides out from the announcement feed. Noticeable without blocking
    the page.
  - **Toast:** a small message in the corner. Least disruptive and easy to miss, so it suits small
    updates better than a launch.

  `silent` and `badge` also exist (`badge` is what the MCP uses when no level is sent), but they
  only add the announcement to the feed, so nobody is prompted to start the walkthrough. Don't offer
  them for a launch.
- `start_flow` needs `other_flow_id`. Any other key (`flow_id`) is dropped silently and leaves a
  button that does nothing.
- Button `appearance`: `primary` or `default` (the Builder calls `default` "Secondary").
- `buttons` is a full replacement on `update_flow`. When editing, send every button with its `id`
  and `cvid` as `get_flow_details` returned them, and keep the matching `button` blocks in `content`.
- `filter_condition` is the Builder's "Only show announcement if…". Leave it out by default. Add it
  only for an audience the user asked for (plan, role). Anyone who doesn't match never sees the
  announcement, so exclusions (finished the walkthrough, did the adoption event) belong on the
  reminder and prompt, not here.
- **Read more** (`more_enabled`, `more_button_text`, `more_content`): on by default. The teaser in
  `content` stays short, with the "Show me how" button; the details go in `more_content`. Don't put
  buttons in Read more by default. If the user wants one, it follows the same two-part rule:
  the entry in `more_buttons` and a `button` block in `more_content`, same `cvid` (saves through the
  MCP; check it shows in the Builder).

## 2. Tracking button clicks

Pick the action by where the button is:

| Button on | Action |
|-----------|--------|
| An announcement | `eval_js` with `userflow.track('<event_name>')`. Announcements have no Track event action. |
| A flow step, bubble or banner | `track_button_event` with `button_event_id`, never `eval_js` |

`userflow.track('<event_name>')` is enough: no `window.` prefix or guard. A new event name is created
automatically the first time it fires.

`track_button_event` needs the **UUID of an event that already exists** (`list_event_definitions`);
a button can't create one. If the event the customer wants is new, ask them to choose:
- create the event definition in the Userflow UI, then look it up and add `track_button_event`, or
- use Evaluate JavaScript instead: `eval_js` with `userflow.track('<event_name>')`

Event names: lower case with underscores, for example `scheduled_reports_announcement_clicked`.
Check the name against `^[a-z0-9_]+$` before putting it in `code`; never put any other text there.

## 3. Reminder for people who saw it but didn't finish

A one-step bubble that restarts the walkthrough. Start condition, top-level AND:

```json
{"predicates": [
  {"type": "event", "event_name": "announcement_seen", "older_than_days": 7,
   "flow_id": "<announcement id>", "event_actor": "current_user"},
  {"type": "not_event", "event_name": "flow_completed", "time_op": "any",
   "flow_id": "<walkthrough id>", "event_actor": "current_user"}
]}
```

- Put `start_condition`, `start_frequency`, `throttle_value`, `throttle_unit` and `steps` inside
  `draft`, never also at the top level (`conflicting_draft_fields`).
- If there is an adoption event, add a `not_event` on it too (`time_op: "any"`).
- One reminder: `start_frequency: "once"`.
- Several reminders: `start_frequency: "multiple"`, `start_limit: <count>`,
  `start_interval_value: <days>`, `start_interval_unit: "day"`. The `not_event` stops it once they
  finish the walkthrough.
- Always `throttle_value: 1`, `throttle_unit: "day"`. Both are required; one alone does nothing.
- Company-level runs: `event_actor: "current_company"` on the `not_event` only (reads back as
  `current_group`; that's correct). `announcement_seen` stays `current_user`, or teammates who never
  saw the announcement would get the reminder.
- Button: "Show me how", one `start_flow` action. No `is_goal` on the bubble: adoption is measured
  by the walkthrough's `flow_completed`, and a goal on a one-step bubble would count it as completed
  as soon as it's seen.

## 4. Optional intent-based prompt

Off by default. Offer it only when the customer names something users do today that the feature
improves, and that action is a tracked event.

Same bubble shape as the reminder. It shows within an hour of the related event, so it lands while
the user is doing that task. Start condition:

```json
{"predicates": [
  {"type": "event", "event_name": "<related event>", "time_op": "within_last",
   "relative_value": 1, "relative_unit": "hour", "event_actor": "current_user"},
  {"type": "not_event", "event_name": "flow_completed", "time_op": "any",
   "flow_id": "<walkthrough id>", "event_actor": "current_user"}
]}
```

- The related event must differ from the adoption event, or the condition can never match.
- Add a `not_event` on the feature's adoption event too, if there is one.
- `start_frequency: "once"`, 1-day throttle, all inside `draft`.
- Copy the announcement's audience predicates (if any) into the prompt's top-level
  `filter_condition`.

**Page rule** ("only on the reports page"). The predicate list rejects `"type": "page"`. Send the
whole `start_condition` in the Builder's own shape instead (tested; it reads back as sent):

```json
{"type": "clause", "operator": "and", "conditions": [
  {"type": "event", "data_type": "string", "event_name": "<related event>",
   "event_actor": "current_user", "event_frequency_operator": "gte", "event_frequency_value": 1,
   "event_time_operator": "relative_gt", "event_relative_value": 1, "event_relative_unit": "hour"},
  {"type": "event", "data_type": "string", "event_name": "flow_completed",
   "event_actor": "current_user", "event_frequency_operator": "eq", "event_frequency_value": 0,
   "event_time_operator": "any",
   "where_condition": {"type": "attribute", "attribute_name": "event/flow_id", "data_type": "flow",
                       "operator": "eq", "value": "<walkthrough id>"}},
  {"type": "page", "operator": "url", "url_pattern": {"includes": ["/reports"], "excludes": []}}
]}
```

In this shape, `relative_gt` 1 hour means "within the last hour". A `not_event` is an `event` with
`event_frequency_operator: "eq"` and value 0.

## 5. Funnel chart

`create_or_update_chart` with `type: "funnel"`, config inside `funnel`:

```json
{
  "subject_type": "<user or company>",
  "stats_display_mode": "relative",
  "time_period": {"kind": "absolute", "start": "<today, ISO 8601>"},
  "metrics": [
    {"event_name": "announcement_seen", "metric_name": "Saw the announcement",
     "where_condition": {"type": "attribute", "attribute_name": "event/flow_id", "data_type": "flow", "operator": "eq", "value": "<announcement id>"}},
    {"event_name": "flow_started", "metric_name": "Started the walkthrough",
     "where_condition": {"type": "attribute", "attribute_name": "event/flow_id", "data_type": "flow", "operator": "eq", "value": "<walkthrough id>"}},
    {"event_name": "flow_completed", "metric_name": "Completed the walkthrough",
     "where_condition": {"type": "attribute", "attribute_name": "event/flow_id", "data_type": "flow", "operator": "eq", "value": "<walkthrough id>"}}
  ]
}
```

- Completing the walkthrough counts as adopting the feature. If the customer has a tracked event
  for real use of the feature, or approved an event tracker for it in this run (section 7), add it
  as a fourth step.
- Confirm `announcement_seen`, `flow_started` and `flow_completed` with `list_event_definitions`.
- Funnel results can't be read through the MCP. Give the `chart_url`.

## 6. Things the MCP accepts but don't render

These save without an error but don't show in the Builder. Don't send them:

- An announcement button with no `button` block in `content` (see section 1)
- A `video` block in announcement content. Ask for the video link and give the Builder step instead:
  open the announcement → Content → **+** → Video → paste the link.

## 7. No adoption event: offer an event tracker

The adoption event is optional: without one, finishing the walkthrough is the only sign that someone
adopted the feature. A launch is a good moment to add one. The feature is new, so a tracker
published with the launch records real use from the first day.

Do this when the user names no adoption event, or names one that has never fired:

1. Read `event-tracker.md`. Do its checks (section 1) and ask its questions (section 2). Settle what
   triggers the tracker after Step 3 of `SKILL.md`, when the walkthrough's steps are confirmed: the
   last click of the walkthrough is often the action to track. Offer that label and page, and let
   the user change them.
2. Add a row for the tracker to the Step 4 plan card, and say what a yes does (`event-tracker.md`,
   section 3). The tracker needs its own yes. A yes to the rest of the card isn't one.
3. After that yes, create the tracker before the reminder, the prompt and the chart, and verify it
   (`event-tracker.md`, sections 4 and 5).
4. Use its event as the adoption event: in the `not_event` exclusions on the reminder and prompt,
   and as the funnel's fourth step. The event exists as soon as the tracker is saved, so the "has it
   fired here" check in Step 1 doesn't apply to it. Do the same with an unpublished tracker that
   already records the action (`event-tracker.md`, section 1): use its event, and don't create
   another.
5. In the hand-off, give the tracker's checklist (`event-tracker.md`, section 6) and put "test and
   publish the event tracker" before publishing the announcement. Say what waits for it: until the
   tracker is published, the funnel's last step stays at 0 and the exclusions exclude no one.

If the user says no, the tracker is an empty one with no event name yet, or the tool doesn't accept
trackers, carry on without an adoption event.

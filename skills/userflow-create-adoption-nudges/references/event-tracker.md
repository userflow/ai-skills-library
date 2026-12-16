# Drafting an event tracker for a feature that isn't tracked

Read this when the tracking check in Step 1 finds a feature with no event, or an event that has
never fired in the chosen environment. An event tracker is a no-code Userflow item that records an
event in the user's browser when a condition is met, such as a click on a button. For the full
schema, `read_resource` with `flow-draft-dsl` (section "Tracker drafts") is authoritative.

## Contents
1. Check before offering
2. What to ask
3. Show the plan and get a yes
4. Create the draft
5. Verify
6. Hand off

## 1. Check before offering

**Right environment?** Count the active event over the last 30 days first. If it's 0, say this
environment has no recent activity and ask whether to switch (usually to production) before you
offer any tracker.

**Is it a feature?** If the customer names a page visit or the active event itself, say that it
doesn't show real use of a feature, and ask which action does. Don't offer a tracker for it as it is.

A second event for the same action splits the data, so rule these out too:

- **A similar event already exists.** Show the closest names from `list_event_definitions` and ask
  whether one of them is this feature. If it is, use it and don't draft a tracker.
- **The product already sends it**, or could: from code (Userflow.js or the API) or an integration.
  Ask. A tracker sees only the browser and records only the event's name. If the action has no click
  or page to watch (a nightly sync), or they need values on the event (a report type, an amount),
  suggest sending it from code instead.
- **A tracker already exists.** `list_flows` with `types: "tracker"`, then `get_flow_details` with
  `env_id`, and read `draft.tracker.event_name`. The list doesn't show the event, and tracker names
  can mislead, so open them all when there are about 20 or fewer. With more, open the ones whose name
  fits and tell the user you checked by name. If one records this action but
  `version_info.published_version_id` is null here, don't create another. Give its Builder link (same
  pattern as a flow), say it isn't published in this environment, name anything that looks off (no
  page condition, an old selector), and give the checklist in section 6.

**The event exists but has never fired here.** Run the same all-time query in their other
environments. If it fires there, something already sends it: the tracker isn't published here, or the
code isn't live here. Say which environment has it, and don't offer a tracker. If it has fired
nowhere, offer a new tracker for that event name only
if the user confirms nothing else sends it; otherwise each use would count twice once the other
source starts.

## 2. What to ask

Ask for all untracked features in one message. For each one the user wants tracked:

- **The action that proves real use**, such as clicking **Export** in the export window. Ask for the
  last click: a button that only opens a form counts people who never finish. Opening a
  page isn't use, unless people can only reach that page by finishing the action (a "Report sent"
  page).
- **How to find it on the page:** the button's visible label, or a CSS selector from their
  developers (a test id is best), and the page address it's on. Ask whether the address continues
  after that part (`/reports/123`): if so use `/reports*`, otherwise `/reports`.

Use only labels, selectors and addresses the user gives you. Never guess one, and never take one
from a help article without asking the user to confirm it. If they don't know, draft an empty
tracker (section 4) and they pick the element in the Builder.

**Name the event** in the style of the account's own events (often `noun_verbed`, such as
`report_exported`). It must not match a name already in `list_event_definitions` unless the user
chose to reuse that event, and it can't be one of Userflow's own event names. Allowed: letters,
digits, spaces and `_ - : / . | # ( )`, at most 255 characters.

## 3. Show the plan and get a yes

✋ Show one row per tracker: feature, tracker name, event name (new or existing), what triggers it,
which page. For an empty tracker, write "you pick it in the Builder" for the event, trigger and page.
Say what a yes does:

- It saves an **unpublished draft** tracker. Nothing is recorded until the user publishes it.
- A new event name is also added to the account's event list straight away, for every environment.
  This skill can't remove it.
- The number of event trackers depends on their Userflow plan.

Create only the trackers the user says yes to. A yes to a nudge, or to the ranking, isn't a yes to a
tracker.

## 4. Create the draft

`create_flow` with the label or selector, and the page, the user gave:

```json
{
  "name": "Track | Reports: report exported",
  "type": "tracker",
  "draft": {
    "tracker": {
      "event_name": "report_exported",
      "condition": {
        "type": "clause",
        "operator": "and",
        "conditions": [
          {"type": "element", "element_state": "click",
           "selector": {"type": "manual", "css": "[data-testid='export-report']"}},
          {"type": "page", "operator": "url",
           "url_pattern": {"includes": ["/reports*"], "excludes": []}}
        ]
      }
    }
  }
}
```

- To match on the visible label, use `"selector": {"type": "manual", "text": "Export"}`. If the same
  label appears more than once on the page, ask for a selector instead.
- **Always include the page condition** when you know the page. Without one the tracker runs on
  every page of the product, which can slow it down.
- One "and" clause takes at most one click and one page condition. Put several pages in `includes`.
- Event and segment conditions aren't allowed in a tracker.
- `event_name` and `condition` are both required whenever you send `draft.tracker`, also in
  `update_flow`: it replaces the whole tracker.
- **No label or selector yet:** send only `name` and `type: "tracker"`, with no `draft`. The tracker
  starts empty, and the event isn't created until the user sets it in the Builder.
- If the call is refused because of the plan's limit, say so and stop. Don't try
  another route or suggest removing their other trackers.

Never publish it: don't call `set_flow_publication`.

## 5. Verify

Read each tracker back with `get_flow_details`: `draft.tracker.event_name` and the condition match
the plan, and `version_info.published_version_id` is null. For a new event, confirm it's now in
`list_event_definitions`.

## 6. Hand off

Leave the feature out of this run's ranking, nudges and funnels, even after the tracker is drafted:
it has no data yet. If no feature is tracked, stop here: there's nothing to rank. Say so, and give
the checklist below.

In the final report, list each tracker with its `builder_url` and this checklist:

- Open the tracker in the Builder and check the element (or pick it, for an empty tracker)
- Click **Test tracker** and do the action in your product, until it shows "Tracked 1 time"
- Publish it in this environment
- Run this skill again about 30 days after publishing

Also say:

- **It records from the day it's published, not before.** Customers who used the feature earlier
  look like non-users until they use it again. That's why to wait before nudging: a nudge drafted on
  day one would reach people who already use the feature.
- On a company-level run, once it's live, check that the event counts with
  `measurement: "unique_companies"` before trusting company numbers.

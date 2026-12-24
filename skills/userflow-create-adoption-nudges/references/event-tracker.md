# Drafting an event tracker for something that isn't tracked

Read this when the skill needs an event for a feature, a step or a first win, and there is none, or
the event has never fired in the chosen environment. An event tracker is a no-code Userflow item
that records an event in the user's browser when a condition is met, such as a click on a button.
For the full schema, `read_resource` with `flow-draft-dsl` (section "Tracker drafts") is
authoritative.

This file is the same in every skill that has it. What the skill does with the new event afterwards
is in its `SKILL.md`.

## Contents
1. Check before offering
2. What to ask
3. Show the plan and get a yes
4. Create the draft
5. Verify
6. Hand off

## 1. Check before offering

**Right environment?** Count an event that shows people using the product over the last 30 days
first: the skill's own active or signup event if it has one, otherwise `page_viewed`. If it's 0, say this environment has no
recent activity and ask whether to switch (usually to production) before you offer any tracker.

**Is it a real action?** If the customer names a page visit, or an event that only shows someone is
active, say that it doesn't show real use, and ask which action does. Don't offer a tracker for it
as it is.

A second event for the same action splits the data, so rule these out too:

- **A similar event already exists.** Show the closest names from `list_event_definitions` and ask
  whether one of them is this action. If it is, use it and don't draft a tracker.
- **The product already sends it**, or could: from code (Userflow.js or the API) or an integration.
  Ask. A tracker sees only the browser and records only the event's name. If the action has no click
  or page to watch (a nightly sync), or they need values on the event (a report type, an amount),
  suggest sending it from code instead.
- **A tracker already exists.** `list_flows` with `types: "tracker"`, then `get_flow_details` with
  `env_id`, and read `draft.tracker.event_name`. The list doesn't show the event, and tracker names
  can mislead, so open them all when there are about 20 or fewer. With more, open the ones whose name
  fits and tell the user you checked by name. If one records this action but
  `version_info.published_version_id` is null here, don't create another. Give its Builder link
  (`https://userflow.com/app/<company slug>/flows/<id>/builder`, with the slug from
  `describe_session`), say it isn't published in this environment, name anything that looks off (no
  page condition, an old selector), and give the checklist in section 6.

**The event exists but has never fired here.** If an unpublished tracker already records it, the
rule above applies and this one doesn't. Otherwise run `query_usage_metrics` on it, all time, in
their other environments. If it fires there, something already sends it: the tracker isn't published here, or the
code isn't live here. Say which environment has it, and don't offer a tracker. If it has fired
nowhere, offer a new tracker for that event name only
if the user confirms nothing else sends it; otherwise each use would count twice once the other
source starts.

## 2. What to ask

Ask about everything that's untracked in one message. For each one the user wants tracked:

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

✋ Show one row per tracker: what it tracks (the feature or step), tracker name, event name (new or
existing), what triggers it, which page. For an empty tracker, write "you pick it in the Builder"
for the event, trigger and page. Say what a yes does:

- It saves an **unpublished draft** tracker. Nothing is recorded until the user publishes it.
- A new event name is also added to the account's event list straight away, for every environment.
  This skill can't remove it.
- The number of event trackers depends on their Userflow plan.

Create only the trackers the user says yes to. A yes to anything else in the skill (a plan, a
ranking, another draft) isn't a yes to a tracker.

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
- **If the tool doesn't accept trackers** (`type: "tracker"` or `draft.tracker` is refused as
  unknown, which happens on a connector that hasn't been updated), don't try another route. Give the
  link to [No-code event tracking](https://help.userflow.com/docs/no-code-event-tracking) so the
  customer can create it in Userflow, and carry on as the skill says for an untracked event.

Never publish it: don't call `set_flow_publication`.

## 5. Verify

Read each tracker back with `get_flow_details`: `draft.tracker.event_name` and the condition match
the plan, and `version_info.published_version_id` is null. For a new event, confirm it's now in
`list_event_definitions`.

## 6. Hand off

In the final report, list each tracker with its `builder_url` and this checklist:

- Open the tracker in the Builder and check the element (or pick it, for an empty tracker)
- Click **Test tracker** and do the action in your product, until it shows "Tracked 1 time"
- Publish it in this environment

Also say:

- **It records from the day it's published, not before.** People who did the action earlier look
  like they never did, until they do it again.
- **Until it's published, the event never fires.** Anything that waits for the event (a rule, a
  checklist task, a chart step) stays empty, so the tracker is published first.
- If the skill counts per company, once the tracker is live check that the event counts with
  `measurement: "unique_companies"` before trusting company numbers.

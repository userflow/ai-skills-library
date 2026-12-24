# Userflow MCP reference — announcements

Exact tool calls and JSON shapes for this skill. The running session also has the live Userflow
resources — read `flow-draft-dsl` and `predicate-dsl` via `read_resource` if you need the full
spec. This file captures the specific decisions this skill makes.

## Environment

Tools that read or publish in an environment need an `env_id`: without one the call fails with
`environment_required`. Resolve it once via `describe_session` and pass it on every call that accepts
it. `create_flow` and `list_flows` don't take one: a draft belongs to the whole account, and only
publishing is per environment.

## Notification level mapping

The announcement's prominence is the `level` field on `draft.announcement`:

| User-facing term | `level` value | Behavior |
|------------------|---------------|----------|
| Silent | `silent` | No unread badge; only seen when the user opens the Resource Center |
| Badge (default) | `badge` | Unread counter on the Resource Center launcher |
| Boosted → Pop-out | `popout` | Speech bubble from the launcher; moderate attention |
| Boosted → Modal | `modal` | Center-screen overlay, dims background; highest attention |
| Boosted → Notification | `toast` | Slides in from a corner; brief, low-friction |

Optional level-specific fields (only set if the user asks): `toast_auto_dismiss` (seconds),
`toast_width` (200–600), `modal_width` (100–1000).

## Content: rich2 (never HTML)

`draft.announcement.content` (and `more_content`) must be a **rich2** document. Do **not** pass an
HTML string like `"<p>…</p>"`.

```json
{
  "type": "rich2",
  "children": [
    { "type": "heading2", "children": [{ "text": "New dashboard filters" }] },
    { "type": "paragraph", "children": [{ "text": "You can now filter by region and plan." }] }
  ]
}
```

Block types: `paragraph`, `heading1`, `heading2` (there is no `heading3`; it's rejected), `quote`,
`ordered-list`, `unordered-list`, `list-item`, `link`, `button-group`, `button`. Inline marks: `bold`, `italic`, `underline`, `code`,
etc. (`image`/`video` blocks exist but image handling is out of scope for this skill.)

For long copy, you can split with `more_enabled: true` + `more_button_text` + `more_content`.

## Creating the announcement

```json
{
  "name": "New dashboard filters",
  "type": "announcement",
  "draft": {
    "announcement": {
      "title": "New dashboard filters",
      "level": "modal",
      "content": {
        "type": "rich2",
        "children": [
          { "type": "paragraph", "children": [{ "text": "Filter dashboards by region and plan." }] }
        ]
      }
    }
  },
  "filter_condition": {
    "predicates": [
      { "type": "attribute", "fqn": "group/subscription_state", "op": "eq", "value": "active" }
    ]
  }
}
```

- Omit `filter_condition` entirely for an "everyone" audience.
- `create_flow` **never publishes** — it saves a draft and returns a Builder URL. Surface that URL
  to the user.
- Optional CTA buttons go under `draft.announcement.buttons` (max 10), e.g.
  `{ "text": "Open dashboard", "appearance": "primary", "actions": [{ "type": "navigate", "url": "/dashboards", "navigate_target": "same_tab" }] }`.
- Other optional fields on `draft.announcement`, set only if the user asks: `reaction_enabled`,
  `comments_enabled` and `confetti_enabled` (booleans), `more_buttons` (buttons under the Read more
  content), `time` (the date shown on the announcement, ISO 8601) and `distribution_site` (also list
  it on the account's hosted announcements site).

## Targeting (`filter_condition`)

Predicates are a non-empty JSON array; root entries are AND-combined. Use a `clause` object with
`"operator": "or"` for OR logic.

**Always resolve real identifiers first:**
- `list_attribute_definitions` → valid attribute FQNs and their `data_type`. Company attributes use
  the `group/` prefix (e.g. `group/plan`); company-membership uses `group_membership/`.
- `list_event_definitions` → valid `event_name` values.
- `list_segments` (`subject_type: user`) → existing segment IDs for `{ "type": "segment", "segment_id": "…" }`.

Operators by data type (the live `predicate-dsl` resource has the full table):

- string → `eq, ne, contains, not_contains, starts_with, ends_with`
- number → `eq, ne, gt, gte, lt, lte, between` (with `value2`)
- boolean → `true, false` (no `value`), `eq, ne`
- datetime → `within_days` (in the last N days) or `older_than_days` (more than N days ago), value =
  a positive integer; or `after_date`, `on_date`, `before_date`, value = a date with **no time**
  (`"2026-01-01"`). A value with a time (`"2026-01-01T00:00:00Z"`) is accepted and then matches
  nobody. Plain comparisons (`eq`, `gt`, `lt` and so on) are rejected on a datetime.
- list → `includes_any, includes_all, excludes_any, excludes_all` (with `values`)
- every type → `empty`, `not_empty` (no `value`)

A rule only matches records that have a value: `older_than_days` leaves out users with no date at
all (add an `empty` rule in an OR group to include them), while `not_contains` and `ne` do match
users with no value.

A friendly label the user gives you ("paid", "active", "enterprise") almost never maps 1:1 to a
stored value. Resolve it: e.g. "active customers" is usually the company attribute
`group/subscription_state = active` (not a made-up `group/plan`); "enterprise" is usually a specific
`group/plan_id` value you may need to discover via `list_companies`. Look up the real FQN and value,
then echo the interpreted audience back before finalizing.

Common patterns:

```json
// Active (subscribed) customers — company attribute, evaluated per user's company
[{ "type": "attribute", "fqn": "group/subscription_state", "op": "eq", "value": "active" }]

// Inactive users (no session in 30 days)
[{ "type": "attribute", "fqn": "last_seen_at", "op": "older_than_days", "value": 30 }]

// Haven't completed a specific flow, ever
[{ "type": "not_event", "event_name": "flow_completed", "time_op": "any", "flow_id": "<flow uuid from list_flows>" }]

// EU region OR US region (OR group)
[{
  "type": "clause", "operator": "or",
  "predicates": [
    { "type": "attribute", "fqn": "group/region", "op": "eq", "value": "eu" },
    { "type": "attribute", "fqn": "group/region", "op": "eq", "value": "us" }
  ]
}]
```

Mind data types — string `"true"` ≠ boolean `true`, and that mismatch silently matches no one.
Always echo the interpreted audience back to the user in plain English before finalizing.

`get_flow_details` shows a saved condition in the Builder's own format, not this one: `within_days`
30 comes back as `relative_gt` with `"30"`, and `fqn` as `attribute_name`. That is the same rule
(within the last 30 days), so don't "correct" it.

## Resource Center readiness check (informational)

```
list_flows(types: "resource_center", state: "published")
```

If this returns nothing, no published Resource Center exists — announcements (even Modal/Toast) won't
surface. `list_flows` isn't scoped to an environment, so a resource center it returns may be live
only in another one: `get_flow_details` with the `env_id` shows a `flow_envs` entry with a
`published_version_id` when it is live here. The same call returns its blocks: the Announcements
block is the entry in `draft.resource_center.blocks` with `"type": "announcements"`. This is informational only; mention it once and let the
user proceed.

## Publishing (two-step confirm)

`set_flow_publication` requires an explicit confirm handshake:

1. First call — **omit** `confirm` (or `false`). You get a `confirmation_required` payload
   describing what will change, with the draft's `edited_at` (in `draft_version_to_publish`).
2. Second call — `confirm: true` to actually publish, with `expected_edited_at` set to that
   `edited_at` (also returned by `get_flow_details`). It pins the version that goes live; if the
   draft changed since, the call is refused with `stale_flow`, so read it again and re-confirm.

```json
// step 1
{ "action": "publish", "flow_id": "<flow-uuid>", "env_id": "<env-uuid>" }
// step 2
{ "action": "publish", "flow_id": "<flow-uuid>", "env_id": "<env-uuid>", "confirm": true,
  "expected_edited_at": "<edited_at from step 1>" }
```

Only do step 2 after the user has said yes to publishing. Use `action: "unpublish"` (same handshake,
no `expected_edited_at` needed) to take it back down.

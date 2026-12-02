# Track results every week

Read `SKILL.md` first for the terms, the counting method and the event rules.

This mode has three parts: build the dashboard, run the weekly check, and compare before and after a
change. The weekly check and the comparison only read.

## Part A: Build the dashboard

### A1. Get what you need

- The First Strike event, the KUI event and the green and yellow steps. Use the "Onboarding
  definitions" block, or read `Onboarding | Activated users` with `list_segments`
  (`include_conditions: true`) and the two path charts with `list_charts`
  (`include_full_config: true`).
- The event that marks signup. Look in `list_event_definitions` for a signup or account-created
  event and confirm it has fired.

### A2. ✋ Approval point: the dashboard plan

Show the customer the charts and the dashboard below, marking any that will be skipped and why, and
wait for a yes. Nothing is published.

| Chart name | Type | What it shows | Skipped when |
| --- | --- | --- | --- |
| `Onboarding \| New users per week` | usage, `bar_chart`, `interval: "week"` | Signup event, `unique_users` | No signup event is tracked |
| `Onboarding \| Reached first win` | usage, `line_chart`, `interval: "week"` | First Strike event, `unique_users` | Never |
| `Onboarding \| Reached repeat use` | usage, `line_chart`, `interval: "week"` | KUI event, `unique_users` | The KUI isn't tracked yet, or it is the First Strike event repeated (the chart would match the one above) |
| `Onboarding \| Path to first win` | funnel | Signup event, the green steps in order, then the First Strike | Never (already created in the shortest path mode) |
| `Onboarding \| Steps after first win` | usage, `line_chart`, `interval: "week"` | One line per tracked yellow step | No yellow step is tracked |

**With no signup event,** say plainly what changes: the dashboard has no new users chart, the funnel
starts at the first green step instead of at signup, and the weekly summary reports new users from
the signup attribute instead. Recommend tracking a signup event and running this part again; it then
adds the chart and the funnel's first step.

Say also: the repeat use chart counts users who did the KUI event in each week; the threshold from
the definitions is applied in the `Onboarding | Activated users` segment, not in the chart.

### A3. Create the charts

1. `list_charts` with `include_full_config: true`. Any chart whose name starts with `Onboarding |`
   is updated, not duplicated.
2. If `Onboarding | Path to first win` or `Onboarding | Steps after first win` is missing, create it
   as in `references/straight-line.md` section 9. If a signup event is now tracked and the funnel has
   no `Signup` step, add it as the first step, keeping the existing metric IDs.
3. `create_or_update_chart` for each usage chart in the table (the configuration goes inside `usage`;
   set `visualization` explicitly). Use `time_period: {"kind": "past", "unit": "week", "count": 8}`.
   To leave out internal users, add a `condition_predicates` attribute rule (usage charts accept
   attribute, clause and segment filters, not event filters).

### A4. Create the dashboard

`create_or_update_dashboard`: name `Onboarding | Weekly scorecard`, the chart IDs as `panels`,
`time_period: {"kind": "past", "unit": "week", "count": 8}`, and a short description. If a dashboard
with that name exists, update it and pass its current panel layout back from `get_dashboard_data`.

Tell the customer: funnel results open in Userflow and can't be read by this skill, and the number of
PQLs appears in the weekly summary, not on the dashboard, because a chart can't apply the PQL
definition. Time to first win comes from the shortest path report.

## Part B: The weekly check

This check only reads. It never creates, edits or publishes anything, and it asks a person nothing
unless something it needs is missing.

### B1. Recover the setup

- `list_segments` with `include_conditions: true`: `Onboarding | Activated users` gives the First
  Strike, KUI and setup events and the KUI threshold, and `Onboarding | PQLs` the ideal customer
  attributes.
- `list_charts` with `include_full_config: true`: `Onboarding | Path to first win` gives the green
  steps in order (step names starting `Green`) and confirms which event is the First Strike (the step
  named `First win`).

If the activated users segment is missing, stop and say to run define success first. If the funnel
is missing, run everything except the biggest drop-off and say to run the shortest path mode.

### B2. Measure

Use `list_users` totals, internal users left out, and the signup attribute. Build activation and PQL
counts from the segments' own conditions as predicates, not by passing the segment, so their time
windows can be shifted for the last week column.

**How the Last week column works.** It shows what the same measure would have read a week ago, so
both columns compare users at the same age. Take the This week predicates and:

- move the signup window 7 days further back (signed up 7 to 14 days ago becomes 14 to 21 days ago);
- count events at any time only if they happened more than 7 days ago (`older_than_days: 7`);
- move every "in the last N days" window back 7 days (`within_days: 14` becomes `within_days: 7`
  with `within_days2: 21`).

| Metric | This week |
| --- | --- |
| New users | Signed up in the last 7 days. Last week: 7 to 14 days ago. |
| First win rate | Of users who signed up 7 to 14 days ago, the share who did the First Strike at any time. Each has had between 7 and 14 days. |
| Activation rate | Of users who signed up 14 to 28 days ago, the share who meet the activated users conditions. |
| PQLs | Of users who signed up 14 to 28 days ago, the number who meet the PQL conditions. |
| Biggest drop-off | Of users who signed up 7 to 14 days ago, the count who did each tracked green step and the First Strike. The step with the largest percentage drop from the step before. |

Follow the small and empty group rules in `SKILL.md`. If an event has less than 6 weeks of history,
show This week only and write "Not enough history yet" for Last week. If the First Strike or KUI is a
stand-in, say so next to the figure.

### B3. Write the summary

A table with Metric, This week, Last week, Change. Then:

- **Focus on this first:** one sentence on the step with the biggest drop-off, and a Why in plain
  words.
- **What to do:** point to the `userflow-onboarding-builder` skill for that step.
- **Roughness note** if any group was small or any event is new.

If a team chat tool is connected and the customer named a channel, offer to post the summary there.
Post only if the customer said to. In an unattended run with no channel named, show the summary and
stop.

State at the end of every run that the check only reports. A person decides what to build or
publish.

## Part C: Compare before and after a change

Use this at least 3 weeks after the customer publishes onboarding changes.

1. Ask for the date the changes were published, and work out how many days ago that was. If it was
   less than 21 days ago, say to wait until 21 days after publishing, and why: the users who signed
   up after the change need at least a week to reach the first win.
2. After group: users who signed up in the 14 days after the publish date. Before group: users who
   signed up in the 14 days before it. Leave out internal users.
3. For each group, the share who did the First Strike. Count the after group's events at any time,
   and the before group's only if they happened more than 14 days ago, so both groups have had the
   same number of days.
4. If either group has fewer than 30 users, say the figures are rough. Once 35 days have passed, the
   comparison can use 28-day groups instead, with the before group's events counted only if more than
   28 days ago.
5. Report both groups, their sizes and the difference. Say what could also explain it: a change in
   where users come from, a pricing change, a season. This shows a difference, not a cause.

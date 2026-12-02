# Find the shortest path to first value

Read `SKILL.md` first for the terms, the counting method and the event rules.

The result of this mode: a Straight Line report. It lists every step from signup to the First Strike,
sorts each one green, yellow or red, and ends with the top three changes. After the customer approves
the sorted steps, it saves them in Userflow as two charts. Nothing else in the account changes.

## 1. Get the definitions

Use the "Onboarding definitions" block from the conversation. If it isn't there, read the segment
`Onboarding | Activated users` with `list_segments` and `include_conditions: true`, and the chart
`Onboarding | Path to first win` with `list_charts` and `include_full_config: true` if it exists. The
funnel's last step is the First Strike. If only the segment exists, it holds the First Strike and any
setup event as "at any time" rules and the KUI as the rule with a count; ask the customer to confirm
which "at any time" event is the First Strike. If neither exists, run the define success mode first
(`references/define-success.md`).

## 2. List the steps

Ask the customer to list the steps a new user takes from signup to the first win, as they know
them (create a project, connect a source, invite a teammate, and so on). Include steps that are only
screens or forms, not just tracked events.

To add steps the customer may not know about, look at real behavior:

1. `list_users` with the signup attribute `within_days: 30` and an event predicate on the First
   Strike at any time, ordered by the signup attribute, `limit: 20`.
2. For each, `get_user_events` with `limit: 100`. Events come newest first. If the oldest event
   returned is still after the user's signup date, fetch the next page with `after` (at most two more
   pages). If the signup date still isn't reached, skip the user and count them as skipped.
3. Keep product events that at least half of the sampled users did before their First Strike
   (leave out Userflow's own events). Offer them to the customer as possible steps.

Use these only to find step names and order. Never show user names, emails or IDs in the report.

Match each step to a tracked event with `list_event_definitions`. A step with no event is kept in
the report, marked "Not measurable: no tracked event", and sorted by judgement, labelled "My
assumption". Confirm the final list of steps with the customer before measuring.

If the First Strike is a stand-in, or has less than 30 days of history, say so at the top of the
report: reach and drop-off will be low or empty until it has about 30 days of history, so the sort
leans on judgement for now.

## 3. Measure how far new users get

Cohort: users who signed up in the last 30 days, leaving out internal users. If the cohort has
fewer than 30 users, widen it to 90 days and say so. If it is still zero, say there are no new users
to measure yet, skip to section 5 and sort every step by judgement.

For each measurable step:

1. Count cohort users who did the step at any time (cohort rules plus a positive `event` predicate
   with `time_op: "any"`).
2. Reached: that count divided by the cohort size, as a percentage.
3. Drop-off from the previous step: the previous step's count minus this step's count, divided by the
   previous step's count. If the previous step's count is zero, write "No users reached the previous
   step" instead.

If a step's event has less history than the cohort window, mark its figures "Not enough history yet"
instead of showing a number that only counts part of the window.

Say once that this counts who did each step, not the order they did it in, so it is an
approximation of a funnel.

## 4. Check the content users already see

1. `list_flows` with `state: "published"` and `types: "flow,checklist,launcher,banner,announcement"`.
2. `get_flow_details` for each; keep those whose `start_frequency` is not `never` (they start on
   their own).
3. `query_flow_metrics` for those flows over the last 30 days: views, completions and completion
   rate.

Use this to spot red steps: content that starts on its own for new users, is unrelated to the first
win, and has low completion. List what you find; don't edit or unpublish it. If there are more than
five auto-starting items, suggest the `userflow-optimize-autostart` skill, if the customer has it.

## 5. Sort every step

- **Green:** the user cannot reach the First Strike without it, or users who skip it rarely get
  there. Keep it. Why: it carries the user toward the first win.
- **Yellow:** useful, but a user can get the first win without it (a profile photo, a deeper
  setting, a second integration, a feature tour). Delay it until after the First Strike. Why: each
  extra step before the first win costs some users, and the first win is what makes later steps
  worth doing.
- **Red:** friction with no value for the user (a long optional form, a forced product tour, a
  duplicate confirmation, a pop-up unrelated to the first win). Remove it. Why: it adds time to
  first win and gives nothing back.

Label every sort "From your data" (reach and drop-off support it) or "My assumption" (judgement
only).

## 6. Estimate time to first win

Use the users sampled in section 2 who weren't skipped. For each, read the signup attribute and the
time of their first First Strike event from the events already fetched. Report the median time from
signup to first win, the number of users used, and the number skipped. If more than a quarter were
skipped, say the median leans toward less active users, because the skipped users had the longest
event histories. Say it is a sample, not every user.

This sample is the only time-to-first-win figure in the playbook. The weekly check doesn't repeat it,
because it takes around 30 lookups; run this mode again to refresh it.

## 7. Write the report

1. **The path:** a table with columns Step, Reached (percent of new users), Drop-off from previous
   step, Colour, Why, Evidence.
2. **Time to first win:** the sample median, the sample size and the number skipped.
3. **Top three changes**, ranked, each with the step, the change (keep and strengthen, delay, or
   remove), the Why, and what you expect it to do to time to first win, labelled "My assumption".
   Rank order: the biggest drop-off on a green step first, then red steps that the most users
   see, then yellow steps that sit before the first win.
4. **Focus on this first:** one sentence naming the single most important change and why.
5. **What the data couldn't show:** steps with no tracked event, events with too little history (and
   the date to re-run), small groups, anything rough.

Credit *Product-Led Onboarding* and *The ProductLed Playbook* once, near the top.

## 8. ✋ Approval point: save the path in Userflow

Ask the customer to approve or change the colour of each step. Then say what a yes creates, and that
it lets a new conversation (the Builder or the weekly check) pick up the steps without this one:

- `Onboarding | Path to first win`, a funnel chart: the signup event if one is tracked, each tracked
  green step in order, then the First Strike.
- `Onboarding | Steps after first win`, a usage chart: one line per tracked yellow step, showing how
  many users do it each week. Skip it if no yellow step is tracked.

Steps with no tracked event can't be saved in a chart; say which ones stay only in the definitions
block.

## 9. Create the two charts

1. `list_charts` with `include_full_config: true`. Update a chart with the same name instead of
   creating a duplicate.
2. `create_or_update_chart` for the funnel: `type: "funnel"`, with `funnel` holding
   `subject_type: "user"`, `time_period: {"kind": "past", "unit": "day", "count": 30}`, internal users
   left out with `condition_predicates`, and `metrics` in order. Label each step in `metric_name` so
   it can be read back:
   - `Signup` for the signup event (leave it out if no signup event is tracked; the funnel then
     starts at the first green step);
   - `Green 1: <step>`, `Green 2: <step>` and so on;
   - `First win` for the First Strike, or `First win (stand-in)`.
3. `create_or_update_chart` for the yellow steps: `type: "usage"`, with `usage` holding
   `visualization: "line_chart"`, `interval: "week"`,
   `time_period: {"kind": "past", "unit": "week", "count": 8}`, internal users left out, and one
   metric per tracked yellow step with `measurement: "unique_users"` and
   `metric_name: "Yellow: <step>"`.
4. Read both back with `list_charts` and confirm the steps and labels saved in order.

Then update the "Onboarding definitions" block with the green and yellow steps and the chart names.

## 10. Next step

Build the changes with the `userflow-onboarding-builder` skill, or set up weekly tracking
(`references/weekly-tracking.md`).

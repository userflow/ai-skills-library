# Define success

Read `SKILL.md` first for the terms, the counting method and the event rules.

The result of this mode: a First Strike, a Key Usage Indicator, activation criteria and a PQL
definition, each with a reason, plus two segments created after approval.

## 1. Ask the customer four things, in one message

1. What is the one thing a new user has to do to get real value from your product?
2. Is there a setup step that has to happen first (connect data, install something, invite a
   teammate)?
3. Which attributes describe your ideal customer (plan, company size, role, industry)?
4. Which event shows someone is actively using the product (used for the retention check below)?

Treat the answers as the customer's assumptions. The data check in step 4 tests them.

## 2. Map the answers to real events

1. `list_event_definitions`, then remove Userflow's own events (rule in `SKILL.md`).
2. For each candidate event, run `query_usage_metrics` with `last_n_days: 90`,
   `measurement: "unique_users"` and `interval: "week"`. An event with no activity counts as not
   tracked. For a tracked event, note the first week with activity: that is how much history it has.
3. Match the answers to events. Never guess an event name.
4. Tell the customer which of the four answers has a tracked event, which doesn't, and what each gap
   means (sections 3 and 5 to 7 below).

## 3. If the First Strike isn't tracked

Stop the First Strike step. Tell the customer, in plain words:

- Userflow can only measure a first win that is a tracked event.
- Setting one up takes a few minutes without code: follow
  [No-code event tracking](https://help.userflow.com/docs/no-code-event-tracking). Developers can
  also send the event with `userflow.track` or the API (https://docs.userflow.com/docs/api), or sync
  it from a connected tool such as Segment or Mixpanel.
- If the first win is a click or a page in the product, offer to draft the event tracker now (the
  "Offer an event tracker" rule in `SKILL.md`).
- Tracking isn't retroactive, so the event only counts from the day it is set up. As soon as it has
  fired once, run this step again: the segments can use it straight away, and the onboarding drafts
  can target it. The data checks need history, so the Straight Line numbers are ready about 30 days
  after the event starts and the retention check in step 4 about 60 days after. Until then, those
  checks are marked "Not enough history yet".

If the customer wants to continue before the event exists, they can name a stand-in event that is
tracked and happens close to the first win. Mark it "My assumption: stand-in until the real event is
tracked" everywhere it appears, including the approval table and the definitions block. The segments
are created from the stand-in, so the weekly check and the Builder can run. When the real event is
tracked, run this mode again: it updates both segments in place.

**If no product event is tracked at all** (only Userflow's own events have activity), there is no
stand-in to offer. Say so plainly, list the events the customer would need to track first (the first
win, the "actively using" event and any setup step), and finish this mode with the definitions as
assumptions only. Create no segments. Say what this means for the next steps: the shortest path
report sorts steps by judgement alone, the weekly check can't run yet, and the
`userflow-onboarding-builder` skill can still draft a welcome message, walkthroughs and a checklist,
but no nudges or follow-ups unless it drafts event trackers for the missing events.

## 4. Choose the First Strike and test it against the data

A good First Strike shows the product delivered value (not that a page was opened, and not that the
account was created). It can happen in the first session, and it leaves room to discover more.

For up to five candidate events, run this retention check. Use the signup attribute from `SKILL.md`
and leave out internal users in every query.

1. Group A: users who signed up between 30 and 90 days ago (`signup attribute older_than_days 30`
   and `signup attribute within_days 90`).
2. Group B: Group A plus the candidate event at any time (`time_op: "any"`).
3. Group C: Group B plus the "actively using" event within the last 14 days.
4. Group D: Group A plus the "actively using" event within the last 14 days.

Then spell out the result in plain steps:

- Still active among users who did the candidate: Group C divided by Group B.
- Still active among users who did not: (Group D minus Group C) divided by (Group A minus Group B).

Show both rates and both group sizes. Follow the small and empty group rules in `SKILL.md`: if a
group is zero, write "No users yet" instead of a rate. Describe what the two rates show (higher,
lower or about the same) and label it "From your data. This shows whether the two go together, not
that one causes the other."

If Group D is zero, nobody in Group A is still active, so both rates are 0 and the check can't tell
the candidates apart. Say that, instead of showing two zeros as a result, and choose by judgement,
labelled "My assumption".

**If there is no tracked "actively using" event,** use the attribute `last_seen_at` within the last
14 days in place of it for Groups C and D. Userflow sets it whenever it sees the user, so it means
"opened the product", not "used it". Label the result "My assumption: last seen used for active".

**If the candidate has less than 90 days of history,** users who did it before tracking began look
like users who didn't. Narrow Group A to users who signed up after the event's first activity (and
more than 30 days ago), and say so.

**If the check can't run** (no signup date, Group A is empty, or the candidate has less than 60 days
of history), skip it for that candidate, say why, and choose by judgement, labelled "My assumption".

Recommend one First Strike. Why: the first win is the point onboarding should lead to, so every step
is judged by whether it helps users reach it sooner.

## 5. Choose the Key Usage Indicator

The KUI is a repeat behavior that shows a habit. Ask which behavior fits (often the First Strike
action done again, or a team action). Then, for the chosen event, count the share of Group A who did
it at least 2, 3 and 5 times within 14 days (`frequency_op: "gte"`, `count`, `within_days: 14`).
Show the three numbers and recommend the threshold where a meaningful share of users, not almost
everyone and not almost no one, reaches it. Run the same retention comparison as in step 4 for the
chosen threshold. Why: a repeat behavior predicts staying and readiness to upgrade, so it marks real
adoption rather than a lucky first click.

**If the repeat behavior the customer names isn't tracked,** offer two choices:

1. Use the First Strike event repeated (it is tracked) as a stand-in KUI, marked "My assumption:
   stand-in" everywhere.
2. Leave the KUI out for now. Activation is then setup plus the First Strike, and the definitions
   block says "Key Usage Indicator: not tracked yet". Say what it means: the activated segment will
   include users who had one first win but haven't formed a habit, so it will look larger than it
   should.

Either way, say how to track the event, and that running this mode again once it has fired updates
the segments.

## 6. Check the setup step

If the customer named a setup step and it is tracked, it becomes part of activation. If it isn't
tracked, leave it out of the segments, mark it "not tracked yet" in the definitions block, and say
how to track it. Why: an untracked condition in a segment would match no one.

## 7. Write the activation criteria and the PQL definition

Activation criteria, as one plain sentence:

"A new user is activated when they have <setup step, if tracked>, reached the First Strike, and
reached the Key Usage Indicator <if tracked>."

Note the limit once: Userflow segments check events over a rolling window, not relative to each
user's signup date, so the segment uses "did the First Strike at any time" and "did the KUI in the
last 14 days".

PQL definition, as plain steps: the user matches the ideal customer attributes, has finished setup
if there is a tracked setup step, has had the First Strike, and has reached the KUI if it is tracked.
For ideal customer attributes, use `list_attribute_definitions` and check real values with a small
`list_users` sample (strings match exactly). If the customer tracks no ideal customer attributes,
build the PQL segment from activation alone and say so. Credit the book's claim about PQL conversion
once, as the book's claim.

## 8. ✋ Approval point

Show a table: item, definition, Why, evidence (From your data or My assumption), and status (tracked,
stand-in, or not tracked yet). Ask the customer to approve or change each row. Say what a yes
creates: two segments, `Onboarding | Activated users` and `Onboarding | PQLs`. Nothing is published.

## 9. Create the segments

1. `list_segments` with `include_conditions: true`. If a segment with the same name exists, update it
   with `segment_id` instead of creating a duplicate.
2. `create_or_update_segment` with `subject_type: "user"`, using only tracked or stand-in events:
   - Activated users: First Strike event at any time, KUI event at the chosen count within 14 days
     (if there is a KUI), setup event at any time (if tracked).
   - PQLs: the same conditions plus the ideal customer attributes.
   Segments can't point at other segments, so the PQL segment repeats the activation conditions.
3. Read both back with `list_segments` and `include_conditions: true` and confirm the conditions
   saved as intended.
4. Count each segment's members among users who signed up in the last 90 days, internal users left
   out. If the First Strike or KUI is newly tracked, say the counts will grow as history builds up.

## 10. Finish

Report in this order: the definitions table with reasons, the two segments, anything that couldn't
be measured and why (with the date to re-run, for newly tracked events), and the "Onboarding
definitions" block from `SKILL.md`. Mention the books once. End with the next step: find the
shortest path (`references/straight-line.md`).

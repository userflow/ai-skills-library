# Onboarding patterns

Read `flow-building.md` first for the field rules. Every item below is created unpublished.

The sections are in the order a new user meets the items. Build them in the order in Step 4 of
`SKILL.md` (walkthrough, checklist, then welcome message), because a button can only start a flow
that already exists.

Targeting for new users uses the signup attribute chosen in `SKILL.md` (usually `signed_up_at`) so
that people who signed up long ago never see new-user content. When it is `first_seen_at`, add the
signed-in rule from `SKILL.md` next to it in every start condition. Add the account creator rule from
`SKILL.md` to every start condition when the drafts are for account creators. Use the event actor
`current_user` on every event condition.

**Reuse live content.** Where Step 2 of `SKILL.md` found live content that already covers an item
and the customer chose to reuse it, don't build that item: point the new drafts at it with
`start_flow` (`other_flow_id` from `list_flows`), and list it in the hand-off as reused.

**An event with an approved tracker counts as tracked** everywhere below: the event exists once its
draft tracker is saved (`event-tracker.md`), so conditions can use it. It records nothing until the
tracker is published, so list every draft that uses it in the hand-off as waiting for the tracker.

**If the First Strike isn't tracked and has no approved tracker,** leave every First Strike rule out
of the conditions below and follow the "No First Strike yet" line in each section. Say in the hand-off which drafts need the
rule added once the event fires, and give the Builder step: in the start condition, add an Event
condition for the first win set to users who have not done it. Changing it in the Builder keeps any
page rule the customer added there.

## 1. Welcome message

A `modal` flow named `Onboarding | Welcome`.

- **Copy:** two short paragraphs at most. First, what the product does for the user in the customer's
  own words (ask for the one-line value promise, or use the customer's website wording if they give
  it). Second, what happens next and how long it takes. One primary button.
- **Start:** `start_frequency: "once"` with the start condition: signup attribute `within_days` 7,
  and `not_event` for the First Strike at any time. No throttle: it is the first thing a new user
  sees.
- **Button:** goes to the survey step if there is one, otherwise to the last step. The last step's
  button starts the checklist if there is one, otherwise the first walkthrough: a `start_flow`
  action with `other_flow_id` set to the ID `create_flow` returned for it (or the live flow's ID from
  `list_flows` if the customer chose to reuse one). To open a page in the product first, add a
  `navigate` action with a path the customer gives you. After saving, read the draft back and
  confirm the action still holds that ID.
- Don't add a "Not now" button. The close control stays on.
- **No First Strike yet:** the signup attribute rule alone.

## 2. Welcome survey (optional)

Steps inside the welcome flow, after the welcome step.

- One step with one `multiple_choice` question. The question wording is the step's `content`, not a
  field on the question. Offer two to four goals, each phrased the way a user would say it.
- `bind_attribute_fqn`: a user attribute for the goal. Check `list_attribute_definitions` first. A
  suggested name is `onboarding_goal`. If it doesn't exist, binding creates a text attribute the first
  time someone answers, so it won't appear in filters until then. If the customer picks an existing
  attribute that live content already sets or targets on, warn that answers to this draft would
  overwrite it. Use a bare name for a user attribute (never `user/...`).
- No `buttons` on a question step. Move on with `questions[].actions`, a `go_to_step` to a short
  thank-you step.
- After saving, read the draft back and confirm the question has the bound attribute. If it didn't
  save, tell the customer to open the question in the Builder, switch on Bind to attribute and pick
  the attribute, and link
  [Surveys and NPS](https://help.userflow.com/docs/surveysnps).
- Say that the survey question counts toward the plan's limit only once published.

```json
{
  "cross_version_id": "<uuid>",
  "name": "Goal",
  "appearance": "modal",
  "content": {"type": "rich2", "children": [
    {"type": "paragraph", "children": [{"text": "What do you want to do first?"}]}
  ]},
  "questions": [{
    "cvid": "goal-question",
    "name": "Onboarding goal",
    "type": "multiple_choice",
    "required": true,
    "bind_attribute_fqn": "onboarding_goal",
    "options": [
      {"cvid": "goal-a", "value": "goal_a", "label": "<goal in the user's words>"},
      {"cvid": "goal-b", "value": "goal_b", "label": "<goal in the user's words>"}
    ],
    "actions": [{"type": "go_to_step", "step_cvid": "<thank-you step>"}]
  }]
}
```

**Using the answer.** By default everyone gets the same path. If the green steps differ by goal,
build one tooltip walkthrough per goal and give each a start condition on the attribute
(`{"type": "attribute", "fqn": "onboarding_goal", "op": "eq", "value": "goal_a"}`), with
`start_frequency: "once"`. Otherwise tell the customer the answer is saved and can be used later for
targeting and segments.

## 3. Tooltip walkthrough for the green steps

A `flow` named `Onboarding | <task>`, with `start_frequency: "never"` so it starts only from a
checklist task or the welcome message.

Follow the step layout in `flow-building.md` section 2:

1. **Intro:** `modal`, a `heading2` with the task, one sentence on what it does, anything to have
   ready. Button "Let's go", with a `navigate` action first if the first click isn't in navigation
   that is on every page.
2. **One step per click:** `tooltip` on the element being clicked, short copy ("Click **Connect** to
   add your data"), `backdrop_mode: "highlight"`. The user moves on by clicking the target: put
   `go_to_step` in the step's own `actions`.
3. **Typing, then clicking a button:** a `tooltip` on the input with a click trigger on the button
   (`flow-building.md` section 3). A `bubble` with a "Next" button only when there is nothing to
   click at all.
4. **A click step with no selector:** a bubble named `[Point in Builder] <step>` with a temporary
   "Next" button, listed in the hand-off to change into a tooltip.
5. **Done:** `modal`, `is_goal: true`, saying what is done and what to do next. Button "Finish" that
   closes the flow.

Cover the green steps that happen in the product, in order. Split into separate flows only when the
steps live on different pages. Never add a step for a yellow or red item.

## 4. Checklist

A `checklist` named `Onboarding | Getting started`, created with its tasks in `draft.checklist`.

**Start.** The welcome message's last button starts the checklist, so the two never appear at the
same moment. Give the checklist its own auto-start only as a fallback for users who close the welcome
message: `start_frequency: "once"`, the same start condition as the welcome message, and
`throttle_value: 1`, `throttle_unit: "hour"`. If there is no welcome message, use the same start
condition with no throttle.

**Tasks.** Show them in the plan first (Step 3 of `SKILL.md`), each as:

- **Task name** (in the user's words, starting with a verb)
- **Starts:** the walkthrough or page it opens (a reused live walkthrough, by its name, where there
  is one)
- **Done when:** the tracked event that completes it

Rules for the tasks:

- The first task is already done ("Create your account"), so users start with progress. Its rule is
  the signup attribute `not_empty`.
- One task per green step, then the First Strike as the last task. Five tasks at most.
- A task for a green step starts the walkthrough (`start_flow` with `other_flow_id`). If no
  walkthrough covers the step, it opens the page instead (`navigate`, with an address the customer
  gave), or has no action.
- The First Strike task opens the page where it happens (`navigate`, with an address the customer
  gave), or has no action.
- A task is done when its step's event has happened. The last task is done when the First Strike
  event fires.
- A green step with no event and no approved tracker is done when the user finishes the walkthrough
  that covers it. If nothing covers it, use `{"type": "checklist_task_clicked"}` and say in the plan
  that it ticks when clicked, not when the step is done.

```json
{
  "name": "Onboarding | Getting started",
  "type": "checklist",
  "theme_id": "<theme id>",
  "start_frequency": "once",
  "start_condition": {"predicates": [ ... ]},
  "throttle_value": 1,
  "throttle_unit": "hour",
  "draft": {
    "checklist": {
      "launcher_enabled": true,
      "launcher_text": "Get started",
      "complete_in_order": false,
      "initial_session_state": "active",
      "sections_enabled": false,
      "auto_dismiss_enabled": false,
      "tasks": [
        {
          "name": "Create your account",
          "completed_condition": {"predicates": [
            {"type": "attribute", "fqn": "<signup attribute>", "op": "not_empty"}]}
        },
        {
          "name": "<verb + what the green step gets them>",
          "text": "<one short line, optional>",
          "completed_condition": {"predicates": [
            {"type": "event", "event_name": "<step event>", "time_op": "any",
             "event_actor": "current_user"}]},
          "actions": [{"type": "start_flow", "other_flow_id": "<walkthrough id>"}]
        }
      ]
    }
  }
}
```

- The six settings and `tasks` are all required whenever `draft.checklist` is sent. A field that
  isn't in the `flow-draft-dsl` resource ("Checklist drafts") is rejected.
- `completed_condition` is required on every task. It takes the predicate format of start
  conditions, or a single Builder condition such as the two below.
- Done when the user finishes a walkthrough:
  `{"type": "flow", "flow_id": "<walkthrough id>", "flow_state": "completed"}`.
- A task action can't be `go_to_step`, `snooze` or `track_button_event`.
- `draft.checklist` replaces the whole checklist. To change a task with `update_flow` after creating
  it, read the checklist with `get_flow_details` and send every task back with its `cvid`. A task
  left out is deleted, and one sent without its `cvid` is saved as a new task.

**No First Strike yet:** the start condition is the signup attribute rule alone, and the last task
is done when the user completes the last walkthrough (named "change to the first win event once it
is tracked" in the hand-off).

**If the tool doesn't accept the tasks** (`draft.checklist` is refused as unknown, which happens on
a connector that hasn't been updated), create the checklist with no `draft` and give the customer
the task list to add in the Builder, in the three-part format above. Say that it may start with a
placeholder task to replace, and tell them not to publish the checklist until the tasks are added.

## 5. Nudges for users who stall

At most three, one per green step where users drop off most (use the Straight Line report). Each is a
`flow` with a single `bubble` step, named `Onboarding | Nudge: <step>`. In-app nudges only reach users
who come back to the product, so say so in the plan, with the number of users stuck at each step.

- **Copy:** one or two sentences about what the step gets the user, plus one primary button that
  starts the walkthrough (`start_flow` with `other_flow_id`). The key must be `other_flow_id`.
  Leave the close control on.
- **Start:** `start_frequency: "once"`, `throttle_value: 1`, `throttle_unit: "day"`.
- **Condition for a user who stopped after a step:** signup attribute `within_days` 14, the previous
  step's event more than 1 day ago (`time_op: "older_than"`, `relative_value: 1`,
  `relative_unit: "day"`), `not_event` for this step at any time, and `not_event` for the First
  Strike at any time.
- **Condition for a user who never started:** signup attribute `older_than_days` 1 and `within_days`
  14 (two attribute predicates), `not_event` for the first green step, and `not_event` for the First
  Strike.
- **No First Strike yet:** the same conditions without the First Strike rule. Build only for green
  steps that are tracked or have an approved tracker; a step with no event can't be detected, so it
  gets no nudge.
- Read the saved condition back and confirm the one-day time rule saved. If it didn't, give the
  customer the Builder step: in the start condition, set the previous step's event to "more than 1 day
  ago".

## 6. Follow-ups after the first win

At most two. Each is a `bubble` flow named `Onboarding | After first win: <step>`.

- **Start:** `start_frequency: "once"`, `throttle_value: 1`, `throttle_unit: "day"`, the First Strike
  event more than 1 day ago (`time_op: "older_than"`, `relative_value: 1`, `relative_unit: "day"`),
  `not_event` for the yellow step's event, and the signup attribute `within_days` 30. If the yellow
  step's event is broad (it also fires for related actions), say that some users who skipped the step
  won't get the follow-up.
- **Copy:** what the step gets the user now that they have seen the product work. One button that
  starts a walkthrough or opens the page.
- Skip any yellow step that already has content in the account, and any yellow step with no tracked
  event (there is no way to tell who has done it).
- **No First Strike yet:** don't build follow-ups. They start on the first win, so list them as "to
  build once the first win is tracked".

## 7. Pacing check before handing off

Count the drafts that start on their own: the welcome message, the checklist (as a fallback), up to
three nudges and up to two follow-ups. Add the live content that reaches most new users (Step 2 of
`SKILL.md`). If that comes to more than five, tell the customer which to build first and which to
leave for later. New users who meet five messages in their first week tend to dismiss all of them.
Check that no two drafts start at the same moment for the same user: chain them with `start_flow`
or give the later one a throttle.

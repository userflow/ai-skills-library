# Searching checklists, resource centers, sites and embeds

Read this in Step 2 when the published items include a checklist, a resource center, a site or an
embed. `get_flow_details` (`env_id`, `include_steps: true`, `include_content: true`) returns each of
them whole. The field names below were read back from a real Userflow account through the MCP.

## What to search

**Checklist** (`draft.checklist`):

- `content` (the text above the tasks) and `launcher_text`
- each task in `tasks`: its `name` and `text`
- each task's `actions`: the `url` of a `navigate` action, and the `other_flow_id` of a `start_flow`
  action

**Resource center** (`draft.resource_center`):

- `header_text` and `button_text`
- each block in `blocks`: its `name`
- `content` on `message` and `subpage` blocks, and `email_content` and `phone_content` on `contact`
  blocks
- `actions` on `action` blocks (`navigate` and `start_flow`, as for a task)
- a `flows` block lists the walkthroughs users can start from the resource center: each entry in
  `flow_items` has a `flow_id`. Match the ids against the `list_flows` result to get their names.

**Site** (`draft.site`), the hosted page that lists announcements:

- `header_text`, `header_description` and `home_button_text`
- Nothing else: the page shows the published announcements that are set to appear on it, and Step 2
  already searches those as announcements.

**Embed** (`draft.embed`), a checklist placed inside the page:

- It has no text of its own. It shows the user's active checklist, which is searched as a checklist.
- Search only `embed_selector.text`, the visible text of the element it sits next to. A match means
  the embed could lose its place if that text is renamed, as for a tooltip's target.

A `name` or `text` can come back as a small document instead of a string (when it holds an
attribute). Search the text inside it.

Search the same way as for flows: case-insensitively, as whole words, and read each match in
context. Step 2's note about drafts applies here too: if `draft_dirty` is true, mark the match
"(draft differs from live)".

## What to report

Use the same three outcomes as for flows, and name the checklist or resource center, the task or
block, and the text:

- **Out of date:** a task or block that describes the old way, or that opens a page or starts a
  walkthrough which this feature replaces.
- **Should mention it:**
  - a resource center with a `flows` block. The new walkthrough could be listed there once it is
    published. Name the block.
  - a checklist whose tasks cover the same part of the product. A task for the new feature could be
    added.
- **Fine as is.**

If a flow you marked "Out of date" is started by a task or listed in a `flows` block, say so next to
that flow: users reach it from there.

A checklist, resource center, site or embed with no match is a real "no match". Don't list it
under **Check by hand**.

## If the content doesn't come back

A connector that hasn't been updated returns only the name and settings. If a checklist comes back
without `draft.checklist.tasks`, a resource center without `draft.resource_center.blocks`, a site
without `draft.site` or an embed without `draft.embed`, its content wasn't searched: list it under
**Check by hand**, and never report it as "no match".

## Don't change them here

Updates to live content stay the customer's call, made in the Builder (Step 2). This matters more
for checklists and resource centers: sending tasks or blocks with `update_flow` replaces the whole list, so a task
or block left out is deleted, and a task sent back without its `cvid` loses its completion data.
Put the change in the hand-off instead, for example "add the new walkthrough to the Guided tours
list in your resource center, after you publish it".

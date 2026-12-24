# AI Skills Library

Agent Skills for Userflow. Add them to your AI agent once, then describe what you need and your agent picks the right skill.

The skills follow the open [Agent Skills](https://agentskills.io) standard, so the same `skills/` folder works in Claude, ChatGPT and Codex, Cursor, GitHub Copilot, Gemini CLI, Antigravity and any other agent that reads `SKILL.md` files.

## What's in the library

- **Userflow Installation skills:** install, verify and improve Userflow.js in a web app, and install the React Native SDK in an Expo or bare app.
- **Skills that report on your data:** read your Userflow data and return a report you can share.
- **Skills that build things:** create content in your Userflow account after you confirm.
- **Skills that audit, then change:** read your Userflow account and any connected tools, show a plan, and write only after you approve.
- **Skills that run a playbook:** run a whole Userflow playbook, start to finish, from one skill.

## Skills

Each skill also has a page in the [Userflow help center](https://help.userflow.com/docs/ai-skills-library).

### Userflow Installation skills

Work in your app's code.

| Skill | What it does |
|---|---|
| [install-with-ai](skills/install-with-ai/SKILL.md) | Installs Userflow.js into a new or existing web app. |
| [install-userflow-react-native-sdk-with-ai](skills/install-userflow-react-native-sdk-with-ai/SKILL.md) | Installs the React Native SDK into an Expo or bare app. |
| [verify-with-ai](skills/verify-with-ai/SKILL.md) | Audits an existing Userflow.js install and reports issues by severity. |
| [suggest-with-ai](skills/suggest-with-ai/SKILL.md) | Recommends attributes, stable selectors and advanced Userflow.js functions for your app. |

### Skills that report on your data

Read your Userflow data and return a report.

| Skill | What it does |
|---|---|
| [userflow-adoption-agent-topics](skills/userflow-adoption-agent-topics/SKILL.md) | Reports what people asked your Adoption Agent and where it fell short. |
| [userflow-flow-compare](skills/userflow-flow-compare/SKILL.md) | Compares two flows of the same type side by side. |
| [userflow-flow-review](skills/userflow-flow-review/SKILL.md) | Reviews flows for problems that stop them from starting, finding their tooltip element or letting users finish, with a fix for each. |
| [userflow-flow-segment-compare](skills/userflow-flow-segment-compare/SKILL.md) | Compares one piece of content across audience segments. |
| [userflow-nps-summariser](skills/userflow-nps-summariser/SKILL.md) | Groups NPS comments into positive and negative themes. |

### Skills that build things

Create content in your Userflow account after you confirm.

| Skill | What it does |
|---|---|
| [userflow-announcement-creator](skills/userflow-announcement-creator/SKILL.md) | Drafts an in-app announcement from a summary, doc or ticket. |
| [userflow-banner-creator](skills/userflow-banner-creator/SKILL.md) | Drafts an in-app banner from a summary, doc or ticket. |
| [userflow-create-adoption-nudges](skills/userflow-create-adoption-nudges/SKILL.md) | Finds under-used features and drafts unpublished nudges, walkthroughs and funnel charts, plus event trackers for features that aren't tracked yet. |
| [userflow-create-feature-launch](skills/userflow-create-feature-launch/SKILL.md) | Drafts the in-app launch of a new feature: announcement, walkthrough, reminder and funnel chart, plus a check of live content (flows, checklists and resource centers) and an event tracker if the feature isn't tracked yet. |
| [userflow-create-reactive-flows](skills/userflow-create-reactive-flows/SKILL.md) | Turns repeated questions into unpublished link-started walkthroughs. |
| [userflow-onboarding-builder](skills/userflow-onboarding-builder/SKILL.md) | Drafts the in-app onboarding that gets new users to their first win: a welcome message and survey, tooltip walkthroughs, a checklist with its tasks and a few nudges, all unpublished, plus event trackers for steps that aren't tracked yet. Works best after userflow-onboarding-analyzer. |
| [userflow-segment-creator](skills/userflow-segment-creator/SKILL.md) | Builds a segment from a plain-language audience description. |

### Skills that audit, then change

Read your Userflow account and any connected tools, show a plan, and write only after you approve.

| Skill | What it does |
|---|---|
| [userflow-knowledge-loop](skills/userflow-knowledge-loop/SKILL.md) | Audits your help center from Adoption Agent and support questions, team-chat threads marked for the KB, and recent product changes, sends drafted articles for approval in your messaging tool, and publishes only what your reviewer approves to whatever help center tool you use (or hands them off to paste). Also drafts personal follow-ups, tracked as tasks, for users the Adoption Agent couldn't answer. |
| [userflow-onboarding-analyzer](skills/userflow-onboarding-analyzer/SKILL.md) | Defines what a successful new user looks like, finds the shortest path from signup to the first win, and sets up a weekly onboarding dashboard and check. Creates segments, charts and event trackers for missing events only after you approve. |
| [userflow-optimize-autostart](skills/userflow-optimize-autostart/SKILL.md) | Audits auto-starting flows, checklists, banners and popup announcements, then applies the fixes you approve as unpublished drafts. |
| [userflow-optimize-labels](skills/userflow-optimize-labels/SKILL.md) | Builds a label taxonomy if needed, labels published content after you approve, and shows what is live. |

### Skills that run a playbook

Run a whole [Userflow playbook](https://help.userflow.com/docs/ai-skills-library), start to finish, from one skill. Each one runs the playbook's skills in order and keeps their checkpoints. Its download includes those skills, so one zip is all you need.

| Skill | What it does |
|---|---|
| [userflow-run-knowledge-loop-playbook](skills/userflow-run-knowledge-loop-playbook/SKILL.md) | Runs the Knowledge Loop playbook: audits your help center and drafts the top articles (userflow-knowledge-loop), then turns repeat click-path questions into unpublished walkthroughs (userflow-create-reactive-flows). |
| [userflow-run-experience-health-check-playbook](skills/userflow-run-experience-health-check-playbook/SKILL.md) | Runs the Experience Health Check playbook: labels what's live (userflow-optimize-labels), fixes what starts on its own (userflow-optimize-autostart), then checks live flows for problems (userflow-flow-review). |
| [userflow-run-feature-launch-playbook](skills/userflow-run-feature-launch-playbook/SKILL.md) | Runs the Feature Launch playbook: drafts the in-app launch of a new feature (userflow-create-feature-launch), then checks the drafted flows before anyone publishes them (userflow-flow-review). |
| [userflow-run-plg-onboarding-playbook](skills/userflow-run-plg-onboarding-playbook/SKILL.md) | Runs the PLG Onboarding playbook: defines the first win and the shortest path to it (userflow-onboarding-analyzer), then drafts the onboarding that gets new users there (userflow-onboarding-builder). |

## Connect the Userflow MCP

The plugin for Claude Code, Cursor and Codex includes the Userflow MCP, so it's added when you install the plugin. You sign in with your Userflow login the first time a skill uses it.

Everywhere else (skill zips, skills.sh, manual copies, VS Code and GitHub Copilot, Gemini CLI, Antigravity), connect it once in your AI tool. Use the same server URL everywhere:

```bash
https://api.userflow.com/mcp
```

If you've already connected Userflow in your AI tool, you can keep that connection and turn off the plugin's copy so you don't see the same tools twice.

Everyone signs in with their own Userflow login, so the MCP can only see and do what that person's Userflow role allows. Full steps and troubleshooting are in the [Userflow MCP guide](https://help.userflow.com/docs/mcp).

## What these skills connect to

The skills contain no hooks, no scripts and no tracking. They reach:

- **The Userflow MCP** (`https://api.userflow.com/mcp`) to read your Userflow account. Changes are made only after you approve them, and new content is left unpublished.
- **Tools you've connected to your agent**, such as your help center, support inbox, team chat or task tracker. Articles are published, approval requests sent and tasks created only after you say yes.
- **Public pages**: Userflow docs, the React Native SDK docs on `unpkg.com`, and any website you point a skill to. The installation skills also install Userflow packages from npm.
- **Google Fonts and cdnjs**, which two HTML reports load a font and Chart.js from when you open them. No report data is sent.

Use of the Userflow MCP is covered by the [Userflow Privacy Policy](https://www.userflow.com/policies/privacy) and [Terms](https://www.userflow.com/policies/terms).

## Install

### Download Skills

Apps that install skills from a file, like claude.ai and Claude Desktop, need one zip per skill. Download the zip, then upload it in your app's skills settings. These links always give you the latest release.

| Skill | Download |
|---|---|
| install-with-ai | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/install-with-ai.zip) |
| verify-with-ai | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/verify-with-ai.zip) |
| suggest-with-ai | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/suggest-with-ai.zip) |
| install-userflow-react-native-sdk-with-ai | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/install-userflow-react-native-sdk-with-ai.zip) |
| userflow-adoption-agent-topics | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-adoption-agent-topics.zip) |
| userflow-announcement-creator | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-announcement-creator.zip) |
| userflow-banner-creator | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-banner-creator.zip) |
| userflow-create-adoption-nudges | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-create-adoption-nudges.zip) |
| userflow-create-feature-launch | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-create-feature-launch.zip) |
| userflow-create-reactive-flows | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-create-reactive-flows.zip) |
| userflow-flow-compare | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-flow-compare.zip) |
| userflow-flow-review | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-flow-review.zip) |
| userflow-flow-segment-compare | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-flow-segment-compare.zip) |
| userflow-knowledge-loop | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-knowledge-loop.zip) |
| userflow-nps-summariser | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-nps-summariser.zip) |
| userflow-onboarding-analyzer | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-onboarding-analyzer.zip) |
| userflow-onboarding-builder | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-onboarding-builder.zip) |
| userflow-optimize-autostart | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-optimize-autostart.zip) |
| userflow-optimize-labels | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-optimize-labels.zip) |
| userflow-run-knowledge-loop-playbook | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-run-knowledge-loop-playbook.zip) |
| userflow-run-experience-health-check-playbook | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-run-experience-health-check-playbook.zip) |
| userflow-run-feature-launch-playbook | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-run-feature-launch-playbook.zip) |
| userflow-run-plg-onboarding-playbook | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-run-plg-onboarding-playbook.zip) |
| userflow-segment-creator | [Download](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-segment-creator.zip) |

To get every skill at once, download [userflow-all-ai-skills.zip](https://github.com/userflow/ai-skills-library/releases/latest/download/userflow-all-ai-skills.zip) and copy the folders inside its `skills/` folder into your agent's skills folder (see [Manual](#manual-any-agent)). Don't upload it to claude.ai or Claude Desktop, which take one skill per zip.

Older versions are on the [Releases](https://github.com/userflow/ai-skills-library/releases) page.

### Claude (claude.ai and Claude Desktop)

Upload the skills you want as files. See [Download Skills](#download-skills).

### Claude Code

```bash
/plugin marketplace add userflow/ai-skills-library
/plugin install userflow@ai-skills-library
```

The plugin adds every skill in the library. Run one with `/userflow:<skill-name>`, or describe what you want and Claude picks the right skill.

### Codex (CLI, IDE and the ChatGPT desktop app)

```bash
codex plugin marketplace add userflow/ai-skills-library
codex plugin add userflow@ai-skills-library
```

Start a new Codex session after installing.

### Cursor

Have a team admin import this repository as a team marketplace (**Dashboard → Settings → Plugins → Import**), or install the skills with skills.sh:

```bash
npx skills add userflow/ai-skills-library -a cursor
```

### VS Code and GitHub Copilot

1. In VS Code, turn on the `chat.plugins.enabled` setting.
2. Open the Command Palette and run **Chat: Install Plugin From Source**.
3. Enter `https://github.com/userflow/ai-skills-library`.

For the Copilot CLI:

```bash
copilot plugin install userflow/ai-skills-library
```

### Gemini CLI

```bash
gemini extensions install https://github.com/userflow/ai-skills-library
```

### Antigravity

```bash
agy plugin install https://github.com/userflow/ai-skills-library
```

### skills.sh (any agent)

```bash
npx skills add userflow/ai-skills-library
```

This lists every skill in the library so you can pick the ones you want. Add `-g` for a global install, or `-a <agent>` to target a specific agent.

### Manual (any agent)

```bash
git clone https://github.com/userflow/ai-skills-library
cp -r ai-skills-library/skills/<skill-name> ~/.agents/skills/
```

`~/.agents/skills/` is read by Codex, Cursor, Copilot and Gemini CLI. Some agents use their own folder:

| Agent | Skills folder |
|---|---|
| Claude Code | `~/.claude/skills/` |
| Cursor | `~/.cursor/skills/` |
| GitHub Copilot | `~/.copilot/skills/` |
| Gemini CLI | `~/.gemini/skills/` |

## Need help?

Reach out to [Userflow](https://www.userflow.com/contact). To report a security issue, see [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)

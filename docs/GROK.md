# Medical research agent for Grok, Grok Bot, and Grok Build

This repository's medical research skills are packaged as one agent. The agent searches a catalog, opens the matching skill, and follows that skill.

## What gets installed

- `medical-research-agent`: the agent instructions
- `medical-research-catalog`: searches the skill catalog
- `medical-research-router`: opens and follows the chosen skill
- `medical-research-workflow`: runs a multi-stage research task
- The skill library from `scientific-skills/` and `awesome-med-research-skills/`

When two collections use the same skill name, the curated awesome skill keeps the plain id and the scientific skill is installed with a `scientific-` prefix.

## Grok Build

```bash
git clone https://github.com/jstone09/medical-research-skills.git
cd medical-research-skills
bash scripts/install-grok.sh --target grok-build
```

The installer writes:

- skills to `~/.grok/skills`, `~/.agents/skills`, and `~/.cursor/skills`
- the agent to `~/.grok/agents`, `~/.cursor/agents`, and `~/.claude/agents`
- the plugin to `~/.grok/plugins` and `~/.cursor/plugins/local`
- the catalog to `~/.grok/medical-research-agent/skills.json`

Start a new session and ask for the medical research agent. You can also add this repository as a plugin marketplace and install `medical-research-agent`, then run the installer so the full skill library is available.

Useful flags:

```bash
bash scripts/install-grok.sh --target grok-build --dry-run
bash scripts/install-grok.sh --target grok-build --project "$PWD"
bash scripts/install-grok.sh --target grok-build --force
```

## Grok Bot

Grok Bot runs on its own computer. Create a Bot and send the message in [`grok/bot/SETUP.md`](../grok/bot/SETUP.md). That message tells the Bot to clone the repository, run the installer, and remember the research rules.

To install from a shell on the Bot computer:

```bash
bash scripts/install-grok.sh --target grok-bot
```

## Grok

Grok chat uses custom agents and skills with short instruction fields. Follow [`grok/chat/SETUP.md`](../grok/chat/SETUP.md):

```bash
bash scripts/install-grok.sh --target grok
```

That command copies the paste-ready files to `~/medical-research-agent/grok-chat`. Attach a full `SKILL.md` when you want Grok to follow one library skill exactly.

## Research limits

The agent supports medical research. It does not diagnose or treat patients. Citations and numbers must come from retrieved or supplied sources. Drafts need review by the responsible researcher.

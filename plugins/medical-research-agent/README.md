# Medical Research Agent

This plugin turns Grok Build into a medical research agent. The agent searches the skill catalog, opens the matching `SKILL.md`, and follows that skill for evidence review, protocol design, data analysis, and manuscript work.

The plugin ships the agent, router skills, commands, and integrity rules. The full skill library stays in `scientific-skills/` and `awesome-med-research-skills/`. Install those skills with `scripts/install-grok.sh` so the agent can load them by name.

## Components

- Agent: `agents/medical-research-agent.md`
- Skills: catalog search, skill router, and end-to-end workflow
- Commands: literature review, protocol, analysis, and manuscript
- Rule: research integrity, citation, privacy, and clinical scope

## Install

From the repository root:

```bash
bash scripts/install-grok.sh --target grok-build
```

Then start a new Grok Build session and ask for the medical research agent.

Grok chat and Grok Bot setup files are in `grok/chat/` and `grok/bot/`.

## Limits

Outputs are research drafts. They need review by the responsible researcher. The agent does not provide patient-specific medical advice.

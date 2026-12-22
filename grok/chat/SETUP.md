# Set up the medical research agent in Grok

Grok chat uses custom agents and skills. Each instruction field is short, so this export contains a compact agent and five workflow skills. The full `SKILL.md` library is installed for Grok Bot and Grok Build.

1. Open Grok and create a custom agent named **Medical Research Agent**.
2. Paste the contents of `AGENT.md` into the agent instructions.
3. Create one Grok skill for each file in `skills/`. Use the `Name`, `Description`, and `Instructions` fields from the file.
4. Start a chat with the agent. Attach a specific `SKILL.md` from this repository when you want that skill followed exactly.
5. Ask for a literature search, protocol, analysis plan, or manuscript section.

The agent is a research assistant. It does not provide patient-specific medical advice.

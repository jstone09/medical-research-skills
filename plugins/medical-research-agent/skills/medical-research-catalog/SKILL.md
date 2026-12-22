---
name: medical-research-catalog
description: Search the medical research skill catalog and return the matching skill paths. Use when a medical or biomedical research task needs the right skill for literature search, protocol design, analysis, writing, or skill audit.
---

# Medical research catalog

Find the skill that matches the current research task. Do not load the whole library into context.

## When to use

- A medical research request needs a specialized procedure
- Several skills could apply and the best match is unclear
- You need the folder path of a skill before reading its `SKILL.md`

## Steps

1. Turn the request into a short query: method, disease, database, or deliverable.
2. Run:

```bash
python3 scripts/search_catalog.py "pubmed systematic review search" --limit 8
```

Add `--category "Evidence Insight"` when the research stage is already known. Add `--json` when you need machine-readable paths.

3. If the script cannot find the catalog, read `catalog/skills.json` from the medical research agent plugin, or `~/.grok/medical-research-agent/skills.json`.
4. Return the top matches with id, category, path, and why each one fits.
5. Hand the chosen path to the medical research router. Do not execute the chosen skill from this catalog skill.

## Categories

- Evidence Insight
- Protocol Design
- Data Analysis
- Academic Writing
- Other
- Skill Audit

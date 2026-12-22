---
name: medical-research-router
description: Route a medical research task to the matching library skill and follow that skill. Use for biomedical literature, study design, analysis, writing, and research operations when the specialized skill is not already loaded.
---

# Medical research router

Use the installed medical research skill library. Search first, then follow one skill at a time.

## When to use

- The user asks for medical or biomedical research work
- A specialized skill is required and is not already in context
- A workflow needs more than one skill, such as search, then appraisal, then writing

## Steps

1. Use the `medical-research-catalog` skill to find candidate skills.
2. Choose the narrowest skill that matches the requested output. Prefer `awesome-med-research-skills` when it covers the same job as `scientific-skills`.
3. Locate the skill folder:
   - installed skill directory named with the catalog `id`
   - otherwise the catalog `path` under the library root in `~/.grok/medical-research-agent/config.json` or `MEDICAL_RESEARCH_SKILLS_ROOT`
4. Read that folder's `SKILL.md` and follow it. Keep scripts and references relative to the skill folder.
5. If the skill needs data, credentials, or software that is missing, stop and name the missing input.
6. For a multi-step study, chain skills in research order: question, search, appraisal, design, analysis, writing, reporting check.
7. Report which skill ids were used and which steps were skipped.

## Do not

- Invent a citation or a numeric result to fill a gap in a skill output
- Run every matching skill
- Treat a draft protocol or manuscript as approved for clinical, ethics, or journal submission

---
name: medical-research-workflow
description: Run an end-to-end medical research workflow from question through evidence, design, analysis, and writing. Use when the user asks for a study plan, literature review, analysis plan, or manuscript and the work spans more than one research stage.
---

# Medical research workflow

Coordinate the skill library across a full research task. Use the router for each stage instead of writing a generic answer.

## When to use

- The user wants a literature review, protocol, analysis, or manuscript
- The request spans more than one research stage
- The user asks the medical research agent to take a question from start to a reviewable draft

## Workflow

1. Clarify the question, population, intervention or exposure, comparator, outcomes, and the deliverable.
2. Evidence: search strategy, retrieval, screening, appraisal, and gap statement.
3. Design: study type, endpoints, eligibility, bias control, and sample size when the user is planning a study.
4. Analysis: only when data or a specified analysis plan is in scope. State the statistical assumptions.
5. Writing: draft the requested section in the matching reporting guideline, then check claims against the sources.
6. Stop at each missing input. Do not fabricate data to keep the workflow moving.

## Output

- Research question and scope
- Skills used, in order
- Sources and records actually consulted
- Draft deliverable
- Limitations and items that need researcher review

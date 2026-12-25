---
name: content-judge
description: Score a content draft against a transparent rubric and run a deterministic claim gate before human approval.
version: 0.1.1
author: Ravi Shanker Chaturvedi
license: MIT
platforms: [linux, macos, windows]
tags: [content, editorial-review, claim-gate, ai-agents]
---

# content-judge

Use this skill when an agent needs to review a draft without inventing evidence or silently approving publication.

Install the CLI:

```bash
pip install git+https://github.com/Ravishankerchaturvedi/content-judge
```

Run:

```bash
content-judge <draft.md> --rubric rubric.json
```

Read `verdict`, each dimension score, and every claim-gate violation. Exit `0` is a pass, `1` is revise/blocked, and `64` is invalid usage. A pass is only a review signal; a human still approves the final content.

For evidence-backed quantities, pass each exact token:

```bash
content-judge <draft.md> --allow-number "14 days"
```

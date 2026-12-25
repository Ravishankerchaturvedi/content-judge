# content-judge

[![tests](https://github.com/Ravishankerchaturvedi/content-judge/actions/workflows/tests.yml/badge.svg)](https://github.com/Ravishankerchaturvedi/content-judge/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.10%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)
![dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)

**Make content review checkable: score a draft against five plain-language dimensions, then block unsupported claims before a human approves it.**

## Problem

Editorial review often mixes taste, evidence, and approval into one vague conversation. `content-judge` gives an agent a repeatable baseline: a transparent score, an explainable claim gate, and a stable exit code. It does not publish, send, or call a model.

## Install

```bash
pip install -e .[test]
```

## Quickstart

```bash
content-judge examples/research-summary.md --rubric rubric.json
```

Real output (run on 2026-12-25):

```json
{
  "claim_gate": {"status": "clean", "violations": []},
  "next_step": "Publish only after human approval.",
  "score": 25,
  "scores": {"actionability": 5, "audience_fit": 5, "clarity": 5, "evidence": 5, "specificity": 5},
  "threshold": 18,
  "verdict": "pass"
}
```

Try a blocked claim:

```bash
content-judge --claim-gate examples/unsupported-claim.md
```

Output (run on 2026-12-25, exit code `1`):

```json
{
  "status": "blocked",
  "violations": [
    {
      "match": "guaranteed",
      "rule": "banned_claim",
      "why": "Absolute or inflated language needs human proof."
    },
    {
      "match": "14 days",
      "rule": "untraceable_number",
      "why": "Numbers must be supplied in the allowed evidence set."
    }
  ]
}
```

## How it works

The five dimensions score clarity, audience fit, evidence, actionability, and specificity from 1–5. A draft needs the configured threshold and no dimension below 3. The claim gate separately blocks inflated phrases and numbers unless they are passed as evidence with `--allow-number`. The implementation is deterministic and standard-library only.

## Use it with AI agents

Give an agent the draft path and the JSON result. Exit code `0` means `pass` (or `clean` with `--claim-gate`); exit code `1` means `revise` or `blocked`; exit code `64` means invalid usage or an unreadable draft. The agent should treat a pass as a review aid, not publication permission, and route the final decision to a human.

Hermes installation:

```bash
hermes skills install https://raw.githubusercontent.com/Ravishankerchaturvedi/content-judge/main/skills/content-judge/SKILL.md
```

## Limits

- The baseline is lexical and deterministic; it cannot establish whether an external source is true.
- Scores are a triage signal, not an editorial verdict.
- Numeric evidence must be supplied explicitly; there is no automatic web research.
- Examples are synthetic and contain no client or contact data.
- A human must approve, publish, or send every draft.

## About

Built by Ravi Shanker Chaturvedi at RAD Media, Mumbai. This comes from the need to make content review and claim checking repeatable; we build AI systems for growing businesses. Questions, bugs or a custom build: open an issue.

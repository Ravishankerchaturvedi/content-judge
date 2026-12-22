from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine import claim_gate, judge, load_rubric


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Score a content draft and run a deterministic claim gate.")
    parser.add_argument("draft", help="path to a UTF-8 draft")
    parser.add_argument("--rubric", help="optional JSON rubric")
    parser.add_argument("--allow-number", action="append", default=[], help="evidence-backed number allowed in the draft")
    parser.add_argument("--claim-gate", action="store_true", help="print only claim-gate output")
    args = parser.parse_args(argv)
    try:
        text = Path(args.draft).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 64
    result = claim_gate(text, set(args.allow_number)) if args.claim_gate else judge(text, load_rubric(args.rubric), set(args.allow_number))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result.get("status", result.get("verdict")) in ("clean", "pass") else 1

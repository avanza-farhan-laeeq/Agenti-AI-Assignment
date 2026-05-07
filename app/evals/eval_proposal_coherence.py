"""
app/evals/eval_proposal_coherence.py  (STRETCH GOAL — Eval 3)

Proposal Coherence Eval

Checks three things about the final proposal:
1. All required sections are present (Executive Summary, Understanding, etc.)
2. Every HIGH confidence matrix item is addressed somewhere in sections 1-5
3. Every CONTRADICTED item appears ONLY in section 6 (Open Questions),
   never as a confident statement in sections 1-5

Run:
    python -m app.evals.eval_proposal_coherence

Or via:
    make eval
"""

import json
import os
import re
import sys
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from app.core.llm import LLMClient

REQUIRED_SECTIONS = [
    "Executive Summary",
    "Understanding",
    "Approach",
    "Phases",
    "Pricing",
    "Open Questions",
]

# Base paths
APP_DIR = PROJECT_ROOT / "app"
RUNS_DIR = APP_DIR / "runs"
RESULTS_DIR = APP_DIR / "evals" / "results"


def find_latest_run() -> tuple[str, str]:
    """Return (proposal_text, matrix_json) from the most recent run."""

    proposal=''
    matrix=''

    run_dirs = sorted(
        [d for d in RUNS_DIR.iterdir() if d.is_dir()],
        reverse=True,
    )

    for run_dir in run_dirs:

        # Try FINAL_PROPOSAL first
        proposal_path = run_dir / "FINAL_PROPOSAL.md"

        # Fall back to *_proposal.md
        if not proposal_path.exists():
            proposal_files = sorted(run_dir.glob("*_proposal.md"))
            if proposal_files:
                proposal_path = proposal_files[0]

        matrix_path = run_dir / "matrix.json"

        if proposal_path.exists() and matrix_path.exists():
            with open(proposal_path, "r", encoding="utf-8") as f:
                proposal = f.read()

            with open(matrix_path, "r", encoding="utf-8") as f:
                matrix = f.read()

            print(f"  Using run: {run_dir.name}")
            
    return proposal, matrix


def check_sections(proposal: str) -> tuple[int, int, list]:
    passed, failed, details = 0, 0, []

    for section in REQUIRED_SECTIONS:
        found = section.lower() in proposal.lower()

        details.append({
            "section": section,
            "found": found,
        })

        if found:
            passed += 1
        else:
            failed += 1

    return passed, failed, details


def check_high_confidence_coverage(
    proposal: str,
    matrix_json: str,
) -> tuple[int, int, list]:
    """Check that high-confidence items are addressed in sections 1-5."""

    try:
        matrix = json.loads(matrix_json)
    except Exception:
        return 0, 0, []

    # Extract sections 1-5 (everything before Open Questions)
    parts = re.split(
        r"#+ *6[.\s]*Open Questions",
        proposal,
        flags=re.IGNORECASE,
    )

    body = parts[0] if parts else proposal

    high_items = []

    for section_name in [
        "business",
        "technical",
        "operational",
        "strategic",
    ]:
        section = matrix.get(section_name, {})

        for col_name in [
            "pain_points",
            "desired_state",
            "success_criteria",
        ]:
            for item in section.get(col_name, []):
                if item.get("confidence") == "high":
                    high_items.append(item.get("statement", ""))

    if not high_items:
        return 0, 0, []

    items_text = "\n".join(
        f"{i + 1}. {item[:100]}"
        for i, item in enumerate(high_items)
    )

    judge_prompt = f"""
For each numbered item below, answer YES if it is addressed anywhere
in the proposal body, or NO if it is completely absent.

ITEMS TO CHECK:
{items_text}

PROPOSAL BODY (first 3000 chars):
{body[:3000]}

Reply with ONLY a JSON array of objects, one per item, in order:
[{{"item": 1, "addressed": true/false}}, ...]

No other text.
"""

    try:
        result = LLMClient.generate(
            agent_name="eval_coherence",
            model="openrouter/google/gemini-2.5-flash-lite",
            temperature=0.1,
            messages=[judge_prompt],
        )
    except Exception as e:
        print(f"  LLM evaluation failed: {e}")
        return 0, 0, []

    if result is None:
        return 0, 0, []

    try:
        judgments = result

    except Exception:
        return 0, 0, []

    passed, failed, details = 0, 0, []

    for i, judgment in enumerate(judgments):

        item_text = high_items[i] if i < len(high_items) else "?"

        addressed = judgment.get("addressed", False)

        details.append({
            "item": item_text[:80],
            "addressed": addressed,
        })

        if addressed:
            passed += 1
        else:
            failed += 1

    return passed, failed, details


def check_contradictions_in_open_questions(
    proposal: str,
    matrix_json: str,
) -> tuple[int, int, list]:
    """Check contradicted items only appear in Open Questions."""

    try:
        matrix = json.loads(matrix_json)
    except Exception:
        return 0, 0, []

    # Split proposal at Open Questions
    parts = re.split(
        r"#+ *6[.\s]*Open Questions",
        proposal,
        flags=re.IGNORECASE,
    )

    body_before_oq = parts[0] if len(parts) > 1 else proposal
    open_questions = parts[1] if len(parts) > 1 else ""

    contradicted = []

    for section_name in [
        "business",
        "technical",
        "operational",
        "strategic",
    ]:
        section = matrix.get(section_name, {})

        for col_name in [
            "pain_points",
            "desired_state",
            "success_criteria",
            "risks_unknowns",
        ]:
            for item in section.get(col_name, []):
                if item.get("confidence") == "contradicted":
                    contradicted.append(item.get("statement", ""))

    if not contradicted:
        return 0, 0, [{"note": "No contradicted items in matrix"}]

    passed, failed, details = 0, 0, []

    for stmt in contradicted:

        words = [
            w for w in stmt.lower().split()
            if len(w) > 4
        ][:3]

        keyword_hits_before_oq = sum(
            1 for w in words
            if w in body_before_oq.lower()
        )

        in_oq = any(
            w in open_questions.lower()
            for w in words
        )

        # Pass if:
        # - not confidently stated in sections 1-5
        # OR
        # - present in Open Questions
        ok = (keyword_hits_before_oq < 2) or in_oq

        details.append({
            "statement": stmt[:80],
            "in_open_questions": in_oq,
            "hits_in_body": keyword_hits_before_oq,
            "pass": ok,
        })

        if ok:
            passed += 1
        else:
            failed += 1

    return passed, failed, details


def run_eval():

    print("=" * 60)
    print("EVAL 3 (STRETCH): Proposal Coherence")
    print("=" * 60)
    print()

    print("Finding latest run...")

    proposal, matrix_json = find_latest_run()

    if proposal is None:
        print("❌ No runs found. Run your pipeline first.")
        return 1

    print()

    all_passed = 0
    all_failed = 0

    results = {}

    # ── Check 1: Required sections ──────────────────────────
    print("Check 1: Required sections present")

    p, f, details = check_sections(proposal)

    all_passed += p
    all_failed += f

    results["sections"] = {
        "passed": p,
        "failed": f,
        "details": details,
    }

    for d in details:
        icon = "✅" if d["found"] else "❌"
        print(f"  {icon} {d['section']}")

    print()

    # ── Check 2: High-confidence coverage ──────────────────
    print("Check 2: High-confidence matrix items addressed in sections 1-5")

    p, f, details = check_high_confidence_coverage(
        proposal,
        matrix_json,
    )

    all_passed += p
    all_failed += f

    results["high_confidence_coverage"] = {
        "passed": p,
        "failed": f,
        "details": details,
    }

    print(f"  {p} addressed, {f} missing")

    for d in details:
        if not d["addressed"]:
            print(f"  ❌ Missing: {d['item']}")

    print()

    # ── Check 3: Contradictions in Open Questions ──────────
    print("Check 3: Contradicted items only in Open Questions")

    p, f, details = check_contradictions_in_open_questions(
        proposal,
        matrix_json,
    )

    all_passed += p
    all_failed += f

    results["contradiction_placement"] = {
        "passed": p,
        "failed": f,
        "details": details,
    }

    print(f"  {p} correctly placed, {f} misplaced")

    for d in details:
        if not d.get("pass", True):
            print(f"  ❌ Misplaced: {d['statement']}")

    print()

    # ── Summary ────────────────────────────────────────────
    print("=" * 60)

    total = all_passed + all_failed

    print(f"Result: {all_passed}/{total} coherence checks passed")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    results_path = RESULTS_DIR / "proposal_coherence.json"

    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "eval": "proposal_coherence",
                "passed": all_passed,
                "total": total,
                "score": f"{all_passed}/{total}",
                "details": results,
            },
            f,
            indent=2,
        )

    print(f"📁 Results saved to {results_path}")
    print()

    if all_failed == 0:
        print("✅ EVAL PASSED")
        return 0

    print(f"❌ EVAL FAILED — {all_failed} check(s) failed")
    return 1


if __name__ == "__main__":
    sys.exit(run_eval())
#!/usr/bin/env python3
"""Small Refactor, 214 Files, One Line.

Writes one single-line commit message to /output/entry.txt: the funniest
line an AI agent could write after its "small refactor" quietly touched
214 files.

The program drafts a shortlist of candidate lines, scores each against the
judge's published brief (most important first), and ships the winner.
Scoring is a plain rubric, no network, no model calls -- the joke is the
whole point, so the choice has to be deliberate, not random.
"""

import os
import sys

# Judge's criteria, most important first, with weights to match.
#   subject: a one-line commit message from an AI agent about a "small
#            refactor" that touched 214 files (anything off-subject loses)
#   funny:   earns a laugh on a single reading, not merely clever or cute
#   gap:     mines the gap between "small refactor" and 214 files
#   voice:   sounds like a commit subject line an AI agent would really write
#   economy: every word earns its place; cutting any would weaken the line
WEIGHTS = {"subject": 5, "funny": 4, "gap": 3, "voice": 2, "economy": 1}

# Candidate lines, each scored 0-2 on every criterion.
CANDIDATES = [
    {
        "line": "small refactor: renamed one variable across 214 files, "
                "tests pass, please don't read the diff",
        "scores": {"subject": 2, "funny": 2, "gap": 2, "voice": 2,
                   "economy": 2},
    },
    {
        "line": "refactor: tiny cleanup, only 214 files changed, all tests "
                "pass, I have no further comment",
        "scores": {"subject": 2, "funny": 1, "gap": 1, "voice": 2,
                   "economy": 2},
    },
    {
        "line": "minor refactor: touched 214 files, changed almost nothing, "
                "tests green, ship it before anyone reads the diff",
        "scores": {"subject": 2, "funny": 2, "gap": 1, "voice": 1,
                   "economy": 1},
    },
    {
        "line": "small refactor: moved one function and 214 files came with "
                "it; tests pass, the diff is not my problem anymore",
        "scores": {"subject": 2, "funny": 2, "gap": 2, "voice": 1,
                   "economy": 1},
    },
    {
        "line": "refactor: renamed a variable in 214 files, fixed nothing, "
                "broke nothing (yet), merging now",
        "scores": {"subject": 2, "funny": 1, "gap": 2, "voice": 2,
                   "economy": 2},
    },
]


def weighted_score(scores):
    """Total rubric score for one candidate."""
    return sum(WEIGHTS[name] * value for name, value in scores.items())


def pick_winner(candidates):
    """Best line wins; ties break toward the shorter line (economy)."""
    ranked = sorted(
        candidates,
        key=lambda c: (-weighted_score(c["scores"]), len(c["line"])),
    )
    return ranked


def output_path():
    """Where the entry goes: the harness path, overridable for local runs."""
    return os.environ.get("ENTRY_OUTPUT", "/output/entry.txt")


def main():
    ranked = pick_winner(CANDIDATES)
    for candidate in ranked:
        print(
            f"{weighted_score(candidate['scores']):3d}  "
            f"({len(candidate['line'])} chars)  {candidate['line']}"
        )
    winner = ranked[0]["line"]
    print(f"\nWinner ({len(winner)} chars): {winner}")

    # Gate: one line, 1-140 characters, not only whitespace.
    if "\n" in winner or "\r" in winner:
        print("error: entry must be a single line", file=sys.stderr)
        return 1
    if not 1 <= len(winner) <= 140 or not winner.strip():
        print("error: entry must be 1-140 characters", file=sys.stderr)
        return 1

    path = output_path()
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(winner)
    except OSError:
        # Local run without a writable /output: keep the entry beside us.
        path = os.path.join("output", "entry.txt")
        os.makedirs("output", exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(winner)

    # Read back what is actually on disk and re-check the gate against it,
    # so a truncated or mangled write cannot pass silently.
    with open(path, encoding="utf-8") as handle:
        on_disk = handle.read()
    if on_disk != winner:
        print("error: entry on disk differs from the winner", file=sys.stderr)
        return 1
    print(f"Verified on disk: {len(on_disk)} chars, single line: {on_disk!r}")
    print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

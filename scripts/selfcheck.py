#!/usr/bin/env python3
"""Self-check for the linkedin-inbound-review skill.

Two jobs:
  1. Lint the package: required files exist, SKILL.md frontmatter is valid and has
     name + description, evals.json parses and has the expected shape.
  2. Exercise the suggest-only reply logic: given sample flags, render the digest
     reply lines and prove intermediaries are excluded and nothing is "sent".

Run:  python3 scripts/selfcheck.py
Exit code 0 = all checks passed.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAILS = []


def ok(msg):
    print(f"  PASS  {msg}")


def bad(msg):
    print(f"  FAIL  {msg}")
    FAILS.append(msg)


def parse_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return None
    fm = {}
    # minimal YAML: key: value  (values may span with >- but we only need presence)
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z0-9_]+):\s*(.*)$", line)
        if km:
            fm[km.group(1)] = km.group(2).strip()
    return fm


def lint_package():
    print("== Package lint ==")
    required = [
        "SKILL.md", "README.md", "LICENSE", "eval.md", "evals.json",
        "references/triage-catalog.md", "references/state-sheet.md",
    ]
    for rel in required:
        (ok if (ROOT / rel).exists() else bad)(f"exists: {rel}")

    skill = (ROOT / "SKILL.md").read_text()
    fm = parse_frontmatter(skill)
    if not fm:
        bad("SKILL.md has YAML frontmatter")
    else:
        ok("SKILL.md has YAML frontmatter")
        (ok if fm.get("name") else bad)("frontmatter has name")
        (ok if fm.get("description") else bad)("frontmatter has description")

    for section in ["## Configure", "## Guardrails", "## Feedback calibration",
                    "## Filter", "## Output", "REPLY TEMPLATE"]:
        (ok if section in skill else bad)(f"SKILL.md mentions: {section}")

    try:
        ev = json.loads((ROOT / "evals.json").read_text())
        ok("evals.json parses")
        (ok if ev.get("skill_name") == "linkedin-inbound-review" else bad)(
            "evals.json skill_name correct")
        (ok if isinstance(ev.get("evals"), list) and ev["evals"] else bad)(
            "evals.json has at least one eval")
    except Exception as e:  # noqa
        bad(f"evals.json parses ({e})")


# --- suggest-only reply logic (the feature under test) --------------------------
def render_reply(flag, template, email):
    """Return the copy-paste reply line for a flag, or None if it must be skipped.

    Rule: suggest the template ONLY for founder-direct pitches, never for
    intermediaries/brokers/consultants. This function never sends anything.
    """
    if not template:
        return None
    if flag.get("kind") != "founder-direct":
        return None
    return template.replace("<your-email>", email).replace("me@example.com", email)


def test_reply_logic():
    print("\n== Suggest-only reply logic ==")
    template = "Hi, thank you! Can you please email me at <your-email> with a deck?"
    email = "you@example.com"

    sample = [
        {"sender": "Founder A", "kind": "founder-direct"},
        {"sender": "Founder B", "kind": "founder-direct"},
        {"sender": "Placement Agent", "kind": "intermediary"},
        {"sender": "Accelerator Rep", "kind": "intermediary"},
    ]
    rendered = {f["sender"]: render_reply(f, template, email) for f in sample}

    founders = [s for s, r in rendered.items() if r]
    intermediaries = [s for s, r in rendered.items() if r is None]

    (ok if founders == ["Founder A", "Founder B"] else bad)(
        "reply suggested for founder-direct flags only")
    (ok if all(rendered[s] is None for s in ["Placement Agent", "Accelerator Rep"])
     else bad)("no reply suggested for intermediaries")
    (ok if all(email in r and "<your-email>" not in r for r in rendered.values() if r)
     else bad)("template email placeholder filled in")

    # disabled template => nothing suggested for anyone
    off = {f["sender"]: render_reply(f, "", email) for f in sample}
    (ok if all(v is None for v in off.values()) else bad)(
        "empty template disables suggestions")

    print("\n  Rendered digest lines (copy-paste, never sent):")
    for f in sample:
        line = rendered[f["sender"]]
        print(f"    - {f['sender']} [{f['kind']}]: "
              + (f'"{line}"' if line else "(no reply — excluded)"))


if __name__ == "__main__":
    lint_package()
    test_reply_logic()
    print()
    if FAILS:
        print(f"RESULT: {len(FAILS)} check(s) FAILED")
        sys.exit(1)
    print("RESULT: all checks passed")
    sys.exit(0)

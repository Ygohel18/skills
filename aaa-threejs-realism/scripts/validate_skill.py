#!/usr/bin/env python3
"""Deterministic validator for the `aaa-threejs-realism` project skill."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SKILL_MD = SKILL_DIR / "SKILL.md"
REF_DIR = SKILL_DIR / "references"
EVALS_JSON = SKILL_DIR / "evals" / "evals.json"

EXPECTED_REFS = [
    "01-procedural-noise.md",
    "02-normal-mapping.md",
    "03-roughness-map.md",
    "04-ambient-occlusion.md",
    "05-soft-directional-shadows.md",
    "06-subsurface-scattering.md",
    "07-planar-reflection.md",
    "08-water-caustics.md",
    "09-fresnel-rim-light.md",
    "10-volumetric-fog.md",
    "11-emissive-bloom.md",
    "12-aces-filmic-tone-mapping.md",
]


def validate() -> list[str]:
    errors: list[str] = []
    if not SKILL_MD.exists():
        return [f"Missing {SKILL_MD}"]

    text = SKILL_MD.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) >= 500:
        errors.append(f"SKILL.md too long ({len(lines)} lines >= 500 progressive-disclosure limit)")

    fm_match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, flags=re.DOTALL)
    if not fm_match:
        errors.append("SKILL.md missing valid YAML frontmatter block")
    else:
        fm = fm_match.group(1)
        if not re.search(r"^name:\s*aaa-threejs-realism\s*$", fm, flags=re.MULTILINE):
            errors.append("Frontmatter missing exact `name: aaa-threejs-realism`")
        if "description:" not in fm:
            errors.append("Frontmatter missing `description:`")

    # Verify all 12 reference files exist and are linked from SKILL.md
    for fname in EXPECTED_REFS:
        fpath = REF_DIR / fname
        if not fpath.exists():
            errors.append(f"Missing reference file: {fpath}")
        elif fpath.stat().st_size < 1000:
            errors.append(f"Reference file suspiciously small: {fpath}")
        if f"./references/{fname}" not in text:
            errors.append(f"SKILL.md does not link to ./references/{fname}")

    # Verify every relative markdown link in SKILL.md resolves
    for match in re.finditer(r"\]\((\./[^)]+)\)", text):
        rel = match.group(1)
        target = (SKILL_DIR / rel).resolve()
        if not target.exists():
            errors.append(f"Broken relative link in SKILL.md: {rel} -> {target}")

    # Verify evals.json schema
    if not EVALS_JSON.exists():
        errors.append(f"Missing {EVALS_JSON}")
    else:
        data = json.loads(EVALS_JSON.read_text(encoding="utf-8"))
        if data.get("skill_name") != "aaa-threejs-realism":
            errors.append("evals.json skill_name mismatch")
        evals = data.get("evals", [])
        if not isinstance(evals, list) or len(evals) < 3:
            errors.append("evals.json must contain at least 3 eval cases")
        for item in evals:
            for key in ("id", "prompt", "expected_output"):
                if key not in item:
                    errors.append(f"eval entry missing {key!r}: {item}")

    return errors


def main() -> int:
    errs = validate()
    if errs:
        for e in errs:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    lines = len(SKILL_MD.read_text(encoding="utf-8").splitlines())
    print(f"[OK] aaa-threejs-realism valid ({lines} lines in SKILL.md, {len(EXPECTED_REFS)} references linked)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

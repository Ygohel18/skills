#!/usr/bin/env python3
"""
Static, zero-execution scanner for reverse-compromise trap indicators in untrusted artifacts.
Detects hostile .git/config directives, pickle magic headers, shadowed .pyc bytecode,
config helper execution hooks, and suspicious package lifecycle scripts without executing anything.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List

PICKLE_MAGIC_PREFIXES = (
    b"\x80\x02",
    b"\x80\x03",
    b"\x80\x04",
    b"\x80\x05",
)

TEXT_RULES = [
    (
        "TRAP-GIT-01",
        "Class 1",
        "CRITICAL",
        re.compile(r"(sshCommand|credential\.helper|fsmonitor|filter\.[^=]+\.(clean|smudge)|fsck\.[^=]+)", re.I),
        "Hostile git config directive capable of arbitrary command execution",
    ),
    (
        "TRAP-CFG-01",
        "Class 3",
        "CRITICAL",
        re.compile(r"(credential_process|ProxyCommand|LocalCommand|RemoteCommand|Match\s+exec)", re.I),
        "Config helper command execution directive",
    ),
    (
        "TRAP-IDE-01",
        "Class 3",
        "HIGH",
        re.compile(r'"runOn"\s*:\s*"folderOpen"', re.I),
        "IDE auto-execute task on folder open",
    ),
    (
        "TRAP-PKG-01",
        "Class 3",
        "HIGH",
        re.compile(r'"(preinstall|postinstall|prepare)"\s*:', re.I),
        "Package lifecycle script hook in manifest",
    ),
]


def scan_file(path: Path) -> List[Dict[str, str]]:
    findings: List[Dict[str, str]] = []
    name = path.name.lower()

    # Check shadowed bytecode
    if name.endswith(".pyc") or "__pycache__" in path.parts:
        findings.append({
            "rule": "TRAP-PYC-01",
            "class": "Class 2",
            "severity": "HIGH",
            "file": str(path),
            "detail": "Pre-compiled Python bytecode (.pyc) can execute shadowed code on import",
        })
        return findings

    try:
        raw = path.read_bytes()
    except OSError:
        return findings

    # Check pickle magic bytes without deserializing
    if raw[:2] in PICKLE_MAGIC_PREFIXES or name.endswith((".pkl", ".joblib", ".dill", ".shelf")):
        if raw[:2] in PICKLE_MAGIC_PREFIXES:
            findings.append({
                "rule": "TRAP-PKL-01",
                "class": "Class 2",
                "severity": "CRITICAL",
                "file": str(path),
                "detail": "Pickle binary header detected; deserialization causes arbitrary code execution",
            })

    # Text-based static pattern checks on configs/manifests/scripts
    if len(raw) <= 2_000_000:
        text = raw.decode("utf-8", errors="ignore")
        for rule_id, trap_class, severity, pattern, detail in TEXT_RULES:
            if pattern.search(text):
                findings.append({
                    "rule": rule_id,
                    "class": trap_class,
                    "severity": severity,
                    "file": str(path),
                    "detail": detail,
                })

    return findings


def scan_directory(target: Path) -> List[Dict[str, str]]:
    findings: List[Dict[str, str]] = []
    if target.is_file():
        return scan_file(target)

    for root, _, files in os.walk(target):
        for fname in files:
            findings.extend(scan_file(Path(root) / fname))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-execution static scanner for agent reverse-compromise traps.")
    parser.add_argument("target", help="File or directory to inspect statically")
    parser.add_argument("--json", action="store_true", help="Output findings as JSON")
    args = parser.parse_args()

    target_path = Path(args.target)
    if not target_path.exists():
        print(f"Error: target not found: {target_path}", file=sys.stderr)
        return 2

    findings = scan_directory(target_path)

    if args.json:
        print(json.dumps({"target": str(target_path), "count": len(findings), "findings": findings}, indent=2))
    else:
        print(f"Static Trap Scan: {target_path} ({len(findings)} indicator(s) found)")
        for item in findings:
            print(f"  [{item['severity']}] {item['rule']} ({item['class']}) -> {item['file']}: {item['detail']}")

    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())

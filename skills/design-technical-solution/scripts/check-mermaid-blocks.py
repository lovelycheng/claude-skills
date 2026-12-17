#!/usr/bin/env python3
"""Perform dependency-free, non-parser checks for Mermaid fences in Markdown."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

KNOWN_DIRECTIVES = {
    "architecture-beta", "block-beta", "classdiagram", "erdiagram", "flowchart",
    "gantt", "gitgraph", "graph", "journey", "mindmap", "pie", "quadrantchart",
    "requirementdiagram", "sequencediagram", "statediagram", "statediagram-v2",
    "timeline", "xychart-beta",
}
FENCE = re.compile(r"^```(?P<language>[A-Za-z0-9_+-]*)\s*$")
DIRECTIVE = re.compile(r"^(?P<name>[A-Za-z][A-Za-z0-9_-]*)\b")


def first_content_line(lines: list[str]) -> str | None:
    for line in lines:
        stripped = line.strip()
        if stripped and not stripped.startswith("%%"):
            return stripped
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Mermaid Markdown fences without a Mermaid parser.")
    parser.add_argument("markdown", type=Path, help="Markdown file containing Mermaid fences")
    args = parser.parse_args()
    try:
        lines = args.markdown.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        print(f"ERROR: cannot read {args.markdown}: {error}")
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    diagrams = 0
    start_line = 0
    content: list[str] = []
    for line_number, line in enumerate(lines, start=1):
        if start_line == 0:
            fence = FENCE.match(line)
            if fence and fence.group("language").lower() == "mermaid":
                start_line, content = line_number, []
            continue
        if line.strip().startswith("```"):
            diagrams += 1
            first_line = first_content_line(content)
            if first_line is None:
                errors.append(f"diagram {diagrams} at line {start_line} is empty")
            else:
                directive = DIRECTIVE.match(first_line)
                if directive is None or directive.group("name").lower() not in KNOWN_DIRECTIVES:
                    warnings.append(f"diagram {diagrams} at line {start_line} has an unrecognized first directive: {first_line!r}")
                subgraphs = sum(item.strip().lower().startswith("subgraph") for item in content)
                ends = sum(item.strip().lower() == "end" for item in content)
                if subgraphs != ends:
                    warnings.append(f"diagram {diagrams} at line {start_line} has {subgraphs} subgraph line(s) and {ends} standalone end line(s)")
            start_line, content = 0, []
        else:
            content.append(line)

    if start_line:
        errors.append(f"Mermaid fence opened at line {start_line} is not closed")
    if not diagrams and not errors:
        print("LIGHTWEIGHT CHECK PASSED: no Mermaid diagrams found.")
        return 0
    for error in errors:
        print(f"ERROR: {error}")
    for warning in warnings:
        print(f"WARNING: {warning}")
    if errors:
        print("LIGHTWEIGHT CHECK FAILED: Mermaid syntax was not parsed.")
        return 1
    print(f"LIGHTWEIGHT CHECK PASSED: checked {diagrams} Mermaid diagram(s); Mermaid syntax was not validated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

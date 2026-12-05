#!/usr/bin/env python3

import re
import sys
from pathlib import Path

SKILLS_DIR = Path("skills")
HEADING_PATTERN = re.compile(r"^(#{1,6})(?:\s+)(.*)$")


def inspect_markdown(path):
    errors = []
    headings = []
    in_code_block = False

    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        return [f"{path}: unable to read file ({error})"]

    for line_number, line in enumerate(lines, start=1):
        stripped = line.strip()

        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_code_block = not in_code_block
            continue

        if in_code_block:
            continue

        match = HEADING_PATTERN.match(line)

        if not match:
            continue

        level = len(match.group(1))
        title = match.group(2).strip()

        if not title:
            errors.append(
                f"{path}:{line_number}: empty heading"
            )
            continue

        headings.append((level, line_number, title))

    if not headings:
        errors.append(f"{path}: missing Markdown headings")
        return errors

    h1_count = sum(1 for level, _, _ in headings if level == 1)

    if h1_count == 0:
        errors.append(f"{path}: missing H1 heading")
    elif h1_count > 1:
        errors.append(f"{path}: multiple H1 headings ({h1_count})")

    previous_level = 0

    for level, line_number, title in headings:
        if previous_level and level > previous_level + 1:
            errors.append(
                f"{path}:{line_number}: heading level skipped "
                f"(H{previous_level} to H{level})"
            )

        previous_level = level

    return errors


def main():
    files = sorted(SKILLS_DIR.rglob("*.md"))

    if not files:
        print(f"No Markdown files found under {SKILLS_DIR}.")
        return 1

    errors = []

    for path in files:
        file_errors = inspect_markdown(path)

        if file_errors:
            errors.extend(file_errors)
        else:
            print(f"✓ {path}")

    print("\nMarkdown Heading Check")
    print("----------------------")
    print(f"Files checked: {len(files)}")
    print(f"Issues found: {len(errors)}")

    if errors:
        print("\nIssues:")
        for error in errors:
            print(f"✗ {error}")
        return 1

    print("\n✓ All Markdown headings passed validation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

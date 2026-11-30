#!/usr/bin/env python3

import argparse
from pathlib import Path

SKILLS_DIR = Path("skills")


def search_modules(query, category=None):
    matches = []
    query_lower = query.lower()

    for skill_file in sorted(SKILLS_DIR.rglob("SKILL.md")):
        module_dir = skill_file.parent
        module_category = module_dir.parent.name

        if category and module_category.lower() != category.lower():
            continue

        try:
            content = skill_file.read_text(encoding="utf-8")
        except OSError as error:
            print(f"Warning: could not read {skill_file}: {error}")
            continue

        if query_lower in content.lower():
            matches.append((module_category, module_dir.name, skill_file))

    return matches


def main():
    parser = argparse.ArgumentParser(
        description="Search toolkit modules by keyword or phrase."
    )
    parser.add_argument("query", help="Keyword or phrase to search for")
    parser.add_argument(
        "--category",
        help="Limit search to a specific category",
    )

    args = parser.parse_args()

    matches = search_modules(args.query, args.category)

    if not matches:
        print(f"No modules found matching '{args.query}'.")
        return 1

    print(f"Search results for: {args.query}")
    print(f"Matches found: {len(matches)}\n")

    for category, module, path in matches:
        print(f"[{category}] {module}")
        print(f"  File: {path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

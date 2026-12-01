#!/usr/bin/env python3

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

SKILLS_DIR = Path("skills")

LINK_PATTERN = re.compile(
    r'(?<!!)\[[^\]]*\]\((?:<([^>]+)>|([^\s)]+))'
    r'(?:\s+"[^"]*")?\)'
)


def extract_links(content):
    return [
        angle_link or regular_link
        for angle_link, regular_link in LINK_PATTERN.findall(content)
    ]


def is_external_link(link):
    parsed = urlparse(link)
    return bool(parsed.scheme or parsed.netloc)


def check_links():
    broken_links = []
    files_checked = 0
    links_checked = 0

    for skill_file in sorted(SKILLS_DIR.rglob("SKILL.md")):
        files_checked += 1

        try:
            content = skill_file.read_text(encoding="utf-8")
        except OSError as error:
            broken_links.append(
                f"{skill_file}: unable to read file ({error})"
            )
            continue

        for link in extract_links(content):
            if is_external_link(link) or link.startswith("#"):
                continue

            links_checked += 1

            parsed = urlparse(link)
            local_path = unquote(parsed.path)

            if not local_path:
                continue

            if local_path.startswith("/"):
                target = Path(".") / local_path.lstrip("/")
            else:
                target = skill_file.parent / local_path

            if not target.exists():
                broken_links.append(
                    f"{skill_file}: broken link '{link}'"
                )

    print("Local Link Check")
    print("----------------")
    print(f"Skill files checked: {files_checked}")
    print(f"Local links checked: {links_checked}")
    print(f"Broken links found: {len(broken_links)}")

    if broken_links:
        print("\nBroken references:")

        for broken_link in broken_links:
            print(f"✗ {broken_link}")

        return 1

    print("\n✓ All local links are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(check_links())

"""Build a compatible content copy without changing immutable raw sources."""

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "tmp/hugo-content"


def normalize_frontmatter(text):
    start = re.match(r"\A\s*---[ \t]*\r?\n", text)
    if not start:
        return text
    end = re.search(r"(?m)^---[ \t]*\r?$", text[start.end():])
    if not end:
        return text
    stop = start.end() + end.start()
    frontmatter = text[start.end():stop]
    keys = list(re.finditer(r"(?m)^([A-Za-z_][\w-]*)\s*:", frontmatter))
    last = {key.group(1): i for i, key in enumerate(keys)}
    if len(last) == len(keys):
        return text
    parts = [frontmatter[:keys[0].start()]]
    for i, key in enumerate(keys):
        if last[key.group(1)] == i:
            limit = keys[i + 1].start() if i + 1 < len(keys) else len(frontmatter)
            parts.append(frontmatter[key.start():limit])
    return text[:start.end()] + "".join(parts) + text[stop:]


def main():
    shutil.rmtree(OUTPUT, ignore_errors=True)
    shutil.copytree(ROOT / "content", OUTPUT)
    count = 0
    for path in OUTPUT.rglob("*.md"):
        source = path.read_text()
        normalized = normalize_frontmatter(source)
        if normalized != source:
            path.write_text(normalized)
            count += 1
    print(f"Prepared content; normalized {count} legacy frontmatter files.")


if __name__ == "__main__":
    main()

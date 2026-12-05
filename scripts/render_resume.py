"""Refresh month-level employment durations, then render the resume."""

import argparse
import re
import shutil
from datetime import date
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def compact_talks_typst(source, entries):
    """Apply compact historical rows only inside the Talks & Workshops section."""
    import json

    entries = [entry for entry in entries if isinstance(entry, dict)]
    if not any(entry.get("layout") == "compact" for entry in entries):
        return source

    start = source.index("== Talks & Workshops\n")
    end = source.find("\n== ", start + 1)
    if end == -1:
        end = len(source)
    section = source[start:end]
    pattern = re.compile(
        r"^#regular-entry\(\n  \[\n(.*?)\n  \],\n  \[\n(.*?)\n  \],\n\)\n",
        re.M | re.S,
    )
    if len(list(pattern.finditer(section))) != len(entries):
        raise ValueError("Talk layout does not match the source records")
    entry_iterator = iter(entries)

    def replace_row(match):
        entry = next(entry_iterator)
        if entry.get("layout") != "compact":
            return match.group(0)
        main = match.group(1).strip()
        if not main.startswith("#strong[") or not main.endswith("]"):
            raise ValueError("Unexpected compact talk markup")
        main = main[len("#strong["):-1]
        label = json.dumps(entry["compact_date"], ensure_ascii=False)
        return (
            "#block(above: 0.12em, below: 0.12em, inset: (left: 0.2cm, right: 0.2cm))[\n"
            "  #set text(size: 9.5pt)\n"
            "  #set par(leading: 0.35em, justify: false)\n"
            "  #grid(columns: (1fr, 3cm), column-gutter: 0.1cm, align: (left, right),\n"
            f"    [{main}],\n"
            f"    [#text({label})],\n"
            "  )\n]\n#v(0.35em, weak: false)\n"
        )

    return source[:start] + pattern.sub(replace_row, section) + source[end:]


def month_index(value):
    parsed = date.fromisoformat(f"{value}-01")
    return parsed.year * 12 + parsed.month - 1


def employment_months(role, as_of):
    """Include a closed role's end month; exclude the incomplete current month."""
    start = month_index(role["start_date"])
    current = as_of.year * 12 + as_of.month - 1
    end_date = role.get("end_date", "present")
    end = current if end_date == "present" else month_index(end_date) + 1
    if start > current or (end_date != "present" and end <= start):
        raise ValueError(f"Invalid employment dates for {role['company']}")
    return set(range(start, min(end, current)))


def duration_label(months):
    years, remaining = divmod(months, 12)
    parts = []
    if years:
        parts.append(f"{years} year{'s' if years != 1 else ''}")
    if remaining:
        parts.append(f"{remaining} month{'s' if remaining != 1 else ''}")
    return " ".join(parts) or "Less than 1 month"


def refresh_experience(document, as_of):
    sections = document["cv"]["sections"]
    total, devops = set(), set()
    for role in sections["Work Experience"]:
        months = employment_months(role, as_of)
        if str(role.get("summary", "")).startswith("Tenure:"):
            role.pop("summary")
        total.update(months)
        position = role["position"].casefold()
        if any(term in position for term in ("devops", "site reliability", "sre")):
            devops.update(months)
    prefix = (
        f"{duration_label(len(total))} of professional engineering experience, including "
        f"{duration_label(len(devops))} in DevOps/SRE"
    )
    for i, paragraph in enumerate(sections["Summary"]):
        if " of professional engineering experience, including " in paragraph:
            sections["Summary"][i] = re.sub(
                r"^.*? of professional engineering experience, including .*? in DevOps/SRE",
                prefix, paragraph,
            )
            break
    else:
        raise ValueError("Missing generated experience prefix in Summary")
    document["settings"]["current_date"] = as_of.isoformat()
    return len(total), len(devops)


def main():
    from io import StringIO
    from ruamel.yaml import YAML
    import typst
    from rendercv.cli.app import app
    from rendercv.renderer.pdf_png import get_typst_compiler
    import tempfile

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, default=date.today())
    args = parser.parse_args()
    source = ROOT / "data/resume/cv.yaml"
    output = ROOT / "tmp/resume"
    output.mkdir(parents=True, exist_ok=True)
    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.width = 100
    yaml.indent(mapping=2, sequence=4, offset=2)
    document = yaml.load(source)
    total, devops = refresh_experience(document, args.date)
    buffer = StringIO()
    yaml.dump(document, buffer)
    formatted = "\n".join(line.rstrip() for line in buffer.getvalue().splitlines()) + "\n"
    if yaml.load(formatted) != document:
        raise ValueError("Formatting changed resume content")
    source.write_text(formatted, encoding="utf-8")
    print(f"Engineering: {duration_label(total)}; DevOps/SRE: {duration_label(devops)}")

    # Keep all renderer temporary files and downloaded Typst packages repo-local.
    tempfile.tempdir = str(ROOT / "tmp")
    typst.Compiler = partial(typst.Compiler, package_cache_path=str(ROOT / "tmp/typst-cache"))
    generated = output / "Che_Chia_Chang_CV.pdf"
    generated.unlink(missing_ok=True)
    typst_source = output / "Che_Chia_Chang_CV.typ"
    typst_source.unlink(missing_ok=True)
    app([
        "render", str(source), "--output-folder", str(output),
        "--dont-generate-markdown", "--dont-generate-png", "--dont-generate-pdf",
    ], standalone_mode=False)
    if not typst_source.exists():
        raise ValueError("RenderCV did not generate Typst; check resume validation errors")
    typst_source.write_text(compact_talks_typst(
        typst_source.read_text(), document["cv"]["sections"]["Talks & Workshops"],
    ))
    get_typst_compiler(source, output).compile(input=typst_source, format="pdf", output=generated)
    destination = ROOT / "static/resume/Che_Chia_Chang_CV.pdf"
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(generated, destination)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
parse_writeups.py - turn the CyLabAcademyWriteups GitHub repo into writeups-data.js

Usage:
    python scripts/parse_writeups.py
    python scripts/parse_writeups.py --local ../../CyLabAcademyWriteups
    python scripts/parse_writeups.py --check

Run from the CyLabWriteupsWebsite/ folder. Pulls every write-up .md file
from github.com/ZackCrawford/CyLabAcademyWriteups (public repo, no auth needed)
and writes a single JS data file the site reads. Re-run any time new
solves are pushed to that repo. --local reads a local copy of the repo
instead, to preview write-up edits before pushing them. --check writes
nothing and reports whether the site's copy is behind the repo (exit code 1
if it is), listing the challenges that are new, removed or changed.

No installs needed - uses only the Python standard library.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO = "ZackCrawford/CyLabAcademyWriteups"
BRANCH = "main"
ROOT = "Writeups"
API_TREE = f"https://api.github.com/repos/{REPO}/git/trees/{BRANCH}?recursive=true"
RAW_BASE = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/"
DIFFICULTIES = {"easy", "medium", "hard"}

LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def http_get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "ctf-site-builder"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def fetch_tree() -> list:
    return json.loads(http_get(API_TREE))["tree"]


def fetch_raw(path: str) -> str:
    url = RAW_BASE + urllib.parse.quote(path, safe="/")
    return http_get(url).decode("utf-8")


def slugify(*parts: str) -> str:
    s = "-".join(parts).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def parse_info_table(md: str) -> dict:
    m = re.search(r"<table>(.*?)</table>", md, re.S)
    info = {}
    if not m:
        return info
    for row in re.findall(r"<tr>(.*?)</tr>", m.group(1), re.S):
        cells = re.findall(r"<td>(.*?)</td>", row, re.S)
        if len(cells) != 2:
            continue
        key = re.sub(r"</?strong>", "", cells[0]).strip()
        val = re.sub(r"<.*?>", "", cells[1]).strip()
        info[key] = val
    return info


def extract_links(text: str) -> list:
    return [{"text": t.strip(), "url": u.strip()} for t, u in LINK_RE.findall(text)]


def parse_solve(md: str, fallback_title: str) -> dict:
    md = md.replace("\r\n", "\n").replace("\r", "\n")
    md = md.replace("—", " - ")

    title_m = re.search(r"\*\*\*(.+?)\*\*\*", md)
    title = title_m.group(1).strip() if title_m else fallback_title

    info = parse_info_table(md)
    event = info.get("Event", "").strip()
    author = info.get("Author", "").strip()

    desc = ""
    dm = re.search(r"\*\*Description:\*\*\s*\n(.*?)\n---", md, re.S)
    if dm:
        desc = dm.group(1).strip()

    hints = [h.strip() for h in re.findall(r"^>\s*\*\*Hint:\*\*\s*(.+)$", md, re.M)]

    # Leftover prose between the description and "## Solution" - e.g. an
    # "Extra Note" aside - minus hint lines and the unfilled
    # "**Connect via xxx:**" boilerplate stub some files still carry.
    notes = ""
    tail_m = re.search(
        r"\*\*Description:\*\*.*?\n---\n(.*?)##\s*\*\*Solution\*\*", md, re.S
    )
    if tail_m:
        kept = []
        for seg in tail_m.group(1).split("---"):
            seg = seg.strip()
            if not seg or re.match(r"^>\s*\*\*Hint:\*\*", seg):
                continue
            if "**connect via" in seg.lower() and "xxx" in seg.lower():
                continue
            kept.append(seg)
        notes = "\n\n".join(kept).strip()

    sol = ""
    sm = re.search(
        r"##\s*\*\*Solution\*\*\s*\n(.*?)\n##\s*\*\*References\*\*", md, re.S
    )
    if sm:
        sol = sm.group(1).strip()

    refs = []
    rm = re.search(r"##\s*\*\*References\*\*\s*\n(.*)$", md, re.S)
    if rm:
        refs = extract_links(rm.group(1))

    flags = re.findall(r"picoCTF\{[^}]*\}", sol)
    flag = flags[-1] if flags else None

    return {
        "title": title,
        "event": event,
        "author": author,
        "description": desc,
        "hints": hints,
        "notes": notes,
        "solutionMd": sol,
        "references": refs,
        "flag": flag,
    }


def local_source(folder: Path):
    """Same tree/raw interface as the GitHub fetchers, backed by a local copy."""
    tree = [{"type": "blob", "path": p.relative_to(folder).as_posix()}
            for p in sorted(folder.rglob("*")) if p.is_file() and ".git" not in p.parts]
    return tree, lambda path: (folder / path).read_text(encoding="utf-8")


OUT = Path("data/writeups-data.js")


def build_entries(tree: list, read, strict: bool = False) -> list:
    """Parse every write-up in the tree. strict=True stops on a failed fetch
    instead of skipping it (a skipped file would look like a removed solve)."""
    entries = []
    seen_slugs = set()

    for node in tree:
        if node["type"] != "blob":
            continue
        path = node["path"]
        if not path.startswith(ROOT + "/"):
            continue
        parts = path[len(ROOT) + 1 :].split("/")
        if len(parts) != 3:
            continue
        category, difficulty, filename = parts
        if difficulty.lower() not in DIFFICULTIES:
            continue
        if not filename.lower().endswith(".md") or filename.lower() == "info.md":
            continue

        if not strict:
            print(f"  {path}")
        try:
            md = read(path)
        except (urllib.error.URLError, OSError) as e:
            if strict:
                sys.exit(f"Could not fetch {path}: {e}")
            print(f"  ! failed to fetch {path}: {e} - skipping", file=sys.stderr)
            continue

        rec = parse_solve(md, fallback_title=Path(filename).stem)
        rec["category"] = category
        rec["difficulty"] = difficulty

        base_slug = slugify(category, difficulty, rec["title"])
        slug = base_slug
        n = 2
        while slug in seen_slugs:
            slug = f"{base_slug}-{n}"
            n += 1
        seen_slugs.add(slug)
        rec["slug"] = slug

        entries.append(rec)

    entries.sort(key=lambda r: (r["category"], r["difficulty"], r["title"]))
    return entries


def render(entries: list) -> str:
    return (
        "// Generated by parse_writeups.py - do not edit by hand.\n"
        "// Re-run the script after pushing new solves to the GitHub repo.\n"
        "const SOLVES = " + json.dumps(entries, indent=2, ensure_ascii=False) + ";\n"
    )


def check(entries: list, source: str) -> int:
    """Compare the committed data file with what the repo would produce now."""
    if not OUT.exists():
        print(f"{OUT} does not exist yet - run without --check to create it.")
        return 1
    current = OUT.read_text(encoding="utf-8").replace("\r\n", "\n")
    if current == render(entries):
        print(f"Up to date: {OUT} matches {source} ({len(entries)} solves).")
        return 0

    m = re.search(r"const SOLVES = (\[.*\]);", current, re.S)
    old = {r["slug"]: r for r in json.loads(m.group(1))} if m else {}
    new = {r["slug"]: r for r in entries}
    print(f"Out of date: {OUT} differs from {source}.")
    for label, slugs in (
        ("new in repo", sorted(new.keys() - old.keys())),
        ("removed from repo", sorted(old.keys() - new.keys())),
        ("changed", sorted(k for k in new.keys() & old.keys() if new[k] != old[k])),
    ):
        for slug in slugs:
            print(f"  {label}: {slug}")
    print("Run the script without --check to update it, then commit the result.")
    return 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--local", type=Path, help="read write-ups from a local copy of the repo")
    ap.add_argument("--check", action="store_true",
                    help="only report whether the data file is behind the repo; writes nothing")
    args = ap.parse_args()

    if args.local:
        print(f"Reading local copy {args.local}...")
        tree, read = local_source(args.local)
    else:
        print("Fetching repo tree...")
        tree, read = fetch_tree(), fetch_raw

    entries = build_entries(tree, read, strict=args.check)
    if args.check:
        sys.exit(check(entries, str(args.local) if args.local else REPO))

    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        f.write(render(entries))
    print(f"Wrote {len(entries)} solve(s) to {OUT}")


if __name__ == "__main__":
    main()

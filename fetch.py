#!/usr/bin/env python3
"""Copies the documentation of the PhraseLock repositories into content/ for the website.

Usage: python3 fetch.py <folder that contains the repositories>   (default: ..)

The texts are written in the repositories only. content/bridge and content/admin are
created again at every run, do not edit them. Two things are adapted in the copies:
  - links between the repositories lead to the page of the website, links to files that
    are not on the website lead to GitHub
  - lists are indented by 4 spaces, as the website generator needs it (GitHub takes 2 or 3)
Pages with a diagram also get the line that loads Mermaid from this website.
"""
import os, re, shutil, sys

BASE = sys.argv[1] if len(sys.argv) > 1 else ".."
OUT = "content"
GITHUB = "https://github.com/phraselock/"

# name on the website, folder, repository on GitHub, files
SOURCES = [
    ("bridge", ["PhraseLock-Bridge"], "PhraseLock-Bridge", [
        "README.md", "docs/prerequisites.md", "docs/server-files.md",
        "docs/PhraseLock_Prerequisites_EN.pdf", "docs/PhraseLock_Prerequisites_DE.pdf"]),
    ("admin", ["plp-admin", "PhraseLock-Admin"], "PhraseLock-Admin", [
        "README.md", "docs/users-and-smartcards.md", "docs/fido2.md", "docs/certificates.md", "docs/database.md",
        "docs/development.md", "docs/smartcard-lab-samba.md", "scripts/smartcard/README.md"]),
]

FENCE = re.compile(r"^(\s*)(```+|~~~+)")
ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])(\s+)")
# the line in the READMEs that leads to this website, not needed on the website itself
OWN_LINK = "All documentation, with search: [docs.phraselock.com](https://docs.phraselock.com)\n\n"
MERMAID = "vendor/mermaid/mermaid.min.js"   # without it the website generator loads it from unpkg.com
LINK = re.compile(r"(\]\()([^)\s]+)(\))")


def on_website(repo, path):
    """Path of a file in content/, or None if it is not on the website."""
    for site, _, name, files in SOURCES:
        if name == repo and path in files:
            return f"{site}/{path}"
    return None


def adapt_link(target, repo, page):
    if target.startswith("#"):
        return target
    address, _, anchor = target.partition("#")
    anchor = "#" + anchor if anchor else ""
    if address.startswith("http"):
        match = re.fullmatch(re.escape(GITHUB) + r"([\w.-]+?)/?(?:/blob/main/(.+))?", address)
        if not match:
            return target
        to_repo, path = match.group(1), match.group(2) or "README.md"
        found = on_website(to_repo, path)
        if not found:
            return target
    else:
        path = os.path.normpath(os.path.join(os.path.dirname(page), address))
        found = on_website(repo, path)
        if not found:
            return f"{GITHUB}{repo}/blob/main/{path}{anchor}"
    here = os.path.dirname(on_website(repo, page))
    return os.path.relpath(found, here) + anchor


def adapt(text, repo, page):
    result, fence, shift = [], None, 0
    offsets = []                      # content column of every open list item
    in_list = False                   # the lines since the last blank line or code block belong to list items
    for line in text.split("\n"):
        mark = FENCE.match(line)
        if fence:
            indent = len(line) - len(line.lstrip())
            result.append(" " * max(0, indent + shift) + line.lstrip() if line.strip() else line)
            if mark and mark.group(2).startswith(fence) and line.strip() == mark.group(2):
                fence, in_list = None, False
            continue
        if not line.strip():
            result.append(line)
            in_list = False
            continue
        indent = len(line) - len(line.lstrip())
        blank_before = not result or not result[-1].strip()
        item = ITEM.match(line)
        if item or blank_before or mark:
            while offsets and indent < offsets[-1]:
                offsets.pop()
        depth = len(offsets)
        if item:
            if not blank_before and not in_list:
                result.append("")     # a list needs a blank line before it
            in_list = True
            offsets.append(len(item.group(0)))
        if mark:
            fence, shift = mark.group(2), 4 * depth - indent
        line = " " * (4 * depth) + line.lstrip()
        if not mark:
            line = LINK.sub(lambda m: m.group(1) + adapt_link(m.group(2), repo, page) + m.group(3), line)
        result.append(line)
    if "```mermaid" in text:
        here = os.path.dirname(on_website(repo, page))
        result += ["", f'<script src="{os.path.relpath(MERMAID, here)}"></script>', ""]
    return "\n".join(result)


for site, folders, repo, files in SOURCES:
    folder = next((os.path.join(BASE, f) for f in folders if os.path.isdir(os.path.join(BASE, f))), None)
    if not folder:
        sys.exit(f"{repo} not found in {BASE}")
    shutil.rmtree(os.path.join(OUT, site), ignore_errors=True)
    for name in files:
        target = os.path.join(OUT, site, name)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        if name.endswith(".md"):
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                text = f.read()
            with open(target, "w", encoding="utf-8") as f:
                f.write(adapt(text.replace(OWN_LINK, ""), repo, name))
        else:
            shutil.copyfile(os.path.join(folder, name), target)
    print(f"{site}: {len(files)} files from {folder}")

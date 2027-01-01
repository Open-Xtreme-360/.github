#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Where each part of a project came from, so that any of it can be found and taken out.

  origins.py report  <repository>            how much is the project's, adapted from others and others' own, and who sent it
  origins.py check   <repository>            fails if a source file doesn't say its license, or an origin isn't in the notices
  origins.py compare <repository> <folder>   code that is the same as in another project, with names changed or not
  origins.py who     <repository> <author>   what one person sent: the files, and the commits to undo

A file with code adapted from elsewhere says so at its top: "Origin: https://... (License)". What is others' own stays in
third_party.
"""
import collections
import pathlib
import re
import subprocess
import sys

CODE = {".c", ".cc", ".cpp", ".h", ".hpp", ".inc", ".py", ".js", ".mjs", ".vue", ".css", ".sh", ".hlsl", ".S"}
LICENSE = re.compile(r"SPDX-License-Identifier: *([^\s*>]+)")
ORIGIN = re.compile(r"Origin: *https?://(?:www\.)?([^\s)]+)")
TOKEN = re.compile(r"""//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|[A-Za-z_]\w*|\d[\w.]*|[^\s\w]""", re.S)
SAME, RENAMED = 40, 70  # tokens in a row that are too many to be by chance, as they are and with the names changed
VARIED = 14  # different ones among them, as tables and lists of zeros are alike everywhere
HEAD = 2500


def git(repository, *arguments):
    return subprocess.run(["git", "-C", repository, *arguments], capture_output=True, text=True, errors="replace", check=True).stdout


def sources(repository):
    """The project's own source files, and how many lines each has."""
    for line in git(repository, "ls-files", "-s").splitlines():
        mode, path = line.split(None, 1)[0], line.split("\t", 1)[1]
        file = pathlib.Path(repository, path)
        if mode != "160000" and file.suffix in CODE and file.is_file():
            yield path, file.read_text(encoding="utf-8", errors="replace")


def is_others(path):
    return path.startswith("third_party/")


def check(repository):
    notices = pathlib.Path(repository, "THIRD_PARTY_NOTICES.md")
    known = notices.read_text(encoding="utf-8").lower() if notices.is_file() else ""
    wrong = []
    for path, text in sources(repository):
        if is_others(path):
            continue
        if not LICENSE.search(text[:HEAD]) and not ORIGIN.search(text[:HEAD]):
            wrong.append(f"{path}: no SPDX-License-Identifier")
        wrong += [f"{path}: {origin} is not in THIRD_PARTY_NOTICES.md" for origin in ORIGIN.findall(text[:HEAD]) if origin.lower().rstrip("/.") not in known]
    print("\n".join(wrong) or "Every source file says its license, and every origin is in the notices.")
    return bool(wrong)


def report(repository):
    lines, adapted, people = collections.Counter(), [], collections.Counter()
    for path, text in sources(repository):
        kind = "others', in third_party" if is_others(path) else "adapted from others" if ORIGIN.search(text[:HEAD]) else "the project's"
        lines[kind] += text.count("\n")
        if kind.startswith("adapted"):
            adapted.append(f"  {path}: {', '.join(ORIGIN.findall(text[:HEAD]))}")
        if not is_others(path):
            people.update(line[7:] for line in git(repository, "blame", "--line-porcelain", "HEAD", "--", path).splitlines() if line.startswith("author "))
    total = sum(lines.values()) or 1
    for kind, count in lines.most_common():
        print(f"{count:7} lines {100 * count / total:5.1f}%  {kind}")
    print("\n".join(adapted))
    print("sent by: " + ", ".join(f"{name} ({count} lines)" for name, count in people.most_common()))


def tokens(text):
    """Each with its line, and as a plain name if it is one."""
    found, line, at = [], 1, 0
    for token in TOKEN.finditer(text):
        line += text.count("\n", at, token.start())
        at, word = token.start(), token[0]
        if not word.startswith(("//", "/*")):
            found.append((word, "n" if word[0].isalpha() or word[0] == "_" else word, line))
    return found


def runs(found, which, length):
    words = [token[which] for token in found]
    for i in range(len(words) - length + 1):
        piece = words[i:i + length]
        if len(set(piece)) >= VARIED:
            yield hash(tuple(piece)), i


def compare(repository, folder):
    theirs = ({}, {})
    for file in pathlib.Path(folder).rglob("*"):
        if file.suffix in CODE and file.is_file() and ".git" not in file.parts:
            found = tokens(file.read_text(encoding="utf-8", errors="replace"))
            for which, length in enumerate((SAME, RENAMED)):
                for piece, i in runs(found, which, length):
                    theirs[which].setdefault(piece, (str(file.relative_to(folder)), found[i][2]))
    alike = 0
    for path, text in sources(repository):
        if is_others(path):
            continue
        found, last = tokens(text), 0
        places = {}
        for which, length in enumerate((SAME, RENAMED)):
            for piece, i in runs(found, which, length):
                if piece in theirs[which]:
                    places.setdefault(found[i][2], (found[i + length - 1][2], theirs[which][piece], ("the same", "names changed")[which]))
        for start, (end, (file, line), how) in sorted(places.items()):
            if start > last:
                print(f"{path}:{start}-{end} is like {file}:{line} ({how})")
                alike += 1
            last = max(last, end)
    print(f"{alike} places alike")
    return alike


def who(repository, author):
    files = collections.Counter()
    for path, _ in sources(repository):
        mine = sum(line == "author " + author for line in git(repository, "blame", "--line-porcelain", "HEAD", "--", path).splitlines())
        if mine:
            files[path] = mine
    print("\n".join(f"{count:6} lines  {path}" for path, count in files.most_common()) or "Nothing of theirs is left.")
    print(git(repository, "log", "--fixed-strings", f"--author={author}", "--format=%h %ad %s", "--date=short"), end="")


if __name__ == "__main__":
    commands = {"report": (report, 1), "check": (check, 1), "compare": (compare, 2), "who": (who, 2)}
    run, count = commands.get(sys.argv[1] if len(sys.argv) > 1 else "", (None, 0))
    if not run or len(sys.argv) != 2 + count:
        sys.exit(__doc__)
    result = run(*sys.argv[2:])
    sys.exit(1 if run is check and result else 0)

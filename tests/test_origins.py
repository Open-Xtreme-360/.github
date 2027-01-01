#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Copies are found, with their names changed too, and what has no license or credit doesn't pass."""
import contextlib
import io
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "tools"))
import origins  # noqa: E402

CODE = pathlib.Path(origins.__file__).read_text(encoding="utf-8")
PIECE = CODE[CODE.index("def compare"):CODE.index("def who")]


class Origins(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.ours, self.theirs = pathlib.Path(folder.name, "ours"), pathlib.Path(folder.name, "theirs")
        self.ours.mkdir()
        self.theirs.mkdir()
        (self.theirs / "a.py").write_text(PIECE)
        self.git("init", "-q")

    def git(self, *arguments):
        subprocess.run(["git", "-C", self.ours, "-c", "user.name=Ana", "-c", "user.email=ana@example.com", *arguments], check=True)

    def write(self, name, text):
        (self.ours / name).write_text(text)
        self.git("add", name)

    def run_quiet(self, run, *arguments):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            result = run(str(self.ours), *arguments)
        return result, said.getvalue()

    def test_compare(self):
        names = {}
        self.write("own.py", CODE[:CODE.index("def compare")])
        self.assertEqual(self.run_quiet(origins.compare, self.theirs)[0], 0)
        self.write("same.py", "x = 1\n" + PIECE)
        self.assertIn("same.py", self.run_quiet(origins.compare, self.theirs)[1])
        self.write("renamed.py", re.sub(r"\b[A-Za-z_]\w*", lambda word: names.setdefault(word[0], f"v{len(names)}"), PIECE))
        self.assertIn("names changed", self.run_quiet(origins.compare, self.theirs)[1])

    def test_check(self):
        self.write("a.c", "// SPDX-License-Identifier: MIT\n")
        self.assertFalse(self.run_quiet(origins.check)[0])
        self.write("b.c", "int b;\n")
        self.assertIn("b.c: no SPDX", self.run_quiet(origins.check)[1])
        self.write("b.c", "// SPDX-License-Identifier: MIT\n// Origin" ": https://example.com/project (MIT)\n")
        self.assertIn("example.com/project is not in", self.run_quiet(origins.check)[1])
        self.write("THIRD_PARTY_NOTICES.md", "[Project](https://example.com/project) MIT\n")
        self.assertFalse(self.run_quiet(origins.check)[0])

    def test_who(self):
        self.write("a.c", "// SPDX-License-Identifier: MIT\nint a;\n")
        self.git("commit", "-q", "-m", "feat: a")
        said = self.run_quiet(origins.who, "Ana")[1]
        self.assertIn("2 lines  a.c", said)
        self.assertIn("feat: a", said)
        self.assertIn("Nothing of theirs", self.run_quiet(origins.who, "Bia")[1])


if __name__ == "__main__":
    unittest.main()

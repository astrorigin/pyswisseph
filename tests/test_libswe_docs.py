# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Exercise the manual review workflow without Git or a libswe checkout."""

import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


TOOL = Path(__file__).resolve().parents[1] / "tools" / "libswe_docs.py"
CODE = "```c\n# example\n```"
GENERAL = f"Intro\n# A\n{CODE}\n## Same\nfirst\n## Same\n| -1 |\n"
PAGE = ".. libswe-source: G003 SWE-027\n\nPython advice.\n"


class TestManualReview(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        for folder in ("docs", "tools", "libswe/doc"):
            (root / folder).mkdir(parents=True)
        self.tool = root / "tools/libswe_docs.py"
        shutil.copyfile(TOOL, self.tool)
        self.page = root / "docs/page.rst"
        self.page.write_text(PAGE)
        (root / "BUGS.txt").write_text("SWE-027  Settings\n")
        self.source = root / "libswe/doc/swisseph.md"
        self.source.write_text(GENERAL)
        (root / "libswe/doc/swephprg.md").write_text("Summary\n")
        self.map = root / "tools/libswe_docs.tsv"
        entries = [
            ("G000", "Intro", "page.rst", "<preamble>"),
            ("G001", CODE, "page.rst", "# A"),
            ("G002", "first", "page.rst", "## Same"),
            ("G003", "| -1 |", "+page.rst", "## Same"),
            ("P000", "Summary", "omit: C only", "<preamble>"),
        ]
        self.original = "".join(
            f"{key}\t{hashlib.sha256(body.encode()).hexdigest()}\t{dest}\t{title}\n"
            for key, body, dest, title in entries)
        self.map.write_text(self.original)

    def sync(self, *args, status=0, error=""):
        result = subprocess.run(
            [sys.executable, "-B", str(self.tool), "sync", *args],
            capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, status, result.stderr + result.stdout)
        self.assertEqual(result.stderr, error)
        return result.stdout.splitlines()

    def test_line_shift_and_fenced_heading(self):
        self.source.write_text("\n\n" + GENERAL)
        lines = self.sync("--list")
        self.assertEqual(lines[3], "UNCHANGED G003 swisseph.md:10 ## Same -> page.rst:1 SWE-027")
        self.assertEqual(lines[4], "UNCHANGED P000 swephprg.md:1 <preamble> -> omit: C only")
        self.assertEqual(lines[5], "UNCHANGED 5  CHANGED 0  NEW 0  REMOVED 0  ACCEPTED 0")

    def test_review_only_selected_changes(self):
        self.source.write_text(GENERAL.replace("-1", "+1").replace("example", "Example"))
        self.assertEqual(self.sync(status=1), [
            "CHANGED G001 swisseph.md:2 # A -> page.rst",
            "CHANGED G003 swisseph.md:8 ## Same -> page.rst:1 SWE-027",
            "UNCHANGED 3  CHANGED 2  NEW 0  REMOVED 0  ACCEPTED 0"])
        self.assertEqual(self.map.read_text(), self.original)
        self.sync("--accept", "G003", "G999", status=1,
                  error="documentation map: not changed or unknown: G999\n")
        self.assertEqual(self.map.read_text(), self.original)
        lines = self.sync("--accept", "G003", status=1)
        self.assertEqual(lines[-1], "UNCHANGED 3  CHANGED 1  NEW 0  REMOVED 0  ACCEPTED 1")
        self.assertEqual(self.map.read_text(), self.original.replace(
            hashlib.sha256(b"| -1 |").hexdigest(), hashlib.sha256(b"| +1 |").hexdigest()))
        self.sync("--accept", "G001")
        self.assertEqual(self.sync(), ["UNCHANGED 5  CHANGED 0  NEW 0  REMOVED 0  ACCEPTED 0"])
        self.assertEqual(self.page.read_text(), PAGE)

    def test_moved_heading_needs_manual_review(self):
        self.source.write_text(GENERAL.replace("Intro", "Changed").replace(
            "first\n", "first\n# B\n"))
        self.assertEqual(self.sync(status=1)[1:4], [
            "NEW swisseph.md:8 # B (add a G ID under <preamble>)",
            "NEW swisseph.md:9 ## Same (add a G ID under <preamble> / # B)",
            "REMOVED G003 swisseph.md ## Same -> page.rst:1 SWE-027"])
        self.sync("--accept", "G000", status=1, error=(
            "documentation map: resolve new and removed sections before accepting changes\n"))
        self.assertEqual(self.map.read_text(), self.original)

    def test_invalid_links(self):
        for page, message in [
            ("", "missing source annotations: G003"),
            (PAGE + PAGE, "page.rst:4: unexpected or duplicate annotation G003"),
            (PAGE.replace("G003", "G002"), "page.rst:1: unexpected or duplicate annotation G002"),
            (PAGE.replace("027", "999"), "page.rst:1: unknown issue SWE-999"),
            (PAGE.replace(":", "::"), "page.rst:1: invalid source annotation"),
        ]:
            with self.subTest(message=message):
                self.page.write_text(page)
                self.sync(status=1, error=f"documentation map: {message}\n")
        self.page.unlink()
        self.sync(status=1, error=(
            "documentation map: G000: unknown page or missing omission reason: page.rst\n"))

    def test_new_entry_requires_explicit_review(self):
        self.source.write_text(GENERAL + "# B\n")
        self.map.write_text(self.original + "G004\t-\tpage.rst\t# B\n")
        self.assertEqual(self.sync(status=1)[0], "CHANGED G004 swisseph.md:10 # B -> page.rst")
        self.sync("--accept", "G004")
        self.assertEqual(self.sync(), ["UNCHANGED 6  CHANGED 0  NEW 0  REMOVED 0  ACCEPTED 0"])

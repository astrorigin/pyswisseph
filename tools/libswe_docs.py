# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Compare the Sphinx manual with the libswe documentation.

The general chapters and appendices of docs/ copy libswe/doc/swisseph.md,
adapted for Python, with notes where Pyswisseph or libswe differ. The
programmers manual replaces libswe/doc/swephprg.md with the docstrings of
the Python API. After a libswe upgrade, run from the repository root:

    python tools/libswe_docs.py changes OLD_REVISION

lists the paragraphs of both Markdown files that are new, changed (with
the changed words) or removed since OLD_REVISION, the previous commit of
the libswe submodule (the Markdown files exist since its commit aa2cae7,
libswe 2.10.04); markup changes are ignored. Carry each change into docs/
or into the docstrings. Then

    python tools/libswe_docs.py missing --doc swephprg.md --build-dir build

lists the upstream paragraphs that have no close counterpart in docs/ or,
with --build-dir, in the docstrings of the built package (--lines START
END limits the search: the summary of C functions and the chapters on the
DLLs at the end of swephprg.md have no counterpart);

    python tools/libswe_docs.py diff START END FILE.rst...

compares Markdown lines START to END word by word with the given files
(relative to docs/; --content-only ignores differences of case,
punctuation, numbers and words of one or two letters); and

    python tools/libswe_docs.py convert START END

prints Markdown lines START to END as reStructuredText, to be edited
before use (images, links, notes). Line numbers are those printed by the
other commands. --doc selects the Markdown file (default swisseph.md).

The matching above is approximate. For deterministic coverage run:

    python tools/libswe_docs.py sync

See tools/libswe_docs.md for the section map and review procedure.
Only sync --accept ID ... changes the map. No command rewrites the manual.
"""

import argparse
import difflib
import hashlib
import re
import subprocess
import sys
import textwrap
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MD_DIR = ROOT / "libswe" / "doc"
DOCS = ROOT / "docs"
DOC_FILES = ("swisseph.md", "swephprg.md")


# Paragraph extraction and matching

def normalize(text):
    """Return the words of text without markup, in lowercase."""
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)(\{[^}]*\})?", " ", text)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\[([^\]]*)\]\{[^}]*\}", r"\1", t)
    t = re.sub(r"\{#[^}]*\}", " ", t)
    t = re.sub(r"`([^`<]*?)\s*<[^>]*>`_+", r"\1", t)
    t = re.sub(r":[a-z:]+:`~?([^`]*)`", r"\1", t)
    t = re.sub(r"<[^>]*>", " ", t)
    t = t.replace("\\", "")
    t = re.sub(r"[`*_|]", " ", t).lower()
    t = re.sub(r"\bswe[_.]", "", t)
    t = re.sub(r"\(\s*\)", "", t)
    return re.sub(r"[^a-z0-9.%+-]+", " ", t).split()


def _paragraph(out, buf, where, line, minimum=6):
    if not buf:
        return
    text = " ".join(s.strip() for s in buf)
    words = normalize(text)
    if len(words) >= minimum and not re.fullmatch(r"[|:\- ]+", text):
        out.append((where, line, text, words))


def md_paragraphs(text, minimum=6):
    """Return (section, line, text, words) for each Markdown paragraph.

    Each table row counts as a paragraph. Paragraphs of fewer than
    minimum words are left out.
    """
    out, buf, section, start, fence = [], [], "", 0, False
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith("```"):
            _paragraph(out, buf, section, start, minimum)
            buf, fence = [], not fence
            continue
        if fence:
            continue
        heading = re.match(r"#+\s+(.*?)\s*(\{#.*\})?$", line)
        if heading:
            _paragraph(out, buf, section, start, minimum)
            buf, section = [], heading.group(1)
            continue
        row = line.lstrip().startswith("|")
        if row or line.startswith("<table"):
            _paragraph(out, buf, section, start, minimum)
            buf = []
            rows = [line] if row else re.split(r"</tr>", line)
            for cells in rows:
                if not re.fullmatch(r"[|:\- ]*", cells):
                    _paragraph(out, [cells], section, number, minimum)
            continue
        if not line.strip() or (
                buf and re.match(r"\s*([-*+]|\d+\.)\s", line)):
            _paragraph(out, buf, section, start, minimum)
            buf = []
            if not line.strip():
                continue
        if not buf:
            start = number
        buf.append(line)
    _paragraph(out, buf, section, start, minimum)
    return out


TABLE_RULE = re.compile(r"\s*(=+(\s+=+)+|\+[-=+]+\+)\s*$")


def rst_paragraphs(path):
    """Return (file, line, text, words) for each paragraph of an rst file.

    Titles count as paragraphs. Each line of a literal block or a table
    counts as a paragraph of its own: upstream often writes such lines as
    separate paragraphs.
    """
    out, buf, start, literal, indent = [], [], 0, False, 0
    name = str(path.relative_to(DOCS))

    def flush():
        if any(TABLE_RULE.match(line) for line in buf):
            for k, line in enumerate(buf):
                if not TABLE_RULE.match(line):
                    _paragraph(out, [line.replace("|", " ")], name, start + k)
        else:
            _paragraph(out, buf, name, start)
        buf.clear()

    for number, line in enumerate(path.read_text().splitlines(), 1):
        if literal:
            if line.strip() and len(line) - len(line.lstrip()) <= indent:
                literal = False
            else:
                _paragraph(out, [line], name, number)
                continue
        stripped = line.strip()
        if re.match(r"\.\. \w[\w:-]*::", stripped) or stripped == "::":
            flush()
            literal = True
            indent = len(line) - len(line.lstrip())
            continue
        if re.fullmatch(r"([=\-~^\"'`#*+])\1{2,}", stripped):
            title = buf[-1:]
            del buf[-1:]
            flush()
            _paragraph(out, title, name, number - 1)
            continue
        if not stripped or stripped.startswith(".. ") or (
                buf and re.match(r"\s*([-*+]|\d+\.|#\.)\s", line)):
            flush()
            if not stripped or stripped.startswith(".. "):
                continue
        if not buf:
            start = number
        buf.append(line)
        if stripped.endswith("::"):
            flush()
            literal = True
            indent = len(line) - len(line.lstrip())
    flush()
    return out


def docs_paragraphs():
    out = []
    for path in sorted(DOCS.rglob("*.rst")):
        if "_build" not in path.relative_to(DOCS).parts:
            out += rst_paragraphs(path)
    return out


def docstring_paragraphs(build_dir):
    sys.path.insert(0, str(Path(build_dir).resolve()))
    import swisseph
    import swisseph.capi
    out = []
    for module in (swisseph, swisseph.capi):
        for name in dir(module):
            doc = getattr(getattr(module, name), "__doc__", None)
            if not doc or not callable(getattr(module, name)):
                continue
            for text in re.split(r"\n\s*\n", doc):
                words = normalize(text)
                if len(words) >= 6:
                    out.append((f"{module.__name__}.{name}", 0, text, words))
    return out


class Matcher:
    """Find the closest paragraph of a pool by word sequence."""

    def __init__(self, pool):
        self.pool = pool
        self.index = defaultdict(set)
        for i, item in enumerate(pool):
            for word in set(item[3]):
                self.index[word].add(i)
        self.common = max(50, len(pool) // 10)

    def best(self, words, section=None):
        """Return (ratio, item); on a tie, prefer an item of section."""
        votes = defaultdict(int)
        for word in set(words):
            hits = self.index.get(word, ())
            if len(hits) < self.common:
                for i in hits:
                    votes[i] += 1
        score, found = (0.0, False), None
        for i in sorted(votes, key=lambda k: votes[k], reverse=True)[:30]:
            r = difflib.SequenceMatcher(
                None, words, self.pool[i][3], autojunk=False).ratio()
            if (r, self.pool[i][0] == section) > score:
                score, found = (r, self.pool[i][0] == section), self.pool[i]
        return score[0], found


def _show(item, ratio, found, width):
    section, line, text, _ = item
    where = f" (closest {ratio:.2f}: {found[0]}:{found[1]})" if found else ""
    print(f"{line}: [{section[:60]}]{where}")
    print(textwrap.indent(textwrap.shorten(text, width), "    "))


def _word_changes(old, new):
    out = []
    ops = difflib.SequenceMatcher(None, old, new, autojunk=False)
    for op, i1, i2, j1, j2 in ops.get_opcodes():
        if op != "equal":
            out.append(f"-[{' '.join(old[i1:i2])}] +[{' '.join(new[j1:j2])}]")
    return "; ".join(out)


def command_changes(args):
    for doc in DOC_FILES:
        try:
            old_text = subprocess.run(
                ["git", "show", f"{args.old}:doc/{doc}"],
                cwd=ROOT / "libswe", check=True, capture_output=True,
                text=True).stdout
        except subprocess.CalledProcessError as exc:
            sys.exit(f"libswe {args.old}: no doc/{doc}: {exc.stderr.strip()}")
        old = md_paragraphs(old_text, minimum=1)
        new = md_paragraphs((MD_DIR / doc).read_text(), minimum=1)
        old_words = {tuple(item[3]) for item in old}
        new_words = {tuple(item[3]) for item in new}
        print(f"== {doc}: changes since libswe {args.old}")
        matcher = Matcher(old)
        for item in new:
            if tuple(item[3]) in old_words:
                continue
            ratio, found = matcher.best(item[3], item[0])
            if found and ratio >= 0.5:
                print(f"{item[1]}: changed [{item[0][:60]}]")
                print(textwrap.indent(textwrap.fill(
                    _word_changes(found[3], item[3]), 76), "    "))
            else:
                print(f"{item[1]}: new [{item[0][:60]}]")
                print(textwrap.indent(
                    textwrap.shorten(item[2], args.width), "    "))
        matcher = Matcher(new)
        for item in old:
            if tuple(item[3]) not in new_words:
                ratio, found = matcher.best(item[3])
                if ratio < 0.5:
                    print(f"removed (old line {item[1]}) [{item[0][:60]}]")
                    print(textwrap.indent(
                        textwrap.shorten(item[2], args.width), "    "))


def command_missing(args):
    pool = docs_paragraphs()
    if args.build_dir:
        pool += docstring_paragraphs(args.build_dir)
    matcher = Matcher(pool)
    first, last = args.lines or (1, sys.maxsize)
    for item in md_paragraphs((MD_DIR / args.doc).read_text()):
        if not first <= item[1] <= last:
            continue
        ratio, found = matcher.best(item[3])
        if ratio < args.threshold:
            _show(item, ratio, found, args.width)


# Markdown to reStructuredText

HEADING = {1: "=", 2: "=", 3: "-", 4: "~", 5: "^"}


def inline(text):
    t = re.sub(r"!\[[^\]]*\]\(([^)]*)\)(\{[^}]*\})?",
               r"\n.. image:: \1\n", text)
    t = re.sub(r"\[([^\]]+)\]\{\.(file|fn)\}", r"``\1``", t)
    t = re.sub(r"\[([^\]]*)\]\{[^}]*\}", r"\1", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"`\1 <\2>`_", t)
    t = re.sub(r"\{#[^}]*\}", "", t)
    t = re.sub(r"(?<![`\\])`([^`]+)`(?!`)", r"``\1``", t)
    t = re.sub(r"\\([\"'#\-)(*.\]\[<>_$|^~@!=+&;:,/?%])", r"\1", t)
    # rst ends an inline literal only before a space or punctuation:
    # ``NAME``='value' becomes ``NAME='value'``.
    t = re.sub(r"``([^`]+)``(=(?:'[^']*'|\"[^\"]*\"|[^\s,;)]+))",
               r"``\1\2``", t)
    t = re.sub(r"\^([^^\s]+)\^", r"\1", t)
    t = re.sub(r"``swe_(\w+)", r"``swe.\1", t)
    t = t.replace("(*)", "(\\*)")
    t = re.sub(r"(?<![`\w])([\w*]+\.se1|ast\d+/)(?![`\w])", r"``\1``", t)
    return t.rstrip()


def _table(rows):
    cells = [[inline(c.strip()) for c in row.strip().strip("|").split("|")]
             for row in rows]
    cells = [c for c in cells
             if not all(re.fullmatch(r":?-+:?", x) for x in c)]
    n = max(len(c) for c in cells)
    cells = [c + [""] * (n - len(c)) for c in cells]
    widths = [max(len(c[i]) for c in cells) or 1 for i in range(n)]
    rule = "  ".join("=" * w for w in widths)
    out = [rule]
    for k, c in enumerate(cells):
        out.append("  ".join(c[i].ljust(widths[i])
                             for i in range(n)).rstrip() or "\\")
        if k == 0:
            out.append(rule)
    return out + [rule]


# Lines that wrap() passes through unchanged start with this mark.
KEEP = "\x00"


def convert(lines):
    out, i, fence = [], 0, False
    while i < len(lines):
        line = lines[i]
        i += 1
        if line.startswith("```"):
            text = len(out)
            while text and not out[text - 1].strip():
                text -= 1
            last = out[text - 1] if text else ""
            if fence:
                out.append("")
            elif (last.endswith(":") and not last.endswith("::")
                    and not last.startswith((KEEP, ".. "))):
                # "Text:" followed by a literal block becomes "Text::".
                del out[text:]
                out[-1] += ":"
                out.append("")
            else:
                out += ["", "::", ""]
            fence = not fence
            continue
        if fence:
            out.append(KEEP + "    " + line)
            continue
        if line.startswith(":::"):
            continue
        heading = re.match(r"(#+)\s+(.*)", line)
        if heading:
            title = inline(heading.group(2)).strip()
            out += [title, HEADING[len(heading.group(1))] * len(title), ""]
            continue
        if line.lstrip().startswith("|"):
            rows = [line]
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(lines[i])
                i += 1
            out += [KEEP + row for row in _table(rows)] + [""]
            continue
        quote = re.match(r">\s?(.*)", line)
        if quote:
            out.append("    " + inline(quote.group(1)) if quote.group(1)
                       else "")
            continue
        item = re.match(r"(\s*)[-*+]\s{1,4}(.*)", line)
        if item:
            out.append(item.group(1) + "- " + inline(item.group(2)))
            continue
        out += inline(line).split("\n")
    return out


def wrap(lines, width=79):
    out, para = [], []

    def flush():
        if not para:
            return
        first = para[0]
        text = " ".join(p.strip() for p in para)
        bullet = re.match(r"(\s*)(- |\d+\. |[a-z]\) )", first)
        indent = first[:len(first) - len(first.lstrip())]
        hang = indent
        if bullet:
            indent = bullet.group(1)
            hang = indent + " " * len(bullet.group(2))
        out.extend(textwrap.wrap(
            text, width, initial_indent=indent, subsequent_indent=hang,
            break_long_words=False, break_on_hyphens=False))
        para.clear()

    for i, line in enumerate(lines):
        following = lines[i + 1] if i + 1 < len(lines) else ""
        if line.startswith(KEEP):
            flush()
            out.append(line[len(KEEP):])
        elif not line.strip():
            flush()
            out.append("")
        elif (re.fullmatch(r"([=\-~^])\1+", line.strip())
              or re.fullmatch(r"([=\-~^])\1{2,}", following.strip())
              or line.startswith(".. ") or line.strip() == "::"):
            flush()
            out.append(line)
        else:
            if re.match(r"\s*(- |\d+\. |[a-z]\) )", line):
                flush()
            para.append(line)
            if line.rstrip().endswith("::"):
                flush()
    flush()
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip("\n")


def _md_lines(args):
    lines = (MD_DIR / args.doc).read_text().splitlines()
    if not 1 <= args.start <= args.end <= len(lines):
        sys.exit(f"{args.doc} has {len(lines)} lines")
    return lines[args.start - 1:args.end]


def command_convert(args):
    print(wrap(convert(_md_lines(args))))


def _words(text):
    text = re.sub(r"^\.\. libswe-source:.*$", "", text, flags=re.M)
    t = re.sub(r"`([^`<]*?)\s*<[^>]*>`_+", r"\1", text)
    t = re.sub(r":[a-z:]+:`~?([^`]*)`", r"\1", t)
    t = re.sub(r"^\s*\.\.( [a-z-]+::.*)?$", " ", t, flags=re.M)
    t = re.sub(r"^\s*([=\-~^])\1{2,}(\s+[=\-~^]{3,})*\s*$", " ", t,
               flags=re.M)
    t = re.sub(r"``|\*\*|(?<!\w)\*|\*(?!\w)|\\", "", t)
    return t.split()


def _content(words):
    out = []
    for word in words:
        w = word.lower().strip(",.;:()\"'")
        if len(w) > 2 and any(c.isalpha() for c in w):
            out.append(w)
    return out


def command_diff(args):
    md = _words(wrap(convert(_md_lines(args))))
    rst = []
    for name in args.files:
        rst += _words((DOCS / name).read_text())
    matcher = difflib.SequenceMatcher(None, rst, md, autojunk=False)
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal" or (args.content_only and
                             _content(rst[i1:i2]) == _content(md[j1:j2])):
            continue
        context = " ".join(rst[max(0, i1 - 6):i1])
        print(f"[{op}] ...{context}")
        print(f"   rst: {' '.join(rst[i1:i2])}")
        print(f"   md:  {' '.join(md[j1:j2])}")
    print(f"similarity {matcher.ratio():.3f}")


# Deterministic upgrade audit, independent of the approximate Matcher.

SECTION_MAP = ROOT / "tools" / "libswe_docs.tsv"
PREFIXES = {"G": "swisseph.md", "P": "swephprg.md"}
MARKER = ".. libswe-source:"


def section_key(stack, counts, doc, heading):
    """Use ancestry and sibling occurrence, never source line numbers."""
    level = len(heading) - len(heading.lstrip("#"))
    while stack and stack[-1][0] >= level:
        stack.pop()
    parent = stack[-1][1] if stack else (doc,)
    key = parent + (heading,)
    counts[key] += 1
    key += (counts[key],)
    stack.append((level, key))
    return key


def source_sections(doc, text):
    """Yield each heading and its own content, including code and tables."""
    stack, counts = [], defaultdict(int)
    heading, start, lines = "<preamble>", 1, []
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{%d,}" % len(fence) + r"\s*", line):
                fence = None
        elif match := re.match(r" {0,3}(`{3,}|~{3,})", line):
            fence = match.group(1)
        elif re.match(r"^ {0,3}#{1,6}\s+\S", line):
            yield section_key(stack, counts, doc, heading), start, heading, digest(lines)
            heading, start, lines = " ".join(line.split()), number, []
            continue
        lines.append(line.rstrip())
    if fence:
        raise ValueError(f"{doc}: unclosed code fence")
    yield section_key(stack, counts, doc, heading), start, heading, digest(lines)


def digest(lines):
    # Preserve signs, case, paragraph boundaries, indentation and code.
    return hashlib.sha256("\n".join(lines).strip("\n").encode()).hexdigest()


def read_map(lines):
    entries, ids = {}, set()
    stacks, counts = defaultdict(list), defaultdict(int)
    for number, row in enumerate(lines, 1):
        if not row or row.startswith("#"):
            continue
        fields = row.split("\t")
        if len(fields) != 4:
            raise ValueError(f"map line {number}: expected four tab-separated fields")
        label, checksum, target, heading = fields
        if not re.fullmatch(r"[GP]\d{3,}", label) or label in ids:
            raise ValueError(f"map line {number}: invalid or duplicate ID {label}")
        if not re.fullmatch(r"[0-9a-f]{64}|-", checksum):
            raise ValueError(f"{label}: invalid SHA-256")
        if not re.fullmatch(r"<preamble>|#{1,6} .+", heading):
            raise ValueError(f"{label}: invalid heading")
        ids.add(label)
        doc = PREFIXES[label[0]]
        key = section_key(stacks[doc], counts, doc, heading)
        entries[key] = (label, checksum, target, number)
    return entries


def annotations(docs, bugs, entries):
    """Check the links in both directions, including missing comments."""
    pages = {p.relative_to(docs).as_posix(): p for p in docs.rglob("*.rst")
             if "_build" not in p.relative_to(docs).parts}
    known = set(re.findall(r"^SWE-\d{3,}(?=  )", bugs, re.M))
    expected, found = {}, {}
    for label, _, target, _ in entries.values():
        if target.startswith("omit: ") and target[6:].strip():
            continue
        page = target.removeprefix("+")
        if page not in pages:
            raise ValueError(f"{label}: unknown page or missing omission reason: {target}")
        if target.startswith("+"):
            expected[label] = page
    for page, path in pages.items():
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.lstrip().startswith(".. libswe-source"):
                continue
            where = f"{page}:{number}"
            if not re.fullmatch(r"\.\. libswe-source: [GP]\d{3,}( SWE-\d{3,})*", line):
                raise ValueError(f"{where}: invalid source annotation")
            label, *issues = line[len(MARKER):].split()
            if expected.get(label) != page or label in found:
                raise ValueError(f"{where}: unexpected or duplicate annotation {label}")
            for issue in issues:
                if issue not in known:
                    raise ValueError(f"{where}: unknown issue {issue}")
            found[label] = " ".join([where, *issues])
    missing = sorted(expected.keys() - found.keys())
    if missing:
        raise ValueError(f"missing source annotations: {', '.join(missing)}")
    return found


def command_sync(args):
    try:
        audit_sections(args)
    except (OSError, ValueError) as exc:
        sys.exit(f"documentation map: {exc}")


def audit_sections(args):
    rows = SECTION_MAP.read_text(encoding="utf-8").splitlines()
    entries = read_map(rows)
    links = annotations(DOCS, (ROOT / "BUGS.txt").read_text(encoding="utf-8"), entries)
    pending = set(args.accept or ())
    counts = defaultdict(int)
    report = []
    for prefix, doc in PREFIXES.items():
        text = (MD_DIR / doc).read_text(encoding="utf-8")
        for key, line, heading, checksum in source_sections(doc, text):
            if key not in entries:
                counts["NEW"] += 1
                parent = " / ".join(key[1:-2:2])
                report.append(f"NEW {doc}:{line} {heading} (add a {prefix} ID under {parent})")
                continue
            label, old, target, number = entries.pop(key)
            state = "UNCHANGED" if checksum == old else "CHANGED"
            if label in pending and state == "CHANGED":
                rows[number - 1] = "\t".join((label, checksum, target, heading))
                pending.remove(label)
                state = "ACCEPTED"
            counts[state] += 1
            if state != "UNCHANGED" or args.list:
                dest = links.get(label, target)
                report.append(f"{state} {label} {doc}:{line} {heading} -> {dest}")
    for key, (label, _, target, _) in entries.items():
        report.append(f"REMOVED {label} {key[0]} {key[-2]} -> {links.get(label, target)}")
        counts["REMOVED"] += 1
    if pending:
        raise ValueError("not changed or unknown: " + ", ".join(sorted(pending)))
    if counts["ACCEPTED"]:
        if counts["NEW"] or counts["REMOVED"]:
            raise ValueError("resolve new and removed sections before accepting changes")
        SECTION_MAP.write_text("\n".join(rows) + "\n", encoding="utf-8")
    for line in report:
        print(line)
    print("  ".join(f"{name} {counts[name]}" for name in
                    ("UNCHANGED", "CHANGED", "NEW", "REMOVED", "ACCEPTED")))
    if counts["CHANGED"] or counts["NEW"] or counts["REMOVED"]:
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    doc = argparse.ArgumentParser(add_help=False)
    doc.add_argument("--doc", choices=DOC_FILES, default="swisseph.md",
                     help="Markdown file (default swisseph.md)")
    show = argparse.ArgumentParser(add_help=False)
    show.add_argument("--width", type=int, default=300,
                      help="characters of each paragraph to print")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("sync", help="audit the reviewed Markdown section map")
    p.add_argument("--list", action="store_true", help="also print unchanged sections")
    p.add_argument("--accept", nargs="+", metavar="ID",
                   help="record new fingerprints only for these reviewed sections")
    p.set_defaults(func=command_sync)
    p = sub.add_parser("changes", parents=[show],
                       help="upstream changes since a revision")
    p.add_argument("old", help="previous revision of the libswe submodule")
    p.set_defaults(func=command_changes)
    p = sub.add_parser("missing", parents=[doc, show],
                       help="paragraphs without a counterpart in docs/")
    p.add_argument("--build-dir", help="also search the built docstrings")
    p.add_argument("--threshold", type=float, default=0.6)
    p.add_argument("--lines", type=int, nargs=2, metavar=("START", "END"),
                   help="only Markdown lines START to END")
    p.set_defaults(func=command_missing)
    for name, func in (("diff", command_diff), ("convert", command_convert)):
        p = sub.add_parser(name, parents=[doc],
                           help=f"{name} Markdown lines START to END")
        p.add_argument("start", type=int)
        p.add_argument("end", type=int)
        if name == "diff":
            p.add_argument("files", nargs="+", help="rst files under docs/")
            p.add_argument("--content-only", action="store_true")
        p.set_defaults(func=func)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

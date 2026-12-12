# Reviewing the Swiss Ephemeris manuals

Run `python tools/libswe_docs.py sync` from a source checkout. CTest runs
the same check as `manual-sources` when the upstream manuals are present.
The command needs only Python and the source files. It never rewrites
Sphinx pages, docstrings or the bundled Markdown.

## Where to edit

The general chapters and appendices adapt `libswe/doc/swisseph.md` for
Python. Keep the upstream explanation and distinguish additional Python
guidance in a note. The programmer's manual follows the topics in
`libswe/doc/swephprg.md`. Keep each function's contract in its docstring
and include it with autodoc. Explain shared concepts and examples in
the manual. If the upstream description conflicts with verified behaviour,
give readers the applicable guidance once. Record the evidence in
`BUGS.txt` and link the relevant passage to the source section.

Each row of `tools/libswe_docs.tsv` has four tab-separated fields.

1. Keep the stable ID when moving a section. G identifies `swisseph.md`
   and P identifies `swephprg.md`. The digits are local identifiers,
   independent of upstream chapter numbers and line numbers.
2. The SHA-256 covers the section's own body up to the next heading,
   including tables, code and punctuation. Each child has its own row.
   Line endings, trailing whitespace and outer blank lines are ignored.
3. Give the primary review destination relative to `docs/` or write
   `omit: reason` for an intentional omission. Omitted sections remain
   under review. A leading `+` requires a source annotation on that page.
4. Keep the Markdown heading including its hash marks, with whitespace
   collapsed. Each file starts with a synthetic `<preamble>` row.

For a correction or an adaptation that needs special attention, prefix
the page path with `+` and put one unindented reStructuredText comment
next to the passage or autodoc directive, separated by blank lines.
For example, the observer discussion uses

```rst
.. libswe-source: P075 SWE-009 SWE-027
```

Issue IDs are optional and must exist in `BUGS.txt`. The comment stays
out of the rendered text. Use `sync --list` to see all destinations,
including line numbers for annotated passages.

## Upgrading libswe

1. Run `python tools/libswe_docs.py sync`. Use
   `python tools/libswe_docs.py changes OLD_REVISION` for a word-level
   comparison with the previous libswe commit. Inspect the raw Markdown
   diff too when code, formatting or tables change.
2. Follow each destination, including any linked docstrings and issue
   records. Recheck the implementation and tests before retaining or
   retiring a correction. Review omission reasons as well.
3. Resolve NEW and REMOVED rows manually. The scanner recognises ATX
   headings outside backtick and tilde fences. It matches by file,
   heading ancestry and occurrence among siblings with identical titles.
   Keep rows in source order. For a rename or move, adjust the heading
   and position, retaining the ID. For a new section choose a fresh ID,
   insert a row with `-` as the digest and assign a destination. Remove
   obsolete rows and their comments together. Check repeated headings
   carefully if their order changed.
4. Run `python tools/libswe_docs.py sync --accept P075 P077` with just
   the IDs whose changed bodies you have reviewed. This updates their
   digests even if other bodies remain pending. Unknown or unchanged IDs,
   broken links and unresolved structural changes prevent the write.
5. Rerun `sync` until it exits successfully. Review the map diff and
   build Sphinx with warnings treated as errors.

A clean check means that the indexed Markdown matches the recorded
baseline and the destinations and annotations resolve. It cannot detect
a change confined to C code, certify the meaning of local prose or
ensure that every paragraph was ported. The `missing` and `diff`
commands help investigate passages by similarity. A match can be
unrelated, and an intentional correction can score poorly. See
`python tools/libswe_docs.py --help` for those commands and `convert`.

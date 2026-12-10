# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Sphinx settings for the Python programmer's manual."""

from pathlib import Path
import pydoc

from docutils import nodes
from docutils.parsers.rst import Directive
from sphinx.errors import ConfigError

try:
    import swisseph
    from swisseph import capi
except ImportError as exc:
    raise ConfigError(
        "Build the extension with CMake and put the build directory on "
        "PYTHONPATH before running Sphinx."
    ) from exc

project = "Pyswisseph"
copyright = "2007–2026, Pyswisseph authors"
# The release label refers to the distribution, not the wrapper date code.
release = "Development documentation"
version = release
rst_epilog = (
    f"\n.. |libswe-version| replace:: {swisseph.version()}\n"
    f".. |wrapper-date-code| replace:: {swisseph.__version__}\n"
)
extensions = ["sphinx.ext.autodoc"]
# Show the public aliases by name in signatures and field types.
autodoc_type_aliases = {
    "FloatLike": "swisseph.types.FloatLike",
    "PositionCoordinates": "swisseph.types.PositionCoordinates",
}
# Signature annotations link types as classes. The aliases are documented as
# data, and the standard library has no inventory without intersphinx.
nitpick_ignore = [
    ("py:class", name) for name in (
        "FloatLike", "swisseph.types.FloatLike",
        "PositionCoordinates", "swisseph.types.PositionCoordinates",
        "collections.abc.Iterable", "os.PathLike",
    )
]
exclude_patterns = ["_build"]
html_theme = "classic"


class PydocOutput(Directive):
    """Render the built module's help as plain text."""

    required_arguments = 1

    def run(self):
        modules = {"swisseph": swisseph, "swisseph.capi": capi}
        name = self.arguments[0]
        if name not in modules:
            raise self.error(f"Unsupported module for pydoc output: {name}")
        module = modules[name]
        filename = Path(module.__file__)
        self.state.document.settings.record_dependencies.add(str(filename))

        output = pydoc.render_doc(module, renderer=pydoc.plaintext)
        body, separator, file_section = output.rpartition("\nFILE\n")
        if separator and file_section.strip() == str(filename.resolve()):
            output = f"{body}{separator}    swisseph/{filename.name}\n"

        block = nodes.literal_block(output, output)
        block["language"] = "text"
        return [block]


def document_constants(app, what, name, obj, options, lines):
    """List public constants and add their native descriptions to autodoc."""
    if what == "module" and name == "swisseph.constants":
        for constant in sorted(name for name in obj.__all__ if name.isupper()):
            lines.extend(("", f".. autodata:: {name}.{constant}"))
    elif what == "data":
        module, _, constant = name.rpartition(".")
        if module in {"swisseph.constants", "swisseph.capi"}:
            description = capi._constant_docs.get(constant)
            if description is not None:
                lines[:] = description.splitlines()


def setup(app):
    app.connect("autodoc-process-docstring", document_constants)
    app.add_directive("pydoc-output", PydocOutput)

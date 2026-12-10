# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Generate the CAPI and constants stubs from a built swisseph package.

From the repository root, configure and build the project first:

    cmake -S . -B build
    cmake --build build

Use the same Python interpreter that CMake selected for the build:

    python tools/generate_stubs.py --build-dir build

This imports swisseph.capi and swisseph.constants from the specified build
directory and writes src/swisseph/capi.pyi and src/swisseph/constants.pyi.
Rebuild before regenerating after changing CAPI docstrings or exports.
Function signatures and types come from docstrings. Constant names, types
and descriptions come from the constant table compiled into the extension
(src/swisseph/capi/constants.c); both stubs use the same inventory.

To check whether the existing stubs are up to date without writing them:

    python tools/generate_stubs.py --build-dir build --check

The check exits with a nonzero status if a stub is missing or differs.
The build directory can be absolute or relative to the current directory.
"""

import argparse
import ast
import importlib
from importlib.machinery import EXTENSION_SUFFIXES
import inspect
import keyword
from pathlib import Path
import re
import sys
import textwrap


PACKAGE = Path(__file__).resolve().parents[1] / "src/swisseph"
CAPI_STUB = PACKAGE / "capi.pyi"
CONSTANTS_STUB = PACKAGE / "constants.pyi"
COPYRIGHT = (
    "# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>\n"
    "# SPDX-License-Identifier: AGPL-3.0-or-later\n"
)
CONSTANT_TYPES = (int, float, str)
INPUT_TYPES = {
    "int": "SupportsIndex",
    "float": "SupportsFloat | SupportsIndex",
    "seq": "Sequence[SupportsFloat | SupportsIndex]",
    "sequence": "Sequence[SupportsFloat | SupportsIndex]",
    "str": "str",
    "bytes": "bytes",
    "bytearray": "bytearray",
    "None": "None",
}


def doc_field(doc, name):
    matches = re.findall(
        rf"^:{name}: ([^\n]+)((?:\n +\S[^\n]*)*)", doc, re.MULTILINE
    )
    if len(matches) != 1:
        raise ValueError(f"expected one :{name}: field")
    return " ".join("".join(matches[0]).split())


def input_type(value):
    types = []
    for part in value.split(" or "):
        if part not in INPUT_TYPES:
            raise ValueError(f"unknown :Args: type {part!r}")
        types.append(INPUT_TYPES[part])
    return " | ".join(types)


def return_type(value):
    annotation = value.replace(" or ", " | ")
    try:
        expression = ast.parse(annotation, mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"invalid :Rtype: {value!r}") from exc
    for node in ast.walk(expression):
        if isinstance(node, ast.Name):
            valid = node.id in {"int", "float", "str", "tuple"}
        elif isinstance(node, ast.Constant):
            valid = node.value is None or node.value is Ellipsis
        elif isinstance(node, ast.Subscript):
            valid = isinstance(node.value, ast.Name) and node.value.id == "tuple"
        else:
            valid = isinstance(
                node, (ast.Expression, ast.Tuple, ast.Load, ast.BinOp, ast.BitOr)
            )
        if not valid:
            raise ValueError(f"unknown :Rtype: {value!r}")
    return annotation


def positional_names(function, doc):
    if function.__text_signature__:
        parameters = inspect.signature(function).parameters.values()
        if any(
            p.kind != p.POSITIONAL_ONLY or p.default is not p.empty
            for p in parameters
        ):
            raise ValueError("expected only required positional parameters")
        return [p.name for p in parameters]

    match = re.match(rf"{re.escape(function.__name__)}\(([^)]*)\)", doc)
    if match:
        signature = [part.strip() for part in match[1].split(",")]
        if signature == [""]:
            return []
        if signature[-1] == "/" and all(
            name.isidentifier() for name in signature[:-1]
        ):
            return signature[:-1]
    raise ValueError("expected a positional signature at the start of the docstring")


def function_stub(function):
    doc = inspect.getdoc(function) or ""
    args = doc_field(doc, "Args")
    params = []
    names = []
    if args != "None":
        for part in args.split(","):
            pieces = part.strip().rsplit(maxsplit=1)
            if len(pieces) != 2 or not pieces[1].isidentifier():
                raise ValueError(f"invalid :Args: parameter {part.strip()!r}")
            annotation, name = pieces
            names.append(name)
            params.append(f"{name}: {input_type(annotation)}")
    if names != positional_names(function, doc):
        raise ValueError(":Args: does not match the positional signature")
    if params:
        params.append("/")
    returns = return_type(doc_field(doc, "Rtype"))
    start = f"def {function.__name__}("
    end = f") -> {returns}: ..."
    line = start + ", ".join(params) + end
    if len(line) <= 88:
        return line
    if not params:
        return line
    if len(end) > 88:
        returns = "\n".join(textwrap.wrap(returns, width=80, initial_indent="    ",
                                          subsequent_indent="    "))
        end = f") -> (\n{returns}\n): ..."
    return start + "\n" + "".join(f"    {param},\n" for param in params) + end


def check_export_name(name):
    if not name.isidentifier() or keyword.iskeyword(name):
        raise ValueError(f"invalid CAPI export name {name!r}")


def constant_inventory(capi):
    """Return (name, type name) for each CAPI constant, sorted by name.

    The constants are the non-function public exports of the extension,
    registered from the constant table in src/swisseph/capi/constants.c.
    """
    constants = []
    for name, value in sorted(vars(capi).items()):
        if name.startswith("_") or inspect.isbuiltin(value):
            continue
        check_export_name(name)
        if type(value) not in CONSTANT_TYPES:
            raise ValueError(f"unsupported CAPI export {name!r}")
        constants.append((name, type(value).__name__))
    return constants


def private_exports(capi):
    """Return stub declarations for the private CAPI exports.

    Only _constant_docs exists: the extension builds it from the constant
    table as a dict of str names to str descriptions. Any other private
    export must be added here explicitly.
    """
    declarations = []
    for name, value in sorted(vars(capi).items()):
        if not name.startswith("_") or (name.startswith("__") and name.endswith("__")):
            continue
        if name != "_constant_docs":
            raise ValueError(f"unsupported private CAPI export {name!r}")
        if type(value) is not dict or not value or not all(
            type(key) is str and type(item) is str for key, item in value.items()
        ):
            raise ValueError(f"swisseph.capi.{name} is not a non-empty dict of str")
        declarations.append(f"{name}: dict[str, str]")
    return declarations


def generate(capi, inventory):
    functions = []
    for name, value in sorted(vars(capi).items()):
        if name.startswith("_") or not inspect.isbuiltin(value):
            continue
        check_export_name(name)
        try:
            functions.append(function_stub(value))
        except ValueError as exc:
            raise ValueError(f"swisseph.capi.{name}: {exc}") from exc
    constants = [f"{name}: {annotation}" for name, annotation in inventory]
    constants += private_exports(capi)

    header = (
        COPYRIGHT
        + "# Generated by tools/generate_stubs.py. Edit the CAPI docstrings.\n"
        "\n"
        "from typing import Sequence, SupportsFloat, SupportsIndex"
    )
    stub = "\n\n".join((header, "\n".join(constants), "\n\n".join(functions))) + "\n"
    ast.parse(stub, filename=str(CAPI_STUB))
    return stub.encode("utf-8")


def string_literal(text, indent=""):
    """Return a docstring literal for text, indented after its first line.

    Triple quotes keep multiline descriptions readable. Text the literal
    could not reproduce, such as control characters, uses repr().
    """
    if all(char == "\n" or char.isprintable() for char in text):
        # Escape backslashes, then every quote followed by a quote or ending
        # the text: no run of quotes can then close the literal early.
        body = re.sub(r'"(?="|\Z)', r'\\"', text.replace("\\", "\\\\"))
        body = "\n".join(
            indent + line if line and number else line
            for number, line in enumerate(body.split("\n"))
        )
        if indent and "\n" in text:
            body += "\n" + indent
        literal = f'"""{body}"""'
    else:
        literal = repr(text)
    value = ast.literal_eval(literal)
    if inspect.cleandoc(value) != inspect.cleandoc(text) or (
        not indent and value != text
    ):
        raise ValueError(f"cannot quote {text!r}")
    return literal


def generate_constants(capi, constants, inventory):
    """Return constants.pyi: each constant as Final, then the functions."""
    names = [name for name, _ in inventory]
    public = list(constants.__all__)
    if [name for name in public if name in names] != names:
        raise ValueError("swisseph.constants.__all__ does not list the CAPI constants")
    docs = capi._constant_docs
    if not isinstance(docs, dict) or sorted(docs) != names:
        raise ValueError("CAPI constant descriptions do not match the constants")

    entries = []
    for name, annotation in inventory:
        if getattr(constants, name) is not getattr(capi, name):
            raise ValueError(f"swisseph.constants.{name} is not the CAPI constant")
        doc = docs[name]
        if not isinstance(doc, str) or not doc.strip():
            raise ValueError(f"missing description for {name}")
        entries.append(f"{name}: Final[{annotation}]\n{string_literal(doc)}")
    for name in public:
        if name in names:
            continue
        function = getattr(constants, name)
        if not inspect.isfunction(function) or function.__module__ != constants.__name__:
            raise ValueError(f"unsupported swisseph.constants export {name!r}")
        signature = inspect.signature(function)
        parameters = list(signature.parameters.values())
        if signature.return_annotation is signature.empty or any(
            p.annotation is p.empty for p in parameters
        ):
            raise ValueError(f"swisseph.constants.{name} is not fully annotated")
        doc = inspect.getdoc(function)
        if not doc:
            raise ValueError(f"swisseph.constants.{name} has no docstring")
        entries.append(
            f"def {name}{signature}:\n    {string_literal(doc, '    ')}\n    ..."
        )

    header = (
        COPYRIGHT
        + "# Generated by tools/generate_stubs.py from the constant table in\n"
        "# src/swisseph/capi/constants.c. Edit that table.\n"
        "\n"
        f"{string_literal(inspect.getdoc(constants))}\n"
        "\n"
        "from typing import Final"
    )
    stub = "\n\n".join((header, *entries)) + "\n"
    ast.parse(stub, filename=str(CONSTANTS_STUB))
    return stub.encode("utf-8")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--build-dir", required=True, type=Path,
        help="CMake build directory containing the compiled swisseph package",
    )
    parser.add_argument("--check", action="store_true", help="verify without writing")
    args = parser.parse_args()
    build_dir = args.build_dir.resolve()
    sys.path.insert(0, str(build_dir))
    sys.dont_write_bytecode = True
    try:
        capi = importlib.import_module("swisseph.capi")
        constants = importlib.import_module("swisseph.constants")
        origin = Path(capi.__file__).resolve()
        if (
            origin.parent != build_dir / "swisseph"
            or not origin.name.endswith(tuple(EXTENSION_SUFFIXES))
        ):
            raise ValueError(f"swisseph.capi was not loaded from {build_dir}")
        if Path(constants.__file__).resolve() != build_dir / "swisseph/constants.py":
            raise ValueError(f"swisseph.constants was not loaded from {build_dir}")
        inventory = constant_inventory(capi)
        stubs = {
            CAPI_STUB: generate(capi, inventory),
            CONSTANTS_STUB: generate_constants(capi, constants, inventory),
        }
        if args.check:
            stale = [
                str(path) for path, stub in stubs.items()
                if not path.is_file() or path.read_bytes() != stub
            ]
            if stale:
                raise ValueError(
                    f"{', '.join(stale)} out of date. Regenerate without --check."
                )
        else:
            for path, stub in stubs.items():
                path.write_bytes(stub)
    except (ImportError, OSError, SyntaxError, ValueError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")


if __name__ == "__main__":
    main()

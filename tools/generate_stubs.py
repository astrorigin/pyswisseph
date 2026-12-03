# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Generate the CAPI stub from a built swisseph package.

From the repository root, configure and build the project first:

    cmake -S . -B build
    cmake --build build

Use the same Python interpreter that CMake selected for the build:

    python tools/generate_stubs.py --build-dir build

This imports swisseph.capi from the specified build directory and writes
src/swisseph/capi.pyi. Rebuild before regenerating after changing CAPI
docstrings or exports. Function signatures and types come from docstrings;
constant names and types come from the compiled extension.

To check whether the existing stub is up to date without writing it:

    python tools/generate_stubs.py --build-dir build --check

The check exits with a nonzero status if the stub is missing or differs.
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


STUB = Path(__file__).resolve().parents[1] / "src/swisseph/capi.pyi"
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


def generate(capi):
    constants = []
    functions = []
    for name, value in sorted(vars(capi).items()):
        if name.startswith("_"):
            continue
        if not name.isidentifier() or keyword.iskeyword(name):
            raise ValueError(f"invalid CAPI export name {name!r}")
        if inspect.isbuiltin(value):
            try:
                functions.append(function_stub(value))
            except ValueError as exc:
                raise ValueError(f"swisseph.capi.{name}: {exc}") from exc
        elif type(value) in CONSTANT_TYPES:
            constants.append(f"{name}: {type(value).__name__}")
        else:
            raise ValueError(f"unsupported CAPI export {name!r}")

    header = (
        "# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>\n"
        "# SPDX-License-Identifier: AGPL-3.0-or-later\n"
        "# Generated by tools/generate_stubs.py. Edit the CAPI docstrings.\n"
        "\n"
        "from typing import Sequence, SupportsFloat, SupportsIndex"
    )
    stub = "\n\n".join((header, "\n".join(constants), "\n\n".join(functions))) + "\n"
    ast.parse(stub, filename=str(STUB))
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
        origin = Path(capi.__file__).resolve()
        if (
            origin.parent != build_dir / "swisseph"
            or not origin.name.endswith(tuple(EXTENSION_SUFFIXES))
        ):
            raise ValueError(f"swisseph.capi was not loaded from {build_dir}")
        stub = generate(capi)
        if args.check:
            if not STUB.is_file() or STUB.read_bytes() != stub:
                raise ValueError(f"{STUB} is out of date. Regenerate it without --check.")
        else:
            STUB.write_bytes(stub)
    except (ImportError, OSError, SyntaxError, ValueError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")


if __name__ == "__main__":
    main()

# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""constants.pyi must declare exactly the constants exposed at runtime."""

import ast
import importlib.util
import inspect
from pathlib import Path
import types
import unittest

from swisseph import capi, constants


ROOT = Path(__file__).resolve().parents[1]
# The stub next to the imported module: the copy a build or an installed
# distribution provides to type checkers.
STUB = Path(constants.__file__).with_name("constants.pyi")


def read_stub(path=STUB):
    """Return the parsed stub as (module doc, imports, constants, functions).

    constants maps each name, in file order, to (annotation source, doc);
    functions maps each name to its ast.FunctionDef. Any other statement is
    an error, so the stub cannot declare something this reader ignores.
    """
    body = ast.parse(path.read_text(encoding="utf-8"), filename=str(path)).body
    if not body or not isinstance(body[0], ast.Expr):
        raise AssertionError("constants.pyi has no module docstring")
    module_doc = ast.literal_eval(body[0].value)
    imports, declared, functions = [], {}, {}
    index = 1
    while index < len(body):
        node = body[index]
        if isinstance(node, ast.ImportFrom):
            imports.append(ast.unparse(node))
        elif isinstance(node, ast.AnnAssign):
            if not isinstance(node.target, ast.Name) or node.value is not None:
                raise AssertionError(f"line {node.lineno}: {ast.unparse(node)}")
            doc = body[index + 1] if index + 1 < len(body) else None
            if not (isinstance(doc, ast.Expr) and isinstance(doc.value, ast.Constant)
                    and isinstance(doc.value.value, str)):
                raise AssertionError(f"{node.target.id} has no description")
            if node.target.id in declared:
                raise AssertionError(f"{node.target.id} declared twice")
            declared[node.target.id] = (ast.unparse(node.annotation), doc.value.value)
            index += 1
        elif isinstance(node, ast.FunctionDef):
            functions[node.name] = node
        else:
            raise AssertionError(f"line {node.lineno}: {ast.unparse(node)}")
        index += 1
    return module_doc, imports, declared, functions


class ConstantsStubTests(unittest.TestCase):
    def test_constants_match_runtime(self):
        module_doc, imports, declared, functions = read_stub()
        self.assertEqual(module_doc, constants.__doc__)
        self.assertEqual(imports, ["from typing import Final"])
        runtime = [name for name in constants.__all__ if name.isupper()]
        # Same names in the same (sorted) order, nothing missing or extra.
        self.assertEqual(list(declared), runtime)
        self.assertEqual(runtime, sorted(runtime))
        self.assertEqual(set(declared) | set(functions), set(constants.__all__))
        for name in runtime:
            with self.subTest(name=name):
                value = getattr(constants, name)
                # type(), not isinstance(): a bool would not be an int here.
                self.assertIn(type(value), (int, float, str))
                annotation, doc = declared[name]
                self.assertEqual(annotation, f"Final[{type(value).__name__}]")
                self.assertEqual(doc, capi._constant_docs[name])
                self.assertEqual(doc, constants.describe(name))

    def test_each_type_is_represented(self):
        # The comparison above covers all three annotation kinds.
        _, _, declared, _ = read_stub()
        cases = {
            "SE_MARS": "Final[int]",
            "SE_AUNIT_TO_KM": "Final[float]",
            "SE_FNAME_DE441": "Final[str]",
        }
        for name, annotation in cases.items():
            with self.subTest(name=name):
                self.assertEqual(declared[name][0], annotation)

    def test_describe_signature_and_doc(self):
        _, _, _, functions = read_stub()
        self.assertEqual(list(functions), ["describe"])
        node = functions["describe"]
        self.assertEqual(ast.unparse(node.args), "name: str")
        self.assertEqual(ast.unparse(node.returns), "str")
        self.assertEqual(str(inspect.signature(constants.describe)),
                         "(name: str) -> str")
        self.assertEqual(ast.get_docstring(node), inspect.getdoc(constants.describe))
        # Docstring, then the ellipsis body of a stub.
        self.assertEqual(len(node.body), 2)
        self.assertEqual(ast.unparse(node.body[1]), "...")

    def test_distributed_copy_matches_source(self):
        source = ROOT / "src" / "swisseph" / "constants.pyi"
        if not source.is_file():
            self.skipTest("source tree not available (installed package)")
        self.assertNotEqual(STUB.resolve(), source.resolve())
        self.assertEqual(STUB.read_bytes(), source.read_bytes())

    def test_py_typed_marker(self):
        # PEP 561: type checkers read the package stubs only with py.typed.
        self.assertTrue(STUB.with_name("py.typed").is_file())


class CapiPrivateExportTests(unittest.TestCase):
    """capi.pyi types the private _constant_docs used by describe()."""

    def test_constant_docs_declaration_matches_runtime(self):
        stub = Path(capi.__file__).with_name("capi.pyi")
        body = ast.parse(stub.read_text(encoding="utf-8")).body
        private = {
            node.target.id: ast.unparse(node.annotation)
            for node in body
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
            and node.target.id.startswith("_")
        }
        self.assertEqual(private, {"_constant_docs": "dict[str, str]"})
        docs = capi._constant_docs
        self.assertIs(type(docs), dict)
        self.assertEqual(sorted(docs), [n for n in constants.__all__ if n.isupper()])
        for name, doc in docs.items():
            with self.subTest(name=name):
                self.assertIs(type(name), str)
                self.assertIs(type(doc), str)
        # Private: neither re-exported by constants nor listed publicly.
        self.assertNotIn("_constant_docs", vars(constants))
        self.assertNotIn("_constant_docs", constants.__all__)


class StringLiteralTests(unittest.TestCase):
    """tools/generate_stubs.py quotes the descriptions written to the stub."""

    @classmethod
    def setUpClass(cls):
        path = ROOT / "tools" / "generate_stubs.py"
        if not path.is_file():
            raise unittest.SkipTest("tools/ not available (installed package)")
        spec = importlib.util.spec_from_file_location("generate_stubs", path)
        cls.tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.tool)

    def test_round_trip(self):
        # (text, literal): triple quotes for printable text, so multiline
        # descriptions stay readable; repr() for anything else.
        cases = (
            ("plain", '"""plain"""'),
            ("two\nlines", '"""two\nlines"""'),
            ("``SE_MARS``", '"""``SE_MARS``"""'),
            ('say "x"', '"""say "x\\""""'),
            ('"first', '""""first"""'),
            ('a"""b', '"""a\\"\\""b"""'),
            ('"""""', '"""\\"\\"\\"\\"\\""""'),
            ("back\\slash", '"""back\\\\slash"""'),
            ("ends\\", '"""ends\\\\"""'),
            ('ends\\"', '"""ends\\\\\\""""'),
            ("café", '"""café"""'),
            ("", '""""""'),
            ("tab\there", "'tab\\there'"),
            ("cr\rlf", "'cr\\rlf'"),
            ("nul\x00", "'nul\\x00'"),
            ("sep ", "'sep\\u2028'"),
        )
        for text, literal in cases:
            with self.subTest(text=text):
                self.assertEqual(self.tool.string_literal(text), literal)
                self.assertEqual(ast.literal_eval(literal), text)

    def test_private_exports(self):
        # Only _constant_docs, as a non-empty dict of str; dunders ignored.
        module = types.SimpleNamespace(__name__="capi", __doc__=None,
                                       _constant_docs={"SE_SUN": "Sun."})
        self.assertEqual(self.tool.private_exports(module),
                         ["_constant_docs: dict[str, str]"])
        invalid = (
            ({"_constant_docs": {"SE_SUN": "Sun."}, "_other": 1},
             "unsupported private CAPI export '_other'"),
            ({"_constant_docs": {}}, "not a non-empty dict of str"),
            ({"_constant_docs": {"SE_SUN": 1}}, "not a non-empty dict of str"),
            ({"_constant_docs": [("SE_SUN", "Sun.")]}, "not a non-empty dict of str"),
        )
        for attributes, message in invalid:
            with self.subTest(attributes=attributes):
                with self.assertRaisesRegex(ValueError, message):
                    self.tool.private_exports(types.SimpleNamespace(**attributes))

    def test_indented_function_docstring(self):
        # A final quote is escaped even before the closing line: harmless.
        text = 'Summary.\n\nDetails "quoted".\nEnds "quoted"'
        literal = self.tool.string_literal(text, "    ")
        self.assertEqual(
            literal,
            '"""Summary.\n\n    Details "quoted".\n    Ends "quoted\\"\n    """',
        )
        self.assertEqual(inspect.cleandoc(ast.literal_eval(literal)), text)


if __name__ == "__main__":
    unittest.main()

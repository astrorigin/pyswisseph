# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

"""Public namespace of the Python-oriented API.

The functions are defined in private modules (swisseph._positions, ...)
and re-exported by swisseph. These tests pin what callers can observe of
that: the exported names, the module reported by each object, and the
module path stored by pickle and shown in tracebacks.
"""

import inspect
import pickle
import pickletools
import traceback
import unittest

import swisseph

SUBMODULES = {"constants": "swisseph.constants", "types": "swisseph.types"}
CLASSES = {"SwissEphemerisError"}
OTHER_MODULES = {"capi": "swisseph.capi", "legacy": "swisseph.legacy"}


def pickled_global(obj):
    """Return the "module name" reference that pickle protocol 2 stores."""
    data = pickle.dumps(obj, 2)
    globals_ = [arg for opcode, arg, _ in pickletools.genops(data)
                if opcode.name == "GLOBAL"]
    if len(globals_) != 1:
        raise AssertionError(globals_)
    return globals_[0]


class PublicNamespaceTests(unittest.TestCase):
    def test_exports_match_public_names(self):
        self.assertEqual(len(swisseph.__all__), len(set(swisseph.__all__)))
        public = {name for name in dir(swisseph) if not name.startswith("_")}
        # Importing swisseph.capi or swisseph.legacy binds them on the
        # package; they are public modules but not part of __all__.
        self.assertEqual(public - OTHER_MODULES.keys(), set(swisseph.__all__))
        for name in public & OTHER_MODULES.keys():
            with self.subTest(name=name):
                self.assertEqual(getattr(swisseph, name).__name__,
                                 OTHER_MODULES[name])
        for name, module in SUBMODULES.items():
            with self.subTest(name=name):
                self.assertTrue(inspect.ismodule(getattr(swisseph, name)))
                self.assertEqual(getattr(swisseph, name).__name__, module)

    def test_objects_report_the_package(self):
        for name in swisseph.__all__:
            if name in SUBMODULES:
                continue
            with self.subTest(name=name):
                obj = getattr(swisseph, name)
                if name in CLASSES:
                    self.assertTrue(inspect.isclass(obj))
                    # pydoc marks methods from another module as inherited.
                    methods = [m for m in vars(obj).values()
                               if inspect.isfunction(m)]
                    self.assertEqual(sorted(m.__name__ for m in methods),
                                     ["__init__", "__reduce__"])
                    for method in methods:
                        self.assertEqual(method.__module__, "swisseph")
                else:
                    self.assertTrue(inspect.isfunction(obj))
                self.assertEqual(obj.__module__, "swisseph")
                self.assertEqual(obj.__qualname__, name)
                self.assertEqual(obj.__name__, name)

    def test_functions_pickle_by_package_path(self):
        for name in swisseph.__all__:
            if name in SUBMODULES or name in CLASSES:
                continue
            with self.subTest(name=name):
                function = getattr(swisseph, name)
                self.assertEqual(pickled_global(function), "swisseph " + name)
                self.assertIs(pickle.loads(pickle.dumps(function)), function)

    def test_error_traceback_and_pickle(self):
        try:
            raise swisseph.SwissEphemerisError("calc", -1, (1.0,), "msg")
        except swisseph.SwissEphemerisError as error:
            caught = error
        self.assertEqual(
            traceback.format_exception_only(caught),
            ["swisseph.SwissEphemerisError: swisseph.calc: msg\n"],
        )
        self.assertEqual(pickled_global(caught),
                         "swisseph SwissEphemerisError")
        restored = pickle.loads(pickle.dumps(caught))
        self.assertIs(type(restored), swisseph.SwissEphemerisError)
        self.assertEqual(
            (restored.function, restored.return_code, restored.xx,
             restored.serr, str(restored)),
            ("calc", -1, (1.0,), "msg", "swisseph.calc: msg"),
        )


if __name__ == "__main__":
    unittest.main()

# Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
# SPDX-License-Identifier: AGPL-3.0-or-later

import pickle
import subprocess
import sys
import unittest
from unittest.mock import patch
from typing import get_type_hints

import swisseph
from swisseph import capi, legacy
from swisseph.types import AstroModelsResult


class GetAstroModelsTests(unittest.TestCase):
    def test_named_result(self):
        fn = swisseph.get_astro_models
        self.assertIs(get_type_hints(fn)["return"], AstroModelsResult)
        with patch.object(capi, "swe_get_astro_models", return_value=("?", "details")) as call:
            result = fn()
            self.assertIs(type(result), AstroModelsResult)
            self.assertEqual((result.models, result.details), (None, "details"))
            call.assert_called_once_with("?", capi.SEFLG_SWIEPH)
            self.assertEqual(tuple(result), (None, "details"))
            self.assertEqual(result[1], "details")
            self.assertEqual(hash(result), hash((None, "details")))
            restored = pickle.loads(pickle.dumps(result))
            self.assertIs(type(restored), AstroModelsResult)
            self.assertEqual(restored, result)
        for selection in ("", "+", "SE2.06+"):
            with self.subTest(selection=selection):
                with patch.object(capi, "swe_get_astro_models",
                                  return_value=(selection, "description")) as call:
                    result = fn(selection, flags=capi.SEFLG_MOSEPH)
                    self.assertEqual((result.models, result.details),
                                     (selection, "description"))
                    call.assert_called_once_with(selection, capi.SEFLG_MOSEPH)

    def test_defaults_and_keywords(self):
        with patch.object(capi, 'swe_get_astro_models', return_value=('', 'details')) as call:
            self.assertEqual(swisseph.get_astro_models(models=''), ('', 'details'))
            call.assert_called_with('', capi.SEFLG_SWIEPH)
            self.assertEqual(swisseph.get_astro_models('SE2.06', flags=capi.SEFLG_MOSEPH),
                             ('', 'details'))
            call.assert_called_with('SE2.06', capi.SEFLG_MOSEPH)
        self.assertFalse(hasattr(legacy, 'get_astro_models'))
        with self.assertRaises(TypeError):
            capi.swe_get_astro_models(samod='', iflag=4)
        with self.assertRaises(TypeError):
            swisseph.get_astro_models('', 4)

    def test_query_preserves_current_models(self):
        script = """
import swisseph

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

swisseph.set_astro_models("SE1.80")
swisseph.set_tid_acc(-20)
model, details = swisseph.get_astro_models()
check(model is None)
check("Espenak/Meeus 2006" in details, details)
check(swisseph.get_tid_acc() == -20)
model, details = swisseph.get_astro_models("")
check(model == "" and "2020" in details, details)
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_validation(self):
        for models in ('a\0b', 'a' * 256, '999999999999999999999',
                       '1,999999999999999999999', '1,-1', '7,0,0,0,0,0,0,0',
                       '1,0,0,0,99,0,0,0'):
            with self.subTest(models=models[:20]), self.assertRaises(ValueError):
                capi.swe_get_astro_models(models, capi.SEFLG_MOSEPH)
        with self.assertRaises(UnicodeEncodeError):
            swisseph.get_astro_models('é')
        with self.assertRaises(TypeError):
            capi.swe_get_astro_models(None, 4)
        with self.assertRaises(OverflowError):
            capi.swe_get_astro_models('', 2**31)

    def test_malformed_selections_preserve_state(self):
        script = """
import swisseph as swe
from swisseph.constants import SEFLG_MOSEPH

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

swe.set_astro_models("SE2.06", flags=SEFLG_MOSEPH)
swe.set_tid_acc(-20)
before = swe.get_astro_models(flags=SEFLG_MOSEPH)
selection, details = swe.get_astro_models("+", flags=SEFLG_MOSEPH)
check(selection == "+")
check(details != before[1])
check(swe.get_astro_models(flags=SEFLG_MOSEPH) == before)
check(swe.get_tid_acc() == -20)
invalid = ("SEoops", "SE2.06oops", "1,abc", "1,,2", "1,",
           "0,0,0,0,0,0,0,0,0", "SE2.05.02b123456789012",
           "SE2.06++", "unrecognized")
for function in (swe.set_astro_models, swe.get_astro_models):
    for selection in invalid:
        try:
            function(selection, flags=SEFLG_MOSEPH)
        except ValueError:
            pass
        else:
            raise AssertionError((function.__name__, selection))
        check(swe.get_astro_models(flags=SEFLG_MOSEPH) == before)
        check(swe.get_tid_acc() == -20)

for selector in ("+", "SE2.06+"):
    try:
        swe.set_astro_models(selector, flags=SEFLG_MOSEPH)
    except ValueError:
        pass
    else:
        raise AssertionError("setter accepted a listing selector")
check(swe.get_astro_models(flags=SEFLG_MOSEPH) == before)
check(swe.get_tid_acc() == -20)
"""
        subprocess.run([sys.executable, "-c", script], check=True, timeout=60)

    def test_model_selections_and_state_in_fresh_process(self):
        script = '''
from swisseph import capi, get_astro_models

# Explicit checks: a bare assert is removed when PYTHONOPTIMIZE is
# inherited from the environment, and the test would prove nothing.
def check(condition, *info):
    if not condition:
        raise AssertionError(info)

flags = capi.SEFLG_MOSEPH
name, text = capi.swe_get_astro_models('', flags)
check(name == '' and 'Delta T' in text and 'Precession:' in text, (name, text))
raw = capi.swe_get_astro_models('+', flags)
named = get_astro_models('+', flags=flags)
check(named == raw and (named.models, named.details) == raw)
name, text = get_astro_models('SE2.06+', flags=flags)
check(name == 'SE2.06+' and 'DELTA T MODELS' in text and 'NUTATION MODELS' in text)
check(len(text) > 1000)
name, text = get_astro_models('1,3,1,1,1,0,0,1', flags=flags)
check(name == '1,3,1,1,1,0,0,1' and '1984' in text and 'Williams' in text, text)
name, text = get_astro_models('SE2.05.02b04', flags=flags)
check(name == 'SE2.05.02b04' and 'Espenak/Meeus 2006' in text, text)
capi.swe_set_tid_acc(-20)
check(capi.swe_get_tid_acc() == -20)
_, text = capi.swe_get_astro_models('SE1.80', flags)
check(capi.swe_get_tid_acc() == capi.SE_TIDAL_DE406, text)
_, text = capi.swe_get_astro_models('', flags)
check('2020' in text, text)
'''
        subprocess.run([sys.executable, '-c', script], check=True, timeout=60)

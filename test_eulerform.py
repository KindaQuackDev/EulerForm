# Tests for eulerform. Run on the desktop with either of:
#     python test_eulerform.py
#     python -m unittest -v test_eulerform
# They cover the pure-math engine, the exact pi/radical renderer, the
# pure-Python exact modulus and angle, and the CAS bridge (tested with a
# fake writeST/readST, since a PC has no CAS).

import math
import unittest

import eulerform as cc

SQ = "\u221A"     # sqrt sign
PI = "\u03C0"     # pi sign
DOT = "\u00B7"    # multiplication dot

_STATE = ("SQRT", "SYMPI", "DOT", "I_UNIT", "ANGLE_MODE", "EXACT_MODE",
          "HAS_TI", "ANS", "_try_cas")


class Base(unittest.TestCase):
    """Every test starts from the desktop defaults with Unicode symbols
    (whatever the console supports) and restores the module after."""

    def setUp(self):
        saved = dict((k, getattr(cc, k)) for k in _STATE)

        def restore():
            for k, v in saved.items():
                setattr(cc, k, v)
            for k in ("writeST", "readST"):
                if k in cc.__dict__:
                    delattr(cc, k)

        self.addCleanup(restore)
        cc.SQRT, cc.SYMPI, cc.DOT, cc.I_UNIT = SQ, PI, DOT, "i"
        cc.ANGLE_MODE = "RAD"
        cc.EXACT_MODE = False
        cc.HAS_TI = False

    def rect(self, z, expected):
        self.assertEqual(cc.fmt_rect(z), expected)


class TestEuler(Base):
    def test_euler_identity(self):
        z = cc.Cplx.from_polar(1, math.pi)
        self.assertAlmostEqual(z.re, -1.0)
        self.assertAlmostEqual(z.im, 0.0)
        self.rect(z, "-1")

    def test_pi_over_4(self):
        self.rect(cc.Cplx.from_polar(1, math.pi / 4),
                  SQ + "2/2 + (" + SQ + "2/2)i")

    def test_trig_and_exp_render(self):
        z = cc.Cplx.from_polar(2, math.pi / 3)
        self.assertEqual(cc.fmt_trig(z),
                         "2 " + DOT + " (cos(" + PI + "/3) + i " + DOT
                         + " sin(" + PI + "/3))")
        self.assertEqual(cc.fmt_exp(z), "2 " + DOT + " e^(i " + DOT + " "
                         + PI + "/3)")
        self.rect(z, "1 + (" + SQ + "3)i")


class TestAngles(Base):
    def test_fractions_of_pi(self):
        cases = [(0.0, "0"), (math.pi, PI), (-math.pi, "-" + PI),
                 (math.pi / 2, PI + "/2"), (3 * math.pi / 2, "3" + PI + "/2"),
                 (7 * math.pi / 6, "7" + PI + "/6"), (2 * math.pi, "2" + PI),
                 (math.pi / 6, PI + "/6")]
        for theta, expected in cases:
            self.assertEqual(cc.fmt_angle(theta), expected)

    def test_degrees(self):
        cc.ANGLE_MODE = "DEG"
        self.assertEqual(cc.fmt_angle_deg(math.pi / 4), "45 deg")
        self.assertEqual(cc.fmt_ang(cc.Cplx(-1, 0)), "180 deg")

    def test_symbolic_atan_all_quadrants(self):
        self.assertEqual(cc.fmt_ang(cc.Cplx(3, 4)), "atan(4/3)")
        self.assertEqual(cc.fmt_ang(cc.Cplx(2, 3)), "atan(3/2)")
        self.assertEqual(cc.fmt_ang(cc.Cplx(1, 5)), "atan(5)")
        self.assertEqual(cc.fmt_ang(cc.Cplx(3, -4)), "atan(-4/3)")
        self.assertEqual(cc.fmt_ang(cc.Cplx(-3, 4)), PI + " - atan(4/3)")
        self.assertEqual(cc.fmt_ang(cc.Cplx(-3, -4)), "-" + PI + " + atan(4/3)")
        self.assertEqual(cc.fmt_ang(cc.Cplx(1, 1)), PI + "/4")

    def test_principal_argument_is_pi_not_minus_pi(self):
        self.assertEqual(cc.fmt_ang(cc.Cplx(-1, -0.0)), PI)
        self.assertEqual(cc.fmt_ang(cc.Cplx(-1, 0).conjugate()), PI)
        noisy = cc.Cplx.from_polar(1, math.pi).conjugate()
        self.assertEqual(cc.fmt_ang(noisy), PI)

    def test_compound_angles_are_parenthesized(self):
        self.assertEqual(cc.fmt_exp(cc.Cplx(-3, 4)),
                         "5 " + DOT + " e^(i " + DOT + " (" + PI
                         + " - atan(4/3)))")
        self.assertEqual(cc.fmt_trig(cc.Cplx(-3, 4)),
                         "5 " + DOT + " (cos(" + PI + " - atan(4/3)) + i "
                         + DOT + " sin(" + PI + " - atan(4/3)))")
        self.assertEqual(cc.fmt_exp(cc.Cplx(1, -1)),
                         SQ + "2 " + DOT + " e^(i " + DOT + " (-" + PI + "/4))")
        self.assertEqual(cc.fmt_exp(cc.Cplx(3, 4)),
                         "5 " + DOT + " e^(i " + DOT + " atan(4/3))")


class TestArithmetic(Base):
    def test_basic_operations(self):
        a = cc.Cplx(3, 4)
        b = cc.Cplx(1, -2)
        self.rect(a + b, "4 + 2i")
        self.rect(a - b, "2 + 6i")
        self.rect(a * b, "11 - 2i")
        self.rect(a / b, "-1 + 2i")

    def test_division_by_zero(self):
        with self.assertRaises(ValueError):
            cc.Cplx(3, 4) / cc.Cplx(0, 0)

    def test_powers(self):
        z = cc.Cplx(1, 1)
        self.rect(z.power(2), "2i")
        self.rect(z.power(-1), "1/2 - (1/2)i")
        self.rect(z.power(20), "-1024")
        self.rect(cc.Cplx(-1, 0).power(0.5), "i")

    def test_zero_to_negative_power(self):
        with self.assertRaises(ValueError):
            cc.Cplx(0, 0).power(-1)

    def test_roots_of_unity(self):
        rs = cc.Cplx(1, 0).roots(3)
        self.assertEqual([cc.fmt_rect(r) for r in rs],
                         ["1", "-1/2 + (" + SQ + "3/2)i",
                          "-1/2 - (" + SQ + "3/2)i"])

    def test_roots_need_positive_n(self):
        with self.assertRaises(ValueError):
            cc.Cplx(1, 0).roots(0)

    def test_metrics(self):
        z = cc.Cplx(1, 1)
        self.assertEqual(cc.fmt_mod(z), SQ + "2")
        self.assertEqual(cc.fmt_ang(z), PI + "/4")
        self.rect(z.conjugate(), "1 - i")


class TestSnapping(Base):
    def test_fractions_and_radicals(self):
        self.assertEqual(cc.snap_value(0.5), "1/2")
        self.assertEqual(cc.snap_value(-0.5), "-1/2")
        self.assertEqual(cc.snap_value(1.0 / 3.0), "1/3")
        self.assertEqual(cc.snap_value(math.sqrt(3)), SQ + "3")
        self.assertEqual(cc.snap_value(math.sqrt(2) / 2), SQ + "2/2")
        self.assertEqual(cc.snap_value(2.0), "2")
        self.assertEqual(cc.snap_value(0.0), "0")
        self.assertEqual(cc.snap_value(-0.0), "0")

    def test_typed_decimals_are_not_snapped(self):
        self.assertEqual(cc.snap_value(1.41421), "1.41421")
        self.assertEqual(cc.snap_value(0.70711), "0.70711")
        self.assertEqual(cc.snap_value(0.33333), "0.33333")
        self.assertEqual(cc.fmt_angle(0.7854), "0.7854")
        self.assertEqual(cc.fmt_angle(3.1416), "3.1416")

    def test_small_values_are_kept(self):
        self.assertEqual(cc.fmt_num(5e-7), "5e-07")
        self.rect(cc.Cplx(1e-7, 1), "1e-07 + i")
        self.rect(cc.Cplx(1e-17, 2), "2i")

    def test_unit_coefficient(self):
        self.rect(cc.Cplx(0, 1), "i")
        self.rect(cc.Cplx(0, -1), "-i")
        self.rect(cc.Cplx(2, -3), "2 - 3i")

    def test_stored_exact_strings_are_used(self):
        z = cc.Cplx(1, 1)
        z._rexs = SQ + "2"
        z._imxs = SQ + "2"
        self.rect(z, SQ + "2 + (" + SQ + "2)i")


class TestExactModulus(Base):
    def test_values(self):
        self.assertEqual(cc.exact_modulus(4, 5), SQ + "41")
        self.assertEqual(cc.exact_modulus(2, 2), "2" + SQ + "2")
        self.assertEqual(cc.exact_modulus(6, 8), "10")
        self.assertEqual(cc.exact_modulus(-3, 0), "3")
        self.assertEqual(cc.exact_modulus(0, 0), "0")
        self.assertEqual(cc.exact_modulus(2.9999999999, 0), "3")

    def test_not_applicable(self):
        self.assertIsNone(cc.exact_modulus(1.5, 2))
        self.assertIsNone(cc.exact_modulus(100000, 100000))

    def test_fmt_mod(self):
        self.assertEqual(cc.fmt_mod(cc.Cplx(3, 4)), "5")
        self.assertEqual(cc.fmt_mod(cc.Cplx(4, 5)), SQ + "41")


class TestHelpers(Base):
    def test_cas_number(self):
        self.assertEqual(cc._cas_number(2.0), "2")
        self.assertEqual(cc._cas_number(1.5), "1.5")

    def test_is_plain_number(self):
        self.assertTrue(cc._is_plain_number("5"))
        self.assertFalse(cc._is_plain_number(SQ + "2"))
        self.assertFalse(cc._is_plain_number("1/2"))
        self.assertTrue(cc._is_plain_number(None))


class TestCasBridge(Base):
    """The CAS bridge, run against a fake writeST/readST."""

    def setUp(self):
        Base.setUp(self)
        self.written = []
        self.answer = None
        cc.writeST = lambda name, expr: self.written.append(expr)
        cc.readST = lambda name: self.answer
        cc.HAS_TI = True
        cc.EXACT_MODE = True

    def test_inert_without_ti(self):
        cc.HAS_TI = False
        self.assertIsNone(cc._try_cas("sqrt(1+1)"))
        self.assertIsNone(cc.polar_to_cplx(2, math.pi / 3, "x")._rexs)
        self.assertEqual(self.written, [])

    def test_inert_when_exact_mode_off(self):
        cc.EXACT_MODE = False
        self.assertIsNone(cc._try_cas("sqrt(1+1)"))
        self.assertEqual(self.written, [])

    def test_answer_cleanup(self):
        self.answer = '"1$%$2"'
        self.assertEqual(cc._try_cas("cos(x)"), "1/2")
        self.assertEqual(self.written[-1], "string(cos(x))")

    def test_unsimplified_answers_rejected(self):
        for ans in ('"cos(' + PI + '/7)"', '"pi/3"', '"undef"', '""'):
            self.answer = ans
            self.assertIsNone(cc._try_cas("x"), ans)

    def test_symbols_follow_display(self):
        self.answer = '"' + SQ + '(3)"'
        cc.SQRT = "sqrt"
        self.assertEqual(cc._try_cas("x"), "sqrt(3)")

    def test_polar_uses_real_pi_token(self):
        self.answer = '"(' + SQ + '(6)+' + SQ + '(2))$%$2"'
        z = cc.polar_to_cplx(2, math.pi / 12, cc.CAS_PI + "*1/12")
        self.assertEqual(self.written,
                         ["string(cos(" + PI + "*1/12)*2)",
                          "string(sin(" + PI + "*1/12)*2)"])
        self.assertEqual(z._rexs, "(" + SQ + "(6)+" + SQ + "(2))/2")

    def test_plain_number_answer_not_stored(self):
        self.answer = '"1"'
        z = cc.polar_to_cplx(2, math.pi / 3, cc.CAS_PI + "*1/3")
        self.assertIsNone(z._rexs)

    def test_non_integer_modulus_skips_cas(self):
        cc.polar_to_cplx(2.5, math.pi / 3, cc.CAS_PI + "*1/3")
        self.assertEqual(self.written, [])


if __name__ == "__main__":
    unittest.main()

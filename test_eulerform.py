# Self-test for eulerform. Run on the desktop:
#     python test_eulerform.py
# Exercises the pure-math engine, the exact-pi/radical renderer, and the
# CAS-exact fallbacks (with HAS_TI False, the CAS layer must never run
# and every display path degrades to snapping / numerics).

import math
import eulerform as cc


def check(cond, msg):
    if not cond:
        raise AssertionError("FAIL: " + msg)


# --- Euler identity: e^(i*pi) = -1
z = cc.Cplx.from_polar(1, math.pi)
check(abs(z.re - -1.0) < 1e-9 and abs(z.im) < 1e-9, "e^(i*pi) value")
check(cc.fmt_rect(z) == "-1", "e^(i*pi) rect")

# --- e^(i*pi/4) = sqrt(2)/2 + sqrt(2)/2 i
z = cc.Cplx.from_polar(1, math.pi / 4)
check(cc.fmt_rect(z) == "\u221A2/2 + (\u221A2/2)i", "pi/4 rect")

# --- angle rendering (radians as fractions of pi)
check(cc.fmt_angle(0.0) == "0", "angle 0")
check(cc.fmt_angle(math.pi) == "\u03C0", "angle pi")
check(cc.fmt_angle(-math.pi) == "-\u03C0", "angle -pi")
check(cc.fmt_angle(math.pi / 2) == "\u03C0/2", "angle pi/2")
check(cc.fmt_angle(3 * math.pi / 2) == "3\u03C0/2", "angle 3pi/2")
check(cc.fmt_angle(7 * math.pi / 6) == "7\u03C0/6", "angle 7pi/6")
check(cc.fmt_angle(2 * math.pi) == "2\u03C0", "angle 2pi")
check(cc.fmt_angle(math.pi / 6) == "\u03C0/6", "angle pi/6")

# --- degrees mode
cc.ANGLE_MODE = "DEG"
check(cc.fmt_angle_deg(math.pi / 4) == "45 deg", "deg 45")
check(cc.fmt_ang(cc.Cplx(-1, 0)) == "180 deg", "deg 180")
cc.ANGLE_MODE = "RAD"

# --- arithmetic
a = cc.Cplx(3, 4)
b = cc.Cplx(1, -2)
check(cc.fmt_rect(a + b) == "4 + 2i", "add")
check(cc.fmt_rect(a - b) == "2 + 6i", "sub")
check(cc.fmt_rect(a * b) == "11 - 2i", "mul")
check(cc.fmt_rect(a / b) == "-1 + 2i", "div")

# --- division by zero
try:
    a / cc.Cplx(0, 0)
    check(False, "div zero should raise")
except ValueError:
    pass

# --- powers (De Moivre)
z = cc.Cplx(1, 1)  # sqrt(2) * e^(i*pi/4)
check(cc.fmt_rect(z.power(2)) == "2i", "square of 1+i")
check(cc.fmt_rect(z.power(-1)) == "1/2 - (1/2)i", "inverse of 1+i")

# --- roots of unity z^3 = 1
rs = cc.Cplx(1, 0).roots(3)
check(len(rs) == 3, "root count")
check(cc.fmt_rect(rs[0]) == "1", "root 0")
check(cc.fmt_rect(rs[1]) == "-1/2 + (\u221A3/2)i", "root 1")
check(cc.fmt_rect(rs[2]) == "-1/2 - (\u221A3/2)i", "root 2")

# --- modulus / argument / conjugate
z = cc.Cplx(1, 1)
check(cc.snap_value(z.mod()) == "\u221A2", "mod sqrt2")
check(cc.fmt_angle(z.arg()) == "\u03C0/4", "arg pi/4")
check(cc.fmt_rect(z.conjugate()) == "1 - i", "conj")

# --- trig / exp rendering (Euler forms)
z = cc.Cplx.from_polar(2, math.pi / 3)
check(cc.fmt_trig(z) == "2 \u00B7 (cos(\u03C0/3) + i \u00B7 sin(\u03C0/3))",
      "trig render")
check(cc.fmt_exp(z) == "2 \u00B7 e^(i \u00B7 \u03C0/3)", "exp render")
check(cc.fmt_rect(z) == "1 + (\u221A3)i", "polar to rect")

# --- radical / fraction snapping
check(cc.snap_value(0.5) == "1/2", "snap 1/2")
check(cc.snap_value(-0.5) == "-1/2", "snap -1/2")
check(cc.snap_value(math.sqrt(3)) == "\u221A3", "snap sqrt3")
check(cc.snap_value(math.sqrt(2) / 2) == "\u221A2/2", "snap sqrt2/2")
check(cc.snap_value(2.0) == "2", "snap int")
check(cc.snap_value(0.0) == "0", "snap zero")
check(cc.snap_value(-0.0) == "0", "snap -0.0")

# --- regressions: typed decimals must not snap to exact values
check(cc.snap_value(1.41421) == "1.41421", "no snap 1.41421 -> sqrt2")
check(cc.snap_value(0.70711) == "0.70711", "no snap 0.70711")
check(cc.snap_value(0.33333) == "0.33333", "no snap 0.33333 -> 1/3")
check(cc.fmt_angle(0.7854) == "0.7854", "no snap 0.7854 rad -> pi/4")
check(cc.fmt_angle(3.1416) == "3.1416", "no snap 3.1416 rad -> pi")
check(cc.snap_value(1.0 / 3.0) == "1/3", "computed 1/3 still snaps")

# --- regressions: small values are not rounded to 0
check(cc.fmt_num(5e-7) == "5e-07", "tiny value shown")
check(cc.fmt_rect(cc.Cplx(1e-7, 1)) == "1e-07 + i", "tiny real part kept")
check(cc.fmt_rect(cc.Cplx(1e-17, 2)) == "2i", "noise real part dropped")

# --- regressions: unit coefficient and unambiguous radicals
check(cc.fmt_rect(cc.Cplx(0, 1)) == "i", "rect i")
check(cc.fmt_rect(cc.Cplx(0, -1)) == "-i", "rect -i")
check(cc.fmt_rect(cc.Cplx(2, -3)) == "2 - 3i", "rect 2-3i")

# --- regressions: principal argument is in (-pi, pi]
check(cc.fmt_ang(cc.Cplx(-1, -0.0)) == "π", "arg(-1 - 0i) = pi")
check(cc.fmt_ang(cc.Cplx(-1, 0).conjugate()) == "π", "arg conj(-1)")
check(cc.fmt_ang(cc.Cplx.from_polar(1, math.pi).conjugate()) == "π",
      "arg with rounding noise")

# --- regressions: compound angles are parenthesized
check(cc.fmt_exp(cc.Cplx(-3, 4)) ==
      "5 · e^(i · (π - atan(4/3)))", "exp Q2 parens")
check(cc.fmt_trig(cc.Cplx(-3, 4)) ==
      "5 · (cos(π - atan(4/3)) + i · sin(π - atan(4/3)))",
      "trig Q2 parens")
check(cc.fmt_exp(cc.Cplx(1, -1)) ==
      "√2 · e^(i · (-π/4))", "exp negative angle")

# ==========================================================================
#  CAS-exact layer: with HAS_TI False the CAS path must stay inert and
#  every exact helper degrade to the numeric/snap result.
# ==========================================================================

saved_ti = cc.HAS_TI
saved_exact = cc.EXACT_MODE
cc.HAS_TI = False
cc.EXACT_MODE = True  # simulate a CAS wanting exact, but no bridge present

check(cc._try_cas("sqrt(1+1)") is None, "no-CAS _try_cas is None")
check(cc.polar_to_cplx(2, math.pi / 3, "x")._rexs is None,
      "no-CAS polar has no exact strings")

# --- exact modulus for integer parts (pure Python, no CAS)
check(cc.exact_modulus(4, 5) == "\u221A41", "|4+5i| = sqrt41")
check(cc.exact_modulus(2, 2) == "2\u221A2", "|2+2i| = 2sqrt2")
check(cc.exact_modulus(6, 8) == "10", "|6+8i| = 10")
check(cc.exact_modulus(-3, 0) == "3", "|-3| = 3")
check(cc.exact_modulus(0, 0) == "0", "|0| = 0")
check(cc.exact_modulus(2.9999999999, 0) == "3", "near-integer rounds")
check(cc.exact_modulus(1.5, 2) is None, "non-integer -> None")
check(cc.exact_modulus(100000, 100000) is None, "too large -> None")
check(cc.fmt_mod(cc.Cplx(4, 5)) == "\u221A41", "fmt_mod sqrt41")

z = cc.Cplx(3, 4)
check(cc.fmt_mod(z) == "5", "fmt_mod fallback (|3+4i| = 5)")
check(cc.fmt_ang(z) == "atan(4/3)", "fmt_ang symbolic atan (3+4i)")
z = cc.Cplx(1, 1)
check(cc.fmt_mod(z) == "\u221A2", "fmt_mod fallback sqrt2")
check(cc.fmt_ang(z) == "\u03C0/4", "fmt_ang fallback pi/4")

# --- symbolic angle rendering (pure Python, all quadrants)
check(cc.fmt_ang(cc.Cplx(2, 3)) == "atan(3/2)", "arg atan(3/2)")
check(cc.fmt_ang(cc.Cplx(1, 5)) == "atan(5)", "arg atan(5)")
check(cc.fmt_ang(cc.Cplx(3, -4)) == "atan(-4/3)", "arg Q4")
check(cc.fmt_ang(cc.Cplx(-3, 4)) == "\u03C0 - atan(4/3)", "arg Q2")
check(cc.fmt_ang(cc.Cplx(-3, -4)) == "-\u03C0 + atan(4/3)", "arg Q3")
check(cc.fmt_exp(cc.Cplx(3, 4)) == "5 \u00B7 e^(i \u00B7 atan(4/3))",
      "exp symbolic atan")

# stored exact strings are used by fmt_rect when present
z = cc.Cplx(1, 1)
z._rexs = "\u221A2"
z._imxs = "\u221A2"
check(cc.fmt_rect(z) == "\u221A2 + (\u221A2)i", "exact rect reuse")

# get_theta fraction parsing -> exact pi-fraction spec (no CAS needed)
cc.EXACT_MODE = saved_exact
check(cc._cas_number(2.0) == "2", "_cas_number int")
check(cc._cas_number(1.5) == "1.5", "_cas_number float")
check(cc._is_plain_number("5") is True, "plain number detected")
check(cc._is_plain_number("\u221A2") is False, "radical not plain")
check(cc._is_plain_number("1/2") is False, "fraction not plain")
check(cc._is_plain_number(None) is True, "None treated plain")

# --- simulated CAS bridge: fake writeST/readST to test _try_cas itself
cc.HAS_TI = True
cc.EXACT_MODE = True
written = []
answer = [None]


def fake_write(name, expr):
    written.append(expr)


def fake_read(name):
    return answer[0]


cc.writeST = fake_write
cc.readST = fake_read

answer[0] = '"1$%$2"'
check(cc._try_cas("cos(x)") == "1/2", "CAS quotes and $%$ handled")
check(written[-1] == "string(cos(x))", "CAS expression wrapped")
answer[0] = '"cos(\u03C0/7)"'
check(cc._try_cas("cos(x)") is None, "unsimplified CAS answer rejected")
answer[0] = '"pi/3"'
check(cc._try_cas("cos(x)") is None, "'pi' as a variable rejected")
answer[0] = '"\u221A(3)"'
saved_sqrt = cc.SQRT
cc.SQRT = "sqrt"
check(cc._try_cas("x") == "sqrt(3)", "CAS sqrt symbol follows display")
cc.SQRT = saved_sqrt

# --- polar input uses the real pi token in CAS expressions
answer[0] = '"(\u221A(6)+\u221A(2))$%$2"'
z = cc.polar_to_cplx(2, math.pi / 12, cc.CAS_PI + "*1/12")
check(written[-2] == "string(cos(\u03C0*1/12)*2)", "CAS cos uses real pi")
check(written[-1] == "string(sin(\u03C0*1/12)*2)", "CAS sin uses real pi")
check(z._rexs == "(\u221A(6)+\u221A(2))/2", "CAS exact real part kept")
answer[0] = '"1"'
z = cc.polar_to_cplx(2, math.pi / 3, cc.CAS_PI + "*1/3")
check(z._rexs is None, "plain-number CAS answer not stored")
n_calls = len(written)
cc.polar_to_cplx(2.5, math.pi / 3, cc.CAS_PI + "*1/3")
check(len(written) == n_calls, "non-integer r skips the CAS")

# restore for a clean module state
del cc.writeST
del cc.readST
cc.HAS_TI = saved_ti
cc.EXACT_MODE = saved_exact

print("ALL TESTS PASSED")
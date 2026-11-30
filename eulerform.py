# Complex Number Calculator
# For TI-Nspire CX II CAS (OS 6.x) and desktop Python 3.
#
# Features:
#   * Euler conversion between rectangular, trigonometric and
#     exponential forms (both directions)
#   * Full complex algebra: + - * / , powers (De Moivre), n-th roots,
#     conjugate, modulus and argument
#   * Exact symbolic output: when the real and imaginary parts are
#     integers, the modulus is an exact radical (sqrt(13), 2 sqrt(2))
#     and the argument a fraction of pi or an atan(b/a) expression.
#     This is computed in Python, so it works on a PC too.
#   * With EXACT mode on, the device CAS engine is used for polar
#     input with an integer modulus and a fraction of pi, to get exact
#     radicals that snapping cannot find (e.g. theta = pi/12).
#   * Falls back to clean decimals / snapping when no CAS is present
#     (e.g. on a desktop) or when values are not exact.
#   * Angle mode (radians-fractions-of-pi or degrees) toggled at run
#     time.
#
# The imaginary unit is shown as "i" (math convention); internally
# Python uses "j". On a non-CAS calculator or a PC the program is
# still fully functional (numeric + snap output).
#
#     python eulerform.py            (interactive)
#     python test_eulerform.py       (self-test)

import math


def is_integer(x):
    """Check if float x is an integer value, compatible with MicroPython."""
    return abs(x - round(x)) < 1e-9


def _close(a, b):
    """True when a is equal to b up to floating-point noise.
    The tolerance is relative for large values and absolute (1e-9) for
    small ones, so typed decimals such as 1.41421 are NOT treated as
    equal to sqrt(2), but computed values such as cos(pi/4) are."""
    return abs(a - b) <= 1e-9 * max(1.0, abs(b))


try:
    from ti_system import writeST, readST
    HAS_TI = True
except ImportError:
    HAS_TI = False

def _unicode_ok():
    """True when the console can print the Unicode display symbols.
    A Windows console redirected to a file or pipe often cannot."""
    try:
        import sys
        enc = getattr(sys.stdout, "encoding", None) or "ascii"
        "\u221A\u03C0\u00B7".encode(enc)
        return True
    except Exception:
        return False


# Display symbols. Auto-switch: ASCII on the calculator (or a console
# that cannot show Unicode), Unicode on a normal desktop console.
if HAS_TI or not _unicode_ok():
    # ASCII-safe characters
    SQRT = "sqrt"
    SYMPI = "pi"
    DOT = "*"
    I_UNIT = "i"
else:
    # Desktop: pretty Unicode
    SQRT = "\u221A"      # sqrt sign
    SYMPI = "\u03C0"     # pi sign
    DOT = "\u00B7"       # multiplication dot
    I_UNIT = "i"         # imaginary unit as shown to the user

# Token for pi inside CAS expressions. This is CAS syntax, not display,
# so it stays the real pi character even when SYMPI is ASCII "pi"
# (to the TI-Nspire CAS, "pi" is just an undefined variable name).
CAS_PI = "\u03C0"

ANGLE_MODE = "RAD"   # "RAD" = radians (fractions of pi), "DEG" = degrees
EXACT_MODE = HAS_TI  # CAS-exact display: on by default only on the device

# ==========================================================================
#  CAS bridge (vendored from the public-domain TI-Planet eval_expr trick)
# ==========================================================================

def _try_cas(expr):
    """Evaluate a TI-Basic expression on the device CAS and return its
    exact string, or None if unavailable/failed."""
    if not HAS_TI or not EXACT_MODE:
        return None
    try:
        writeST("pyzz_", "string(" + expr + ")")
    except Exception:
        return None
    try:
        s = str(readST("pyzz_"))
    except Exception:
        return None
    s = s.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    s = s.replace("$%$", "/")
    if s == "" or len(s) > 40:
        return None
    # An answer that still contains a function call or an error was not
    # simplified to an exact value: let the numeric path handle it.
    low = s.lower()
    for bad in ("cos", "sin", "tan", "undef", "error", "pi"):
        if bad in low:
            return None
    # Use the same symbols as the rest of the display.
    return s.replace("\u221A", SQRT).replace("\u03C0", SYMPI)


def _is_plain_number(s):
    """True when a CAS result is just a plain number (nothing symbolic)."""
    if s is None:
        return True
    try:
        float(s)
        return True
    except Exception:
        return False


def _cas_number(v):
    """A clean numeric token for a CAS expression."""
    x = float(v)
    if is_integer(x):
        return str(int(x))
    return repr(x)


EXACT_MOD_LIMIT = 10 ** 8  # bigger a^2+b^2 would factor slowly on device


def exact_modulus(re, im):
    """Exact |re + i*im| as "k", "sqrtn" or "ksqrtn" when both parts are
    integers (pure Python, no CAS needed), else None. For example
    |4+5i| -> sqrt41, |2+2i| -> 2sqrt2, |6+8i| -> 10."""
    if not (is_integer(re) and is_integer(im)):
        return None
    n = int(round(re)) ** 2 + int(round(im)) ** 2
    if n > EXACT_MOD_LIMIT:
        return None
    if n == 0:
        return "0"
    k = 1
    p = 2
    while p * p <= n:
        while n % (p * p) == 0:
            n //= p * p
            k *= p
        p += 1
    if n == 1:
        return str(k)
    if k == 1:
        return SQRT + str(n)
    return str(k) + SQRT + str(n)


class Quit(Exception):
    """Raised when the user types q to leave the program (main menu only)."""
    pass


class Return(Exception):
    """Raised when the user types q to return to parent menu (submenus)."""
    pass


class Cplx:
    """A complex number stored in rectangular form, with full algebra.
    Optional _rexs/_imxs hold exact (CAS) strings for display."""

    def __init__(self, re, im):
        # "+ 0.0" turns -0.0 into 0.0, so arg(-1 - 0i) is pi, not -pi
        self.re = float(re) + 0.0
        self.im = float(im) + 0.0
        self._rexs = None
        self._imxs = None

    @staticmethod
    def from_polar(r, theta):
        return Cplx(r * math.cos(theta), r * math.sin(theta))

    def mod(self):
        return math.hypot(self.re, self.im)

    def arg(self):
        """Principal argument in (-pi, pi]. A negative real number with
        a tiny rounding-noise imaginary part gets pi, not -pi."""
        im = self.im
        if abs(im) <= 1e-12 * abs(self.re):
            im = 0.0
        return math.atan2(im, self.re)

    def conjugate(self):
        return Cplx(self.re, -self.im)

    def __add__(self, o):
        return Cplx(self.re + o.re, self.im + o.im)

    def __sub__(self, o):
        return Cplx(self.re - o.re, self.im - o.im)

    def __mul__(self, o):
        return Cplx(self.re * o.re - self.im * o.im,
                    self.re * o.im + self.im * o.re)

    def __truediv__(self, o):
        den = o.re * o.re + o.im * o.im
        if den < 1e-300:
            raise ValueError("division by zero")
        return Cplx((self.re * o.re + self.im * o.im) / den,
                    (self.im * o.re - self.re * o.im) / den)

    def __neg__(self):
        return Cplx(-self.re, -self.im)

    def power(self, n):
        """z**n by De Moivre (n any real number)."""
        r = self.mod()
        if r == 0.0 and n < 0:
            raise ValueError("0 raised to a negative power")
        rr = r ** n
        th = self.arg()
        return Cplx(rr * math.cos(n * th), rr * math.sin(n * th))

    def roots(self, n):
        """All n-th roots of z (De Moivre)."""
        if n < 1:
            raise ValueError("n must be >= 1")
        r = self.mod() ** (1.0 / n)
        th = self.arg()
        return [Cplx.from_polar(r, (th + 2 * math.pi * k) / n)
                for k in range(n)]


# ==========================================================================
#  Display helpers
# ==========================================================================

def _gcd(a, b):
    a = abs(a)
    b = abs(b)
    while b:
        a, b = b, a % b
    return a


def fmt_num(x):
    """Plain decimal string, cleaned of trailing noise. Very small and
    very large values use scientific notation instead of becoming 0."""
    if abs(x) < 1e-12:
        return "0"
    if abs(x) < 1e-4 or abs(x) >= 1e12:
        return "%.6g" % x
    r = round(x, 6)
    if abs(r - round(r)) < 1e-9:
        return str(int(round(r)))
    s = ("%.6f" % r).rstrip("0").rstrip(".")
    if s == "-0" or s == "":
        return "0"
    return s


RADICALS = (2, 3, 5, 6, 7, 10, 11, 13)


def _rad_label(k, n, d):
    s = ""
    if k != 1:
        s += str(k)
    s += SQRT + str(n)
    if d != 1:
        s += "/" + str(d)
    return s


def _frac_label(k, d):
    g = _gcd(k, d)
    k //= g
    d //= g
    if k == 0:
        return "0"
    if d == 1:
        return str(k)
    return str(k) + "/" + str(d)


def snap_value(v):
    """Return an exact-looking string if v is close to a simple fraction
    or radical, otherwise a decimal. Used for moduli and trig parts."""
    if abs(v) < 1e-12:
        return "0"
    sign = ""
    a = v
    if v < 0:
        sign = "-"
        a = -v
    for d in range(1, 13):
        for k in range(1, 41):
            if _close(a, k / float(d)):
                return sign + _frac_label(k, d)
    for n in RADICALS:
        sn = math.sqrt(n)
        for d in range(1, 4):
            for k in range(1, 8):
                c = k * sn / float(d)
                if _close(a, c):
                    return sign + _rad_label(k, n, d)
    return fmt_num(v)


def _pi_fraction(theta):
    """theta as a fraction of pi ("pi/4", "-2pi/3", ...), or None when
    theta is not a simple multiple of pi."""
    ratio = theta / math.pi
    for d in range(1, 13):
        k = int(round(ratio * d))
        if _close(ratio, k / float(d)):
            g = _gcd(k, d)
            num = k // g
            den = d // g
            if num == 0:
                return "0"
            if num == 1:
                s = SYMPI
            elif num == -1:
                s = "-" + SYMPI
            else:
                s = str(num) + SYMPI
            if den != 1:
                s += "/" + str(den)
            return s
    return None


def fmt_angle(theta):
    """Render an angle in radians as a fraction of pi when possible,
    else as a decimal number of radians."""
    s = _pi_fraction(theta)
    if s is not None:
        return s
    return fmt_num(theta)


def fmt_angle_deg(theta):
    deg = theta * 180.0 / math.pi
    if _close(deg, round(deg)):
        return str(int(round(deg))) + " deg"
    return fmt_num(deg) + " deg"


def _rat(num, den):
    """Reduced integer ratio string, e.g. _rat(4,3) -> '4/3'."""
    g = _gcd(num, den)
    n = num // g
    d = den // g
    if d == 1:
        return str(n)
    return str(n) + "/" + str(d)


def _atan_symbolic(re, im):
    """Exact quadrant-aware arg(re + i*im) as an atan expression.
    Only meaningful when re and im are integers."""
    R = int(round(re))
    I = int(round(im))
    if R == 0 and I == 0:
        return "0"
    if R > 0:
        return "atan(" + _rat(I, R) + ")"
    if I > 0:
        return SYMPI + " - atan(" + _rat(I, -R) + ")"
    if I < 0:
        return "-" + SYMPI + " + atan(" + _rat(-I, -R) + ")"
    return SYMPI


def symbolic_angle(re, im, th):
    """Exact angle string: a fraction of pi when the angle is a nice
    multiple of pi; otherwise a symbolic atan(b/a) when the real and
    imaginary parts are integers; otherwise a decimal label."""
    frac = _pi_fraction(th)
    if frac is not None:
        return frac
    if is_integer(re) and is_integer(im):
        return _atan_symbolic(re, im)
    return fmt_num(th)


def fmt_mod(z):
    """Modulus string: an exact radical for integer parts, else snapped."""
    m = exact_modulus(z.re, z.im)
    if m is not None:
        return m
    return snap_value(z.mod())


def fmt_ang(z):
    """Argument string: a fraction of pi or an atan expression when
    possible, else a numeric value. For integer parts this is always
    exact: arg(a + bi) is a rational multiple of pi only when it is a
    multiple of pi/4, and _pi_fraction finds all of those."""
    if ANGLE_MODE == "DEG":
        return fmt_angle_deg(z.arg())
    return symbolic_angle(z.re, z.im, z.arg())


def _imag_term(coef):
    """Attach the imaginary unit to a non-negative coefficient string:
    "1" -> "i", "2" -> "2i", "sqrt3/2" -> "(sqrt3/2)i" (never the
    ambiguous "sqrt3/2i")."""
    if coef == "1":
        return I_UNIT
    if _is_plain_number(coef):
        return coef + I_UNIT
    return "(" + coef + ")" + I_UNIT


def fmt_rect(z):
    # Drop rounding noise that is tiny compared with the other part,
    # e.g. 1.2e-16 + 2i -> 2i, without hiding genuinely small values.
    scale = max(abs(z.re), abs(z.im))
    re = z.re if abs(z.re) > 1e-12 * scale else 0.0
    im = z.im if abs(z.im) > 1e-12 * scale else 0.0
    re_s = z._rexs if z._rexs is not None else snap_value(re)
    im_s = z._imxs if z._imxs is not None else snap_value(im)
    if im_s == "0":
        return re_s
    neg = im_s.startswith("-")
    term = _imag_term(im_s[1:] if neg else im_s)
    if re_s == "0":
        return ("-" if neg else "") + term
    return re_s + (" - " if neg else " + ") + term


def _angle_group(th):
    """Parenthesize a compound angle such as "pi - atan(4/3)" or a
    negative one, so it binds correctly inside e^(i * ...)."""
    if " " in th or th.startswith("-"):
        return "(" + th + ")"
    return th


def fmt_trig(z):
    th = fmt_ang(z)
    return (fmt_mod(z) + " " + DOT + " (cos(" + th + ") + "
            + I_UNIT + " " + DOT + " sin(" + th + "))")


def fmt_exp(z):
    th = fmt_ang(z)
    return (fmt_mod(z) + " " + DOT + " e^(" + I_UNIT + " " + DOT
            + " " + _angle_group(th) + ")")


ANS = None  # the last result shown, offered as an input choice


def show(z):
    global ANS
    ANS = z
    print("z = " + fmt_rect(z))
    print("|z| = " + fmt_mod(z) + "   arg = " + fmt_ang(z))
    print("trig  " + fmt_trig(z))
    print("exp   " + fmt_exp(z))


# ==========================================================================
#  Parsers (pure functions, raise ValueError on bad input)
# ==========================================================================

def _parse_real(t):
    """A decimal ("2.5", "-3") or a fraction ("1/2", "-3/4")."""
    if "/" in t:
        parts = t.split("/")
        if len(parts) != 2:
            raise ValueError("bad fraction")
        den = float(parts[1])
        if den == 0:
            raise ValueError("division by zero")
        return float(parts[0]) / den
    return float(t)


def parse_rect(s):
    """Parse a rectangular number typed on one line: "3+4i", "3 - 4i",
    "-2i", "i", "5", "1/2+3/4i", "3+4*i". "j" is accepted for "i"."""
    t = s.replace(" ", "").replace("*", "").lower().replace("j", "i")
    if t.startswith("(") and t.endswith(")"):
        t = t[1:-1]
    if t == "":
        raise ValueError("empty input")
    if not t.endswith("i"):
        return Cplx(_parse_real(t), 0)
    body = t[:-1]
    # The imaginary part starts at the last + or - that is not the sign
    # at the very start and not part of an exponent such as 1e-3.
    split = -1
    for k in range(len(body) - 1, 0, -1):
        if body[k] in "+-" and body[k - 1] != "e":
            split = k
            break
    if split < 0:
        re_t, im_t = "", body
    else:
        re_t, im_t = body[:split], body[split:]
    if im_t in ("", "+"):
        im = 1.0
    elif im_t == "-":
        im = -1.0
    else:
        im = _parse_real(im_t)
    re = _parse_real(re_t) if re_t else 0.0
    return Cplx(re, im)


def parse_angle(s):
    """Parse a RAD-mode angle. Returns (radians, cas_spec) where cas_spec
    is a CAS pi-fraction, or None for a plain decimal. Accepted:
    "1/4" (read as pi/4), "pi/4", "-pi/3", "3pi/4", "3*pi/4", "2pi", "pi",
    the pi character instead of "pi", and decimal radians ("0.5")."""
    t = s.replace(" ", "").replace("*", "").replace(CAS_PI, "pi").lower()
    if t == "":
        raise ValueError("empty input")
    if "pi" in t:
        parts = t.split("pi")
        if len(parts) != 2:
            raise ValueError("bad angle")
        head, tail = parts
        if head in ("", "+"):
            n = 1.0
        elif head == "-":
            n = -1.0
        else:
            n = float(head)
        if tail == "":
            d = 1.0
        elif tail.startswith("/"):
            d = float(tail[1:])
        else:
            raise ValueError("bad angle")
    elif "/" in t:
        parts = t.split("/")
        if len(parts) != 2:
            raise ValueError("bad fraction")
        n = float(parts[0])
        d = float(parts[1])
    else:
        return float(t), None
    if d == 0:
        raise ValueError("division by zero")
    return (n / d) * math.pi, (CAS_PI + "*" + _cas_number(n) + "/"
                               + _cas_number(d))


# ==========================================================================
#  Input helpers
# ==========================================================================

def _ask(prompt, allow_quit=False):
    """Read one line. "q" raises Quit (main menu) or Return (submenus)."""
    s = input(prompt).strip()
    if s.lower() == "q":
        if allow_quit:
            raise Quit()
        raise Return()
    return s


def get_num(prompt, allow_quit=False):
    while True:
        s = _ask(prompt, allow_quit)
        try:
            return float(s)
        except Exception:
            print("Enter a valid number.")


def get_choice(prompt, lo, hi, allow_quit=False):
    while True:
        s = _ask(prompt, allow_quit)
        try:
            v = int(s)
            if lo <= v <= hi:
                return v
        except Exception:
            pass
        print("Enter " + str(lo) + "-" + str(hi) + ".")


def get_theta(prompt, allow_quit=False):
    """Return (radians, exact_pi_frac) where exact_pi_frac is a CAS
    pi-fraction string (or None if the angle was a plain decimal)."""
    if ANGLE_MODE == "DEG":
        d = get_num(prompt + " (degrees): ", allow_quit)
        return d * math.pi / 180.0, (CAS_PI + "*" + _cas_number(d) + "/180")
    print(prompt + ": pi/4, 3pi/4, 1/4 (= pi/4) or decimal radians")
    while True:
        s = _ask("  theta: ", allow_quit)
        try:
            return parse_angle(s)
        except Exception:
            print("Enter an angle like pi/4, 1/4 or 0.5.")


def get_rect(prompt, allow_quit=False):
    while True:
        s = _ask(prompt, allow_quit)
        try:
            return parse_rect(s)
        except Exception:
            print("Enter a number like 3+4" + I_UNIT + ", -2" + I_UNIT
                  + " or 1/2.")


def input_cplx(prompt):
    print(prompt)
    print("  1 rectangular (a + b" + I_UNIT + ")")
    print("  2 polar (r, theta)")
    print("  3 exponential r*e^(i*theta)")
    hi = 3
    if ANS is not None:
        print("  4 previous answer: " + fmt_rect(ANS))
        hi = 4
    print("  q back")
    c = get_choice("  choice: ", 1, hi, False)
    if c == 1:
        return get_rect("  z (e.g. 3+4" + I_UNIT + "): ", False)
    if c == 4:
        return ANS
    r = get_num("  modulus r: ", False)
    th, thx = get_theta("  argument", False)
    return polar_to_cplx(r, th, thx)


def polar_to_cplx(r, th, thx=None):
    """r * e^(i*th) as a Cplx. When exact mode is on, r is an integer
    and thx is a CAS pi-fraction for th, ask the CAS for exact parts
    (used only when they are symbolic, e.g. radicals)."""
    z = Cplx.from_polar(r, th)
    if thx is not None and is_integer(r) and EXACT_MODE:
        r_s = str(int(round(r)))
        re = _try_cas("cos(" + thx + ")*" + r_s)
        im = _try_cas("sin(" + thx + ")*" + r_s)
        if re and not _is_plain_number(re):
            z._rexs = re
        if im and not _is_plain_number(im):
            z._imxs = im
    return z


# ==========================================================================
#  Menus
# ==========================================================================

def menu_convert():
    z = input_cplx("Enter a number:")
    print("")
    show(z)
    input("Press Enter to continue...")


def menu_arithmetic():
    z1 = input_cplx("First number:")
    z2 = input_cplx("Second number:")
    print("operation:  1 +    2 -    3 *    4 /    q back")
    op = get_choice("  choice: ", 1, 4, False)
    if op == 1:
        r = z1 + z2
    elif op == 2:
        r = z1 - z2
    elif op == 3:
        r = z1 * z2
    else:
        r = z1 / z2
    print("")
    show(r)
    input("Press Enter to continue...")


def menu_powers():
    z = input_cplx("Enter a number:")
    print("  1 raise to power z^n (De Moivre)")
    print("  2 find the n-th roots")
    print("  q back")
    c = get_choice("  choice: ", 1, 2, False)
    if c == 1:
        n = get_num("  exponent n: ", False)
        print("")
        show(z.power(n))
        input("Press Enter to continue...")
    else:
        nv = get_num("  n (positive integer): ", False)
        if nv < 1 or not is_integer(nv):
            raise ValueError("n must be a positive integer")
        n = int(nv)
        rs = z.roots(n)
        print(str(n) + " roots:")
        for r in rs:
            print("    " + fmt_rect(r) + "   | " + fmt_trig(r))
        input("Press Enter to continue...")


def menu_metrics():
    z = input_cplx("Enter a number:")
    print("")
    print("|z|       = " + fmt_mod(z))
    print("arg(z)    = " + fmt_ang(z))
    print("conjugate = " + fmt_rect(z.conjugate()))
    input("Press Enter to continue...")


def menu_toggle_angle():
    global ANGLE_MODE
    if ANGLE_MODE == "RAD":
        ANGLE_MODE = "DEG"
    else:
        ANGLE_MODE = "RAD"
    print("angle mode is now " + ANGLE_MODE)


def menu_toggle_exact():
    global EXACT_MODE
    EXACT_MODE = not EXACT_MODE
    print("exact (CAS) mode is now " + ("ON" if EXACT_MODE else "OFF"))


# ==========================================================================

def main():
    print("EULERFORM")
    print("angle mode: " + ANGLE_MODE
          + "   exact(CAS): " + ("ON" if EXACT_MODE else "OFF"))
    print("type q at any prompt to quit (main menu: exit program; submenus: return)")
    while True:
        print("")
        print("MAIN MENU")
        print("  1 convert forms (Euler)")
        print("  2 arithmetic (+  -  *  /)")
        print("  3 powers and roots")
        print("  4 modulus / argument / conjugate")
        print("  5 toggle angle mode (RAD/DEG)")
        print("  6 toggle exact (CAS) display")
        print("  q quit")
        try:
            c = get_choice("  choice: ", 1, 6, True)
        except Quit:
            break
        except Return:
            continue
        try:
            if c == 1:
                menu_convert()
            elif c == 2:
                menu_arithmetic()
            elif c == 3:
                menu_powers()
            elif c == 4:
                menu_metrics()
            elif c == 5:
                menu_toggle_angle()
            else:
                menu_toggle_exact()
        except Return:
            # q inside a submenu: back to the main menu
            continue
        except Exception as e:
            # Pause so the message does not scroll off the calculator
            # screen when the menu is printed again.
            print("error: " + str(e))
            input("Press Enter to continue...")
    print("done")


if __name__ == "__main__" or HAS_TI:
    try:
        main()
    except Exception as e:
        print("FATAL ERROR: " + str(e))
        try:
            input("Press Enter to exit...")
        except Exception:
            pass
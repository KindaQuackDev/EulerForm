# EulerForm

A complex-number calculator for the **TI-Nspire CX II CAS** and for any PC
with Python 3. EulerForm converts complex numbers between rectangular,
trigonometric and exponential form, does complex arithmetic, and shows
**exact** answers like `√41`, `π/3` and `atan(4/3)` instead of rounded
decimals.

```
z = -3 + 4i
|z| = 5   arg = π - atan(4/3)
trig  5 · (cos(π - atan(4/3)) + i · sin(π - atan(4/3)))
exp   5 · e^(i · (π - atan(4/3)))
```

> **Status:** EulerForm is a personal project and a work in progress.
> It is made by a novice, so expect rough edges. Bug reports and
> suggestions are welcome.

## Contents

1. [Features](#1-features)
2. [Install on the calculator](#2-install-on-the-calculator)
3. [Run on a PC](#3-run-on-a-pc)
4. [How to use](#4-how-to-use)
5. [Examples](#5-examples)
6. [Exact output](#6-exact-output)
7. [Troubleshooting](#7-troubleshooting)
8. [Development](#8-development)
9. [License](#9-license)

## 1. Features

- **Convert between the three forms** using Euler's formula:
  - Rectangular: `a + bi`
  - Trigonometric: `r · (cos(θ) + i · sin(θ))`
  - Exponential: `r · e^(iθ)`
- **Arithmetic:** add, subtract, multiply and divide two complex numbers.
- **Powers and roots:** `zⁿ` by De Moivre's theorem, and all n-th roots.
- **Modulus, argument and conjugate** of a number.
- **Exact answers** for integer input: radicals, fractions of π and
  `atan` expressions.
- **Previous answer:** reuse the last result as the next input, to chain
  calculations.
- **Radians or degrees:** switch the angle mode at any time.
- **Runs anywhere:** the same file works on the calculator and on a PC,
  and needs no extra packages.

## 2. Install on the calculator

You need a TI-Nspire CX II (CAS recommended) with OS 6.x or later, which
includes Python.

1. Connect the calculator to the computer with a USB cable.
2. Open the TI-Nspire CX software on the computer.
3. Under **Documents**, select **New > Add Python > New**.
4. Name your program and select **Blank Program** as the type.
5. Paste the contents of `eulerform.py`.
6. Save the document.
7. Transfer the document to the calculator.

To start EulerForm, open the document on the calculator and run the
program from the Python editor (**Run** in the menu, or **Ctrl+R**).

## 3. Run on a PC

EulerForm needs Python 3 and no other packages.

```
python eulerform.py
```

## 4. How to use

The main menu has six items and a quit command:

| Item | Function |
|------|----------|
| `1` | Convert a number between the three forms. |
| `2` | Add, subtract, multiply or divide two numbers. |
| `3` | Raise a number to a power, or find its n-th roots. |
| `4` | Show the modulus, the argument and the conjugate. |
| `5` | Switch the angle mode between radians (`RAD`) and degrees (`DEG`). |
| `6` | Turn exact (CAS) mode on or off. |
| `q` | Quit the program. |

Type `q` at any prompt to go back to the main menu. Type `q` in the main
menu to quit.

### Entering a number

EulerForm asks for the form of each number:

| Choice | What to type |
|--------|--------------|
| `1` Rectangular | The number on one line: `3+4i`, `3 - 4i`, `-2i`, `i`, `5`, `1/2+3/4i` |
| `2` Polar | The modulus `r`, then the angle `θ` |
| `3` Exponential | Same as polar: `r`, then `θ` |
| `4` Previous answer | Nothing. The last result is used. This choice appears after the first result. |

### Entering an angle

In `RAD` mode, any of these work:

| You type | Read as |
|----------|---------|
| `pi/4` or `π/4` | π/4 |
| `3pi/4`, `-pi/3`, `2pi`, `pi` | that multiple of π |
| `1/4` | π/4 (a fraction means a fraction of π) |
| `0.5` | 0.5 radians |

In `DEG` mode, type the angle in degrees, for example `45`.

## 5. Examples

**Polar to rectangular:** r = `2`, θ = `pi/3`

```
z = 1 + (√3)i
|z| = 2   arg = π/3
trig  2 · (cos(π/3) + i · sin(π/3))
exp   2 · e^(i · π/3)
```

**Multiplication:** `(3+4i) · (1-2i)`

```
z = 11 - 2i
|z| = 5√5   arg = atan(-2/11)
```

**Cube roots of 1:**

```
3 roots:
    1   | 1 · (cos(0) + i · sin(0))
    -1/2 + (√3/2)i   | 1 · (cos(2π/3) + i · sin(2π/3))
    -1/2 - (√3/2)i   | 1 · (cos(-2π/3) + i · sin(-2π/3))
```

## 6. Exact output

EulerForm shows exact values whenever it can.

**Modulus.** When the real part and the imaginary part are integers, the
modulus is exact: `|3+4i| = 5`, `|1+i| = √2`, `|2+2i| = 2√2`,
`|4+5i| = √41`.

**Argument.** The argument is shown in one of three ways:

1. As a fraction of π, when it is one: `arg(1+i) = π/4`.
2. As an `atan` expression, when both parts are integers:
   `arg(3+4i) = atan(4/3)`, `arg(-3+4i) = π - atan(4/3)`.
3. Otherwise, as a decimal number of radians.

**Other results.** Computed values are compared with simple fractions
and radicals. If they are equal up to rounding error, the exact form is
shown. For example, `cos(π/4)` shows as `√2/2`. A decimal that you type
stays as you typed it: `1.41421` is not changed to `√2`. Very small or
very large values use scientific notation, for example `5e-07`.

**Imaginary parts** that are not plain numbers are put in parentheses,
so `(√3/2)i` can not be misread as `√3/(2i)`.

### Exact (CAS) mode

On the calculator, exact mode uses the built-in CAS engine for polar input
with an integer modulus and an angle that is a fraction of π. This gives
exact values that EulerForm can not find by itself, for example for
`π/12`. Exact mode is on by default on the calculator. Use menu item `6`
to turn it off.

A PC has no CAS, so exact mode has no effect there. Everything else in
this section works on a PC too.

### Display characters

On a PC, EulerForm shows `π`, `√` and `·`. On the calculator, or on a PC
console that can not show these characters, it uses `pi`, `sqrt` and `*`
instead. This happens automatically.

## 7. Troubleshooting

| Problem | Solution |
|---------|----------|
| The calculator shows `FATAL ERROR` when the program starts. | Make sure the whole of `eulerform.py` was pasted, and that the calculator runs OS 6.x or later. |
| An answer shows a decimal where you expected an exact value. | Exact values need integer parts, or polar input with a fraction of π. On the calculator, check that exact mode is on (menu item `6`). |
| `Enter a number like 3+4i` | Type the whole number on one line. Write the real part first and put `i` at the end of the imaginary part: `3+4i`, not `4i+3`. |
| `Enter an angle like pi/4` | In `RAD` mode, use `pi/4`, `1/4` or a decimal. Write the number before `pi`: `3pi/4`. |
| The PC shows `pi` and `sqrt` instead of `π` and `√`. | The console can not show Unicode. This is expected. The answers are the same. |

## 8. Development

| File | Purpose |
|------|---------|
| `eulerform.py` | The program. Keep it a single ASCII-only file, so it can be pasted into the calculator. |
| `test_eulerform.py` | The tests. They run on a PC. |
| `README.md` | This file. |

Run the tests:

```
python test_eulerform.py
```

The tests pass when the last line shows `OK`.

## 9. License

EulerForm is released under the MIT License. See [LICENSE](LICENSE).

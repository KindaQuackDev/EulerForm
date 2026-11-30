# EulerForm

## NOTE
This project is made by a novice, and is a work in progress. This program is by no means perfect or in a final state.

## 1. Purpose

EulerForm is a Python program that performs complex-number operations.
Run the program on the TI-Nspire CX II CAS calculator (OS 6.x) or on a PC.

The program uses Euler's formula to convert a complex number
between three equal forms:

1. Rectangular form: `a + b*i`.
2. Trigonometric form: `r*(cos(θ) + i*sin(θ))`.
3. Exponential form: `r*e^(iθ)`.

EulerForm can also add, subtract, multiply, and divide complex numbers,
compute powers and n-th roots, and show the modulus, argument, and
conjugate of a complex number.

## 2. Symbolic output

The program shows exact values when it can. When the real part and the
imaginary part are integers, the result is always exact.

Modulus examples:

- `|1+i|` shows `√2`.
- `|2+2i|` shows `2√2`.
- `|4+5i|` shows `√41`.
- `|3+4i|` shows `5`.

Arguments are shown in one of three forms:

1. A fraction of π. The argument of `1+i` shows as `π/4`.
2. A symbolic inverse tangent. The argument of `3+4i` shows as `atan(4/3)`.
3. A decimal value in radians. This form occurs when the real part or the
   imaginary part is not an integer.

Example. Convert `-3+4i` to exponential form. The program shows:

- `5 · e^(i · (π - atan(4/3)))`

It does not show a rounded decimal angle for integer input.

Imaginary parts that are not plain numbers are put in parentheses, so
`(√3/2)i` can not be misread as `√3/(2i)`.

### Exact mode

EulerForm has an exact mode. In this mode, the program calls the CAS engine
of the calculator when you enter a number in polar form with an integer
modulus and an angle that is a fraction of π. The CAS engine returns exact
values that the program can not find by itself, for example for `π/12`.
The menu item `6` toggles the exact mode.

The exact mode is ON on the calculator by default. On a PC there is no CAS
engine, so the exact mode has no effect. The exact modulus and the symbolic
angles above are computed in Python, so they are shown on a PC too.

## 3. Files

This table lists the files of the project.

| File | Purpose |
|------|---------|
| `eulerform.py` | The main program. |
| `test_eulerform.py` | The tests, which run on a PC. |
| `README.md` | This file. |

## 4. Display characters

On a PC, EulerForm shows these characters: `π`, `√`, `·`.

On the calculator, or on a PC console that can not show these characters,
the program automatically uses ASCII text instead: `pi`, `sqrt`, `*`.
You do not need to change the code.

## 5. To run the program on PC

EulerForm needs Python 3 and no other packages.

Run the tests. Use this command:

```
python test_eulerform.py
```

The tests pass when the last line shows `OK`.

Run the program. Use this command:

```
python eulerform.py
```

## 6. To load the program on the calculator

### Method 1: Use the computer software

1. Connect the calculator to the computer with a USB cable.
2. Open the TI-Nspire CX software on the computer.
3. Under "**Documents**," select **New > Add Python > New**.
4. Name your program and select "**Blank Program**" as the type.
5. Paste the contents of `eulerform.py`.
6. Save the document.
7. Transfer the document to the calculator.

## 7. To use the program

Start EulerForm. The program shows the main menu with six items
and a quit command.

| Item | Function |
|------|----------|
| `1` | Convert the forms of a number. |
| `2` | Add, subtract, multiply, or divide two numbers. |
| `3` | Compute a power or the n-th roots. |
| `4` | Show the modulus, the argument, and the conjugate. |
| `5` | Toggle the angle mode. |
| `6` | Toggle the exact mode. |
| `q` | Quit the program. |

### To enter a number

EulerForm will ask for the form of the number. Select one of these items:

1. **Rectangular**. Type the number on one line, for example `3+4i`,
   `3 - 4i`, `-2i`, `i`, `5`, or `1/2+3/4i`.
2. **Polar**. Type the modulus `r`. Type the argument `θ`.
3. **Exponential**. The program uses the same prompts as polar.
4. **Previous answer**. Use the last result again. This item shows after
   the program has shown a result, so you can chain calculations.

Type `q` at a prompt to go back to the main menu. Type `q` in the main
menu to quit the program.

### To enter an angle

The angle mode is `RAD` or `DEG`. The mode determines how you type the angle.

In `RAD` mode:

- Type a multiple of π with `pi` or `π`. For example, type `pi/4`,
  `3pi/4`, `-pi/3`, or `2pi`.
- Type a fraction. For example, type `1/4`. The program reads this as `π/4`.
- Type a decimal value. The program reads this value as radians.

In `DEG` mode:

- Type the angle in degrees. For example, type `45`.

## 8. Notes

- The exact display of decimal results is a "snap". EulerForm compares a
  computed value with a set of simple fractions and radicals. If the
  values are equal up to rounding error, the simple value is shown.
  Otherwise the program shows a clean decimal value. Very small and very
  large values are shown in scientific notation, for example `5e-07`.
- A decimal that you type, such as `1.41421`, is shown as you typed it.
  It is not changed to `√2`.
- Angles are shown as a fraction of π when the angle is a multiple
  of π. EulerForm will show the angle as `atan(b/a)` when the parts are
  integers, and shows a decimal value in other cases.
- The CAS part of the program has not been fully tested on every
  calculator OS version. If the CAS can not give an exact value, the
  program shows the snapped or decimal value instead.

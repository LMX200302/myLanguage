# IMP-X: a small imperative language extending IMP

Mini-project for *Programming Language Principles, Design, and Implementation*.
IMP-X extends the IMP language studied in the module with block-scoped local
variable declarations (`let ... in`), comparison conditions and a
`repeat ... until` loop.

## Requirements

- Python 3.9 or newer
- No third-party packages

## Layout

```
src/impx.py        interpreter, tokenizer and recursive-descent parser
src/test_all.py    automated test suite
examples/          required example programs + the distinctive-feature demo
docs/report_draft.md   report draft (source for the submitted PDF)
```

## Running a program

Inputs are integers passed on the command line. They are bound inside the
program to `n1`, `n2`, ...; the interpreter prints the final value of `ans`.

```
python3 src/impx.py examples/addition.impx 12 30
python3 src/impx.py examples/factorial.impx 6
python3 src/impx.py examples/fibonacci.impx 10
```

## Running the tests

```
python3 src/test_all.py
```

## Language summary

- Arithmetic: integer literals, variables, `+ - * / %` (integer division)
- Conditions: comparisons `== != < <= > >=` and negation `not`
- Commands: `skip`, assignment `x = a`, sequencing `c1; c2`,
  `if b then c else c`, `while b do c`, `repeat c until b`,
  block-scoped locals `let x = a in c`, and parenthesised blocks `(c1; c2)`
- Comments start with `--` and run to the end of the line

# IMP-X: an IMP language with local variables

**Name:** <your name> &nbsp; **Student ID:** <your ID>
**Module:** Programming Language Principles, Design, and Implementation (2026/27)

**Git repository:** <https://gitlab.cs.bham.ac.uk/your-username/impx.git>
**Commit hash:** `<fill this in after the final commit>`

## 1. Informal description

My language is called IMP-X. It is an imperative language based on the IMP
language from the module, so it has assignment, sequencing, if/else and while
loops, and programs work by changing the values of variables.

The main thing I added is **local variables**. In ordinary IMP there is one
shared store and every variable is global. IMP-X has the command
`let x = a in c`. It evaluates `a`, stores the result in a new variable `x`,
runs the command `c`, and then removes `x` again. The variable is only visible
inside `c`. If there is already a global variable with the same name, the local
one temporarily shadows it, and the global one is unchanged when the block
finishes.

I also added a `repeat c until b` loop. It is like a while loop but the test is
at the end, so the body always runs at least once. This is a small addition and
most of the work went into the local variables.

A program takes natural number inputs, which are called `n1`, `n2` and so on,
and the answer is the final value of the variable `ans`.

## 2. Formal syntax

`n` is an integer literal and `x` is a variable name.

```
a ::= n | x | a + a | a - a | a * a | a / a | a % a | (a)

b ::= a == a | a != a | a < a | a <= a | a > a | a >= a | not b

c ::= skip
    | x = a
    | c ; c
    | if b then c else c
    | while b do c
    | repeat c until b
    | let x = a in c
    | (c)
```

The grammar does not show precedence. In the concrete syntax `* / %` bind
tighter than `+ -`, and comparisons are below arithmetic. The body of a loop or
if branch is one command; to put several commands there I use parentheses,
for example `while b do (x = x + 1; y = y - 1)`.

## 3. Operational semantics

I use big-step semantics. The store `σ` is now a stack of scopes instead of a
single map. `σ(x)` means look up `x` starting from the top scope, and
`σ[x ↦ v]` means push a new scope containing `x` with value `v`. The rules for
arithmetic, comparisons, sequencing and if are the same as the ones in the
lectures, so I only show the rules that change.

Assignment updates the nearest scope that already contains the variable, rather
than always writing to the global store:

```
 ⟨a, σ⟩ ⇓ v
 ─────────────────────────────
 ⟨x = a, σ⟩ → σ[x := v]
```

The while rules are unchanged from the lectures:

```
 ⟨b, σ⟩ ⇓ false
 ─────────────────
 ⟨while b do c, σ⟩ → σ

 ⟨b, σ⟩ ⇓ true   ⟨c, σ⟩ → σ₁   ⟨while b do c, σ₁⟩ → σ₂
 ─────────────────────────────────────────────────────
 ⟨while b do c, σ⟩ → σ₂
```

The new rule is the one for let. After running the body, the top scope is
removed (written `pop`), so the local variable disappears, but changes the
body made to older scopes stay:

```
 ⟨a, σ⟩ ⇓ v   ⟨c, σ[x ↦ v]⟩ → σ₁
 ───────────────────────────────
 ⟨let x = a in c, σ⟩ → pop(σ₁)
```

For repeat, the body runs first and the condition is checked afterwards:

```
 ⟨c, σ⟩ → σ₁   ⟨b, σ₁⟩ ⇓ true
 ───────────────────────────
 ⟨repeat c until b, σ⟩ → σ₁

 ⟨c, σ⟩ → σ₁   ⟨b, σ₁⟩ ⇓ false   ⟨repeat c until b, σ₁⟩ → σ₂
 ───────────────────────────────────────────────────────────
 ⟨repeat c until b, σ⟩ → σ₂
```

## 4. Implementation

The interpreter is written in Python 3 with no libraries, in the single file
`src/impx.py`. The store is a Python list of dictionaries, where the last
element is the current scope. Looking up a variable just searches the list
backwards. For `let`, the interpreter appends a new dictionary containing the
local variable, runs the body, and then pops the dictionary off, which is
exactly the `pop` rule above.

A tokenizer first splits the source into tokens, and a recursive descent
parser builds the AST. The parser methods for expressions are nested to match
the precedence: `aexpr` calls `term`, which calls `factor`. The AST is made of
small classes such as `Num`, `BinOp`, `While` and `Let`, and three functions
evaluate them: `eval_aexpr`, `eval_bexpr` and `execute`. Each command class has
one branch in `execute`, so the code follows the semantic rules in section 3
quite directly.

## 5. Distinctive-feature example

The file `examples/locals_demo.impx` shows how local variables behave. A global
`x` is set to 10, and then a `let` block creates a local `x` equal to 100 and
changes it to 101. When the block ends that local `x` is removed, so the global
`x` is still 10. A repeat loop then counts the global `x` up to 13, which is the
final answer. If variables were global like in plain IMP, the program would
instead see 101 after the block and finish straight away, so the output really
depends on the scoping rule. The four required programs (addition, half,
factorial and Fibonacci) are also in the examples folder, and `test_all.py`
checks all of them.

## 6. Reflection on AI use and collaboration

<Delete this note and write your own paragraph. Say what you used AI for, what
you discussed with classmates, and what you did yourself. Keep it honest and
specific, not generic.>

# quick checks for the example programs
import os
from impx import run

examples = os.path.join(os.path.dirname(__file__), "..", "examples")

def check(filename, inputs, expected):
    with open(os.path.join(examples, filename)) as f:
        got = run(f.read(), inputs)
    print(filename, inputs, "->", got)
    assert got == expected, "expected " + str(expected)

check("addition.impx", [3, 4], 7)
check("addition.impx", [0, 0], 0)
check("half.impx", [0], 0)
check("half.impx", [1], 0)
check("half.impx", [7], 3)
check("half.impx", [10], 5)
check("factorial.impx", [0], 1)
check("factorial.impx", [5], 120)
check("fibonacci.impx", [0], 0)
check("fibonacci.impx", [1], 1)
check("fibonacci.impx", [10], 55)
check("locals_demo.impx", [], 13)

print("all checks passed")

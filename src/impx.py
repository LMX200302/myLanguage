# IMP-X: interpreter for my mini-project language.
# Based on IMP from the lectures, with local variables (let ... in)
# and a repeat loop. Run: python3 impx.py <file> [inputs]
import sys


# ---- AST nodes ----
class Num:
    def __init__(self, value):
        self.value = value

class Var:
    def __init__(self, name):
        self.name = name

class BinOp:
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right

class Cmp:
    def __init__(self, op, left, right):
        self.op = op
        self.left = left
        self.right = right

class Not:
    def __init__(self, expr):
        self.expr = expr

class Skip:
    pass

class Assign:
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr

class Seq:
    def __init__(self, first, second):
        self.first = first
        self.second = second

class If:
    def __init__(self, cond, then, els):
        self.cond = cond
        self.then = then
        self.els = els

class While:
    def __init__(self, cond, body):
        self.cond = cond
        self.body = body

class Repeat:
    def __init__(self, body, cond):
        self.body = body
        self.cond = cond

class Let:
    # let x = expr in body, x only exists inside body
    def __init__(self, name, expr, body):
        self.name = name
        self.expr = expr
        self.body = body


# ---- store: a stack of scopes, each scope is a dict ----
scopes = [{}]

def lookup(name):
    for s in reversed(scopes):
        if name in s:
            return s[name]
    raise Exception("variable not defined: " + name)

def do_assign(name, value):
    # update the nearest scope that has this variable,
    # otherwise create it in the current scope
    for s in reversed(scopes):
        if name in s:
            s[name] = value
            return
    scopes[-1][name] = value


# ---- expressions ----
def eval_aexpr(e):
    if isinstance(e, Num):
        return e.value
    if isinstance(e, Var):
        return lookup(e.name)
    l = eval_aexpr(e.left)
    r = eval_aexpr(e.right)
    if e.op == '+':
        return l + r
    if e.op == '-':
        return l - r
    if e.op == '*':
        return l * r
    if e.op == '/':
        return l // r
    if e.op == '%':
        return l % r
    raise Exception("bad operator " + e.op)

def eval_bexpr(e):
    if isinstance(e, Cmp):
        l = eval_aexpr(e.left)
        r = eval_aexpr(e.right)
        if e.op == '==':
            return l == r
        if e.op == '!=':
            return l != r
        if e.op == '<':
            return l < r
        if e.op == '<=':
            return l <= r
        if e.op == '>':
            return l > r
        if e.op == '>=':
            return l >= r
    if isinstance(e, Not):
        return not eval_bexpr(e.expr)
    raise Exception("bad boolean expression")


# ---- commands ----
def execute(c):
    if isinstance(c, Skip):
        pass
    elif isinstance(c, Assign):
        do_assign(c.name, eval_aexpr(c.expr))
    elif isinstance(c, Seq):
        execute(c.first)
        execute(c.second)
    elif isinstance(c, If):
        if eval_bexpr(c.cond):
            execute(c.then)
        else:
            execute(c.els)
    elif isinstance(c, While):
        while eval_bexpr(c.cond):
            execute(c.body)
    elif isinstance(c, Repeat):
        # runs at least once
        execute(c.body)
        while not eval_bexpr(c.cond):
            execute(c.body)
    elif isinstance(c, Let):
        scopes.append({c.name: eval_aexpr(c.expr)})
        execute(c.body)
        scopes.pop()


# ---- tokenizer ----
keywords = ['if', 'then', 'else', 'while', 'do', 'repeat', 'until',
            'let', 'in', 'not', 'skip']

def tokenize(text):
    out = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch.isspace():
            i += 1
        elif text[i:i+2] == '--':   # comment until end of line
            while i < len(text) and text[i] != '\n':
                i += 1
        elif ch.isdigit():
            j = i
            while j < len(text) and text[j].isdigit():
                j += 1
            out.append(('num', int(text[i:j])))
            i = j
        elif ch.isalpha():
            j = i
            while j < len(text) and text[j].isalnum():
                j += 1
            word = text[i:j]
            out.append((word, word) if word in keywords else ('var', word))
            i = j
        elif text[i:i+2] in ('==', '!=', '<=', '>='):
            out.append((text[i:i+2], text[i:i+2]))
            i += 2
        elif ch in '+-*/%<>=();':
            out.append((ch, ch))
            i += 1
        else:
            raise Exception("unexpected character: " + ch)
    out.append(('eof', None))
    return out


# ---- parser (recursive descent) ----
# tokens that end a command
STOPS = ['eof', ')', 'else', 'until']

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos]

    def take(self):
        t = self.tokens[self.pos]
        self.pos += 1
        return t

    def expect(self, kind):
        if self.peek()[0] != kind:
            raise Exception("expected " + kind + " but got " + self.peek()[0])
        return self.take()

    def parse(self):
        c = self.command()
        self.expect('eof')
        return c

    def command(self):
        c = self.one_command()
        while self.peek()[0] == ';' and self.tokens[self.pos + 1][0] not in STOPS:
            self.take()
            c = Seq(c, self.one_command())
        return c

    def one_command(self):
        kind = self.peek()[0]
        if kind == 'skip':
            self.take()
            return Skip()
        if kind == 'var':
            name = self.take()[1]
            self.expect('=')
            return Assign(name, self.aexpr())
        if kind == 'if':
            self.take()
            cond = self.bexpr()
            self.expect('then')
            then = self.one_command()
            self.expect('else')
            return If(cond, then, self.one_command())
        if kind == 'while':
            self.take()
            cond = self.bexpr()
            self.expect('do')
            return While(cond, self.one_command())
        if kind == 'repeat':
            self.take()
            body = self.one_command()
            self.expect('until')
            return Repeat(body, self.bexpr())
        if kind == 'let':
            self.take()
            name = self.expect('var')[1]
            self.expect('=')
            expr = self.aexpr()
            self.expect('in')
            return Let(name, expr, self.one_command())
        if kind == '(':
            self.take()
            c = self.command()
            self.expect(')')
            return c
        raise Exception("unexpected token: " + kind)

    def bexpr(self):
        if self.peek()[0] == 'not':
            self.take()
            return Not(self.bexpr())
        left = self.aexpr()
        op = self.take()[0]
        if op not in ('==', '!=', '<', '<=', '>', '>='):
            raise Exception("expected comparison")
        return Cmp(op, left, self.aexpr())

    # aexpr and term handle precedence
    def aexpr(self):
        e = self.term()
        while self.peek()[0] in ('+', '-'):
            op = self.take()[0]
            e = BinOp(op, e, self.term())
        return e

    def term(self):
        e = self.factor()
        while self.peek()[0] in ('*', '/', '%'):
            op = self.take()[0]
            e = BinOp(op, e, self.factor())
        return e

    def factor(self):
        kind, val = self.peek()
        if kind == 'num':
            self.take()
            return Num(val)
        if kind == 'var':
            self.take()
            return Var(val)
        if kind == '(':
            self.take()
            e = self.aexpr()
            self.expect(')')
            return e
        raise Exception("unexpected token in expression: " + kind)


def run(source, inputs):
    global scopes
    tree = Parser(tokenize(source)).parse()
    scopes = [{}]
    for i, v in enumerate(inputs, 1):
        scopes[0]['n' + str(i)] = v
    execute(tree)
    return lookup('ans')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("usage: python3 impx.py <program.impx> [inputs]")
        sys.exit(1)
    with open(sys.argv[1]) as f:
        source = f.read()
    print(run(source, [int(x) for x in sys.argv[2:]]))

"""Bounded beginner C/C++/Java interpreter. Unsupported constructs fail explicitly."""

import ast
import re
from pycparser import c_ast as A, c_parser


class LessonError(ValueError):
    pass


def translate(lang, src):
    # Keep strings intact when stripping comments and recognizing language tokens.
    token = r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*[\s\S]*?\*/'
    strings = []

    def shield(m):
        if not m[0].startswith('"'):
            return " " + "\n" * m[0].count("\n")
        strings.append(m[0])
        return f" __cvstr{len(strings) - 1} "

    if "__cv" in src:
        raise LessonError(
            "Names starting with __cv are reserved by the teaching runtime."
        )
    src = re.sub(token, shield, src)
    if lang in ("c", "cpp"):
        header = "stdio.h" if lang == "c" else "iostream"
        src = re.sub(
            r"(?m)^\s*#\s*include\s*<" + re.escape(header) + r">[ \t]*$", "", src
        )
    if lang == "cpp":
        src = re.sub(
            r"\bstd\s*::\s*cout\s*<<\s*([^;{}]+);",
            lambda m: "cv_output(" + ",".join(m[1].split("<<")) + ");",
            src,
        )
        src = re.sub(r"\bstd\s*::\s*cin\s*>>\s*(\w+)\s*;", r"cv_input(&\1);", src)
        src = re.sub(r"\bstd\s*::\s*endl\b", r'"\\n"', src)
    if lang == "java":
        shell = re.fullmatch(
            r"\s*(?:public\s+)?class\s+Main\s*\{\s*public\s+static\s+void\s+main\s*\(\s*String\s*\[\s*\]\s+args\s*\)\s*\{([\s\S]*)\}\s*\}\s*",
            src,
        )
        if not shell:
            raise LessonError(
                "Keep the Main class and public static void main(String[] args) entry point."
            )
        src = "\n" * src[: shell.start(1)].count("\n") + "int main() {" + shell[1] + "}"
        src = re.sub(r"\bSystem\s*\.\s*out\s*\.\s*println\s*\(", "cv_println(", src)
        src = re.sub(
            r"\bInteger\s*\.\s*parseInt\s*\(\s*args\s*\[\s*0\s*\]\s*\)", "cv_arg()", src
        )
    return re.sub(r"\b__cvstr(\d+)\b", lambda m: strings[int(m[1])], src)


def bounded(value):
    if type(value) == int and not -2147483648 <= value <= 2147483647:
        raise LessonError("This teaching runtime supports signed 32-bit integers.")
    if isinstance(value, str) and len(value) > 8192:
        raise LessonError("Output limit exceeded.")
    return value


class Returned(Exception):
    pass


class Pointer:
    def __init__(self, scope, name):
        self.scope = scope
        self.name = name


class Interpreter:
    def __init__(self, lang, stdin):
        self.lang = lang
        self.input = stdin.split()
        self.env = [{}]
        self.output = ""
        self.budget = 10000
        self.trace = []

    def snapshot(self, node):
        if len(self.trace) >= 192 or node.coord is None:
            return
        values = {}
        for scope in self.env:
            for key, value in scope.items():
                if isinstance(value, Pointer):
                    values[key] = "&" + value.name
                else:
                    values[key] = value
        self.trace.append(
            {
                "line": node.coord.line,
                "statement": type(node).__name__,
                "variables": values,
                "stack": ["main"],
            }
        )

    def variable(self, name):
        for scope in reversed(self.env):
            if name in scope:
                return scope
        raise LessonError(f"Declare {name} before using it.")

    def emit(self, text):
        self.output = bounded(self.output + text)

    def visit(self, n):
        if n is None:
            return None
        self.budget -= 1
        if self.budget < 0:
            raise LessonError("Step limit reached. Check the loop condition.")
        if isinstance(
            n, (A.Decl, A.Assignment, A.If, A.For, A.While, A.FuncCall, A.Return)
        ):
            self.snapshot(n)
        if isinstance(n, A.Compound):
            self.env.append({})
            try:
                for node in n.block_items or []:
                    self.visit(node)
            finally:
                self.env.pop()
        elif isinstance(n, A.DeclList):
            for decl in n.decls:
                self.visit(decl)
        elif isinstance(n, A.Decl):
            if (
                self.lang == "c"
                and isinstance(n.type, A.PtrDecl)
                and isinstance(n.type.type, A.TypeDecl)
                and n.type.type.type.names == ["int"]
            ):
                value = self.visit(n.init)
                if not isinstance(value, Pointer) or n.name in self.env[-1]:
                    raise LessonError(
                        "Initialize the pointer with the address of an integer."
                    )
                self.env[-1][n.name] = value
                return
            if (
                not isinstance(n.type, A.TypeDecl)
                or n.type.type.names != ["int"]
                or n.name in self.env[-1]
            ):
                raise LessonError("Declare each int once in its scope.")
            self.env[-1][n.name] = self.visit(n.init) if n.init else None
        elif isinstance(n, A.ID):
            v = self.variable(n.name)[n.name]
            if v is None:
                raise LessonError(f"Give {n.name} a value before reading it.")
            return v
        elif isinstance(n, A.Constant):
            if n.type == "string":
                return bounded(ast.literal_eval(n.value))
            if n.type == "int":
                return bounded(int(n.value, 0))
        elif isinstance(n, A.Assignment):
            if isinstance(n.lvalue, A.ID):
                name = n.lvalue.name
                scope = self.variable(name)
            elif isinstance(n.lvalue, A.UnaryOp) and n.lvalue.op == "*":
                ptr = self.visit(n.lvalue.expr)
                if not isinstance(ptr, Pointer) or not any(
                    sc is ptr.scope for sc in self.env
                ):
                    raise LessonError("The pointer must refer to a live register.")
                name = ptr.name
                scope = ptr.scope
            else:
                raise LessonError("Assign to a register or a live integer pointer.")
            value = self.visit(n.rvalue)
            if type(value) != int:
                raise LessonError("An int needs a whole-number value.")
            if n.op == "=":
                scope[name] = value
            elif n.op in ("+=", "-="):
                scope[name] = bounded(
                    self.visit(n.lvalue) + (value if n.op == "+=" else -value)
                )
            else:
                raise LessonError("Use =, += or -= in a teaching assignment.")
        elif isinstance(n, A.UnaryOp):
            if self.lang == "c" and n.op == "&" and isinstance(n.expr, A.ID):
                return Pointer(self.variable(n.expr.name), n.expr.name)
            v = self.visit(n.expr)
            if (
                n.op == "*"
                and isinstance(v, Pointer)
                and any(sc is v.scope for sc in self.env)
            ):
                if v.scope[v.name] is None:
                    raise LessonError(
                        "Initialize the referenced register before reading it."
                    )
                return v.scope[v.name]
            if n.op in ("p++", "++", "p--", "--") and isinstance(n.expr, A.ID):
                name = n.expr.name
                val = bounded(v + (1 if "+" in n.op else -1))
                self.variable(name)[name] = val
                return v if n.op.startswith("p") else val
            if n.op == "-":
                return bounded(-v)
            if n.op == "!":
                return int(not v)
            raise LessonError("Unsupported unary operator.")
        elif isinstance(n, A.BinaryOp):
            a = self.visit(n.left)
            if n.op == "&&":
                return int(bool(a) and bool(self.visit(n.right)))
            if n.op == "||":
                return int(bool(a) or bool(self.visit(n.right)))
            b = self.visit(n.right)
            if (
                n.op == "+"
                and self.lang == "java"
                and (isinstance(a, str) or isinstance(b, str))
            ):
                return bounded(str(a) + str(b))
            if not isinstance(a, int) or not isinstance(b, int):
                raise LessonError("Use integer operands in this expression.")
            ops = {
                "+": lambda: a + b,
                "-": lambda: a - b,
                "*": lambda: a * b,
                "/": lambda: int(a / b),
                "%": lambda: a - int(a / b) * b,
                "==": lambda: int(a == b),
                "!=": lambda: int(a != b),
                ">": lambda: int(a > b),
                "<": lambda: int(a < b),
                ">=": lambda: int(a >= b),
                "<=": lambda: int(a <= b),
            }
            if n.op not in ops:
                raise LessonError("Unsupported binary operator.")
            return bounded(ops[n.op]())
        elif isinstance(n, A.If):
            self.visit(n.iftrue if self.visit(n.cond) else n.iffalse)
        elif isinstance(n, (A.For, A.While)):
            self.env.append({})
            try:
                if isinstance(n, A.For):
                    self.visit(n.init)
                while n.cond is None or self.visit(n.cond):
                    self.budget -= 1
                    if self.budget < 0:
                        raise LessonError("Step limit reached. Check your loop.")
                    self.visit(n.stmt)
                    if isinstance(n, A.For):
                        self.visit(n.next)
            finally:
                self.env.pop()
        elif isinstance(n, A.FuncCall) and isinstance(n.name, A.ID):
            name = n.name.name
            args = n.args.exprs if n.args else []
            if name in ("scanf", "cv_input"):
                if name == "scanf" and (len(args) != 2 or self.visit(args[0]) != "%d"):
                    raise LessonError('Use scanf("%d", &name) to read an integer.')
                arg = args[-1]
                if (
                    not isinstance(arg, A.UnaryOp)
                    or arg.op != "&"
                    or not isinstance(arg.expr, A.ID)
                ):
                    raise LessonError("Input needs an integer destination.")
                self.variable(arg.expr.name)[arg.expr.name] = bounded(
                    int(self.input.pop(0))
                )
                return 1
            values = [self.visit(arg) for arg in args]
            if name == "printf" and self.lang == "c" and values:
                fmt = values[0]
                if not isinstance(fmt, str) or re.search(r"%(?![%d])", fmt):
                    raise LessonError("Use %d for an integer in a format string.")
                self.emit(fmt % tuple(values[1:]))
            elif name == "puts" and self.lang == "c" and len(values) == 1:
                self.emit(str(values[0]) + "\n")
            elif name == "cv_output" and self.lang == "cpp":
                self.emit("".join(map(str, values)))
            elif name == "cv_println" and self.lang == "java" and len(values) <= 1:
                self.emit("".join(map(str, values)) + "\n")
            elif name == "cv_arg" and self.lang == "java":
                return bounded(int(self.input[0]))
            else:
                raise LessonError(
                    f"Function {name} is unavailable in the teaching runtime."
                )
        elif isinstance(n, A.Return):
            self.visit(n.expr)
            raise Returned()
        elif not isinstance(n, A.EmptyStatement):
            raise LessonError(
                f"{type(n).__name__} is outside the beginner language subset."
            )


def execute(lang, source, stdin, trace=None):
    tree = c_parser.CParser().parse(translate(lang, source), filename="program")
    if (
        len(tree.ext) != 1
        or not isinstance(tree.ext[0], A.FuncDef)
        or tree.ext[0].decl.name != "main"
    ):
        raise LessonError("The teaching runtime expects one main function.")
    vm = Interpreter(lang, stdin)
    try:
        vm.visit(tree.ext[0].body)
    except Returned:
        pass
    if trace is not None:
        trace.extend(vm.trace)
    return vm.output

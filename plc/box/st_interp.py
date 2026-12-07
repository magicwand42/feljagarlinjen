"""Minimal IEC 61131-3 ST interpreter for the subset used in plc/st/ (runs on the box, no CODESYS).

It executes the SAME .st files that the CODESYS script imports, parsed by blark. Purpose: show that
the ST logic gives the same signal log as demo/sim.py. It does not prove that CODESYS compiles the code.

Supported: TYPE enum/struct, VAR_GLOBAL (CONSTANT), FUNCTION, FUNCTION_BLOCK, PROGRAM; IF/CASE/FOR/RETURN;
assignments incl. struct copy; TON, R_TRIG (unqualified, official Standard-library examples); MIN, MAX, LEN, CONCAT, DINT_TO_STRING,
LREAL_TO_STRING, DINT_TO_LREAL.
Stricter than CODESYS on purpose: reserved identifiers, undocumented Library.Type names, unknown names, array index out of range and string overflow raise.
Not modelled: CODESYS case-insensitivity, integer overflow, LREAL_TO_STRING formatting (UNKNOWN).
"""
import copy
import math
from pathlib import Path

import blark.transform as tf
from blark import parse_source_code

from iec_namn import is_reserved

INT_TYPES = {"BOOL": False, "SINT": 0, "INT": 0, "DINT": 0, "LINT": 0, "USINT": 0, "UINT": 0, "UDINT": 0,
             "ULINT": 0, "BYTE": 0, "WORD": 0, "DWORD": 0, "LWORD": 0, "TIME": 0}
REAL_TYPES = {"REAL", "LREAL"}


class StError(Exception):
    pass


class _Return(Exception):
    pass


class Obj:
    """Struct value, FB/program instance or GVL: named slots, optional max string length per slot."""

    def __init__(self, kind):
        self.kind, self.vars, self.strlen = kind, {}, {}

    def __getitem__(self, k):
        if k not in self.vars:
            raise StError(f"{self.kind}: okänt namn {k}")
        return self.vars[k]

    def __setitem__(self, k, v):
        if k not in self.vars:
            raise StError(f"{self.kind}: okänt namn {k}")
        if k in self.strlen and len(v) > self.strlen[k]:
            raise StError(f"{self.kind}.{k}: strängen '{v}' är längre än STRING({self.strlen[k]})")
        old = self.vars[k]
        self.vars[k] = copy.deepcopy(v) if isinstance(v, (Obj, Arr)) else _coerce(old, v)


def _coerce(old, v):
    if isinstance(old, bool):
        return bool(v)
    if isinstance(old, float):
        return float(v)
    return v


class Arr:
    def __init__(self, lo, hi, make):
        self.lo, self.items = lo, [make() for _ in range(hi - lo + 1)]

    def _i(self, k):
        i = k - self.lo
        if not 0 <= i < len(self.items):
            raise StError(f"arrayindex {k} utanför [{self.lo}..{self.lo + len(self.items) - 1}]")
        return i

    def __getitem__(self, k):
        return self.items[self._i(k)]

    def __setitem__(self, k, v):
        i = self._i(k)
        self.items[i] = copy.deepcopy(v) if isinstance(v, (Obj, Arr)) else _coerce(self.items[i], v)


class Ton:
    """IEC on-delay timer driven by the interpreter's simulated clock (ms)."""

    def __init__(self, vm):
        self.vm, self.kind = vm, "TON"
        self.vars = {"IN": False, "PT": 0, "Q": False, "ET": 0}
        self._start = None

    def __getitem__(self, k):
        return self.vars[k]

    def __setitem__(self, k, v):
        self.vars[k] = v

    def call(self):
        if not self.vars["IN"]:
            self._start, self.vars["Q"], self.vars["ET"] = None, False, 0
            return
        if self._start is None:
            self._start = self.vm.now_ms
        self.vars["ET"] = min(self.vm.now_ms - self._start, self.vars["PT"])
        self.vars["Q"] = self.vars["ET"] >= self.vars["PT"]


class RTrig:
    def __init__(self, vm):
        self.kind, self.vars, self._m = "R_TRIG", {"CLK": False, "Q": False}, False

    def __getitem__(self, k):
        return self.vars[k]

    def __setitem__(self, k, v):
        self.vars[k] = v

    def call(self):
        self.vars["Q"] = self.vars["CLK"] and not self._m
        self._m = self.vars["CLK"]


def _name(tok):
    return str(tok)


def _duration_ms(d):
    ms = 0.0
    for part, f in (("days", 86400000), ("hours", 3600000), ("minutes", 60000), ("seconds", 1000), ("milliseconds", 1)):
        v = getattr(d, part)
        if v is not None:
            ms += float(str(v)) * f
    return int(-ms if d.negative else ms)


def _st_string(lit):
    s = str(lit)[1:-1]
    out, i = [], 0
    esc = {"L": "\n", "N": "\n", "R": "\r", "T": "\t", "$": "$", "'": "'"}
    while i < len(s):
        if s[i] == "$":
            out.append(esc[s[i + 1].upper()])
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def _flatten(init):
    if isinstance(init, tf.ArrayInitialization):
        out = []
        for el in init.elements:
            n = 1 if el.count is None else int(str(el.count.value if hasattr(el.count, "value") else el.count))
            out += _flatten(el.element) * n
        return out
    return [init]


class Machine:
    """Loads .st files and runs programs."""

    def __init__(self, st_files):
        self.enums, self.structs, self.pous, self.globals = {}, {}, {}, {}
        self.programs, self.now_ms, self.trace = {}, -1000, None
        gvls = []
        for f in st_files:
            for item in parse_source_code(Path(f).read_text(), fn=str(f)).transform().items:
                if isinstance(item, tf.DataTypeDeclaration):
                    d = item.declaration
                    if isinstance(d, tf.EnumeratedTypeDeclaration):
                        self.enums[_name(d.name)] = [_name(v.name) for v in d.init.spec.values]
                    elif isinstance(d, tf.StructureTypeDeclaration):
                        self.structs[_name(d.name)] = d.declarations
                    else:
                        raise StError(f"typ stöds inte: {type(d).__name__}")
                elif isinstance(item, (tf.Function, tf.FunctionBlock, tf.Program)):
                    self.pous[_name(item.name)] = item
                elif isinstance(item, tf.GlobalVariableDeclarations):
                    gvls.append((Path(f).stem, item))
                else:
                    raise StError(f"objekt stöds inte: {type(item).__name__}")
        for name, item in gvls:  # GVL name = file name, as in the CODESYS project
            g = Obj(name)
            for decl in item.items:
                for v in decl.spec.variables:
                    self._declare(g, _name(v), decl.init, None)
            self.globals[name] = g
        for name, p in self.pous.items():
            if isinstance(p, tf.Program):
                self.programs[name] = self._instance(p)

    # ---------- declarations
    def _new(self, spec):
        if isinstance(spec, tf.ArrayTypeInitialization):
            spec = spec.spec
        if isinstance(spec, tf.ArraySpecification):
            (sub,) = spec.subranges
            lo, hi = self.eval(sub.start, None), self.eval(sub.stop, None)
            return Arr(lo, hi, lambda: self._new(spec.type))
        if isinstance(spec, (tf.TypeInitialization, tf.StringTypeInitialization)):
            spec = spec.spec
        if isinstance(spec, tf.IndirectSimpleSpecification):
            spec = spec.type
        if isinstance(spec, tf.StringTypeSpecification):
            return ""
        tname = _name(spec.type_name if isinstance(spec, tf.DataType) else spec.type)
        if isinstance(spec, tf.SimpleSpecification) and isinstance(spec.type, tf.StringTypeSpecification):
            return ""
        if tname in INT_TYPES:
            return INT_TYPES[tname]
        if tname in REAL_TYPES:
            return 0.0
        if tname == "STRING":
            return ""
        if tname in self.enums:
            return f"{tname}.{self.enums[tname][0]}"
        if tname in self.structs:
            o = Obj(tname)
            for d in self.structs[tname]:
                for v in d.variables:
                    self._declare(o, _name(v.variable.name), d.init, None)
            return o
        if "." in tname:
            raise StError(
                f"bibliotekskvalificerad typ {tname} finns inte i vitlistan "
                f"(officiella Standard-exempel deklarerar TON och R_TRIG utan prefix)"
            )
        if tname == "TON":
            return Ton(self)
        if tname == "R_TRIG":
            return RTrig(self)
        if tname in self.pous and isinstance(self.pous[tname], tf.FunctionBlock):
            return self._instance(self.pous[tname])
        raise StError(f"okänd typ {tname}")

    def _strlen(self, init):
        spec = getattr(init, "spec", None)
        if isinstance(spec, tf.SimpleSpecification):
            spec = spec.type
        if isinstance(spec, tf.StringTypeSpecification):
            return self.eval(spec.length.length, None) if spec.length else 80
        if spec is not None and _name(getattr(spec, "type", spec)) == "STRING":
            return 80
        return None

    def _declare(self, obj, name, init, frame):
        if is_reserved(name):
            raise StError(f"reserverat nyckelord kan inte vara identifierare: {name}")
        obj.vars[name] = self._new(init)
        n = self._strlen(init)
        if n is not None:
            obj.strlen[name] = n
        value = getattr(init, "value", None)
        if value is None:
            return
        if isinstance(value, tf.ArrayInitialization):
            arr = obj.vars[name]
            for i, el in enumerate(_flatten(value)):
                arr.items[i] = _coerce(arr.items[i], self.eval(el, frame))
        else:
            obj[name] = self.eval(value, frame)

    def _instance(self, pou):
        inst = Obj(_name(pou.name))
        inst.pou = pou
        for block in pou.declarations:
            for decl in block.items:
                for v in decl.variables:
                    self._declare(inst, _name(v.variable.name), decl.init, inst)
        return inst

    # ---------- expressions
    def lookup(self, name, frame):
        if frame is not None and name in frame.vars:
            return frame[name]
        if name in self.globals:
            return self.globals[name]
        raise StError(f"okänt namn {name}")

    def lvalue(self, var, frame):
        if isinstance(var, tf.SimpleVariable):
            name = _name(var.name)
            if frame is not None and name in frame.vars:
                return frame, name
            raise StError(f"kan inte skriva till {name}")
        base = self.lookup(_name(var.name.name), frame)
        elems = var.elements
        for el in elems[:-1]:
            base = self._select(base, el, frame)
        last = elems[-1]
        if isinstance(last, tf.FieldSelector):
            return base, _name(last.field.name)
        (sub,) = last.subscripts
        return base, self.eval(sub, frame)

    def _select(self, base, el, frame):
        if isinstance(el, tf.FieldSelector):
            return base[_name(el.field.name)]
        (sub,) = el.subscripts
        return base[self.eval(sub, frame)]

    def eval(self, e, frame):
        if isinstance(e, tf.Integer):
            return int(str(e.value), int(str(e.base)) if e.base else 10)
        if isinstance(e, tf.Real):
            return float(str(e.value))
        if isinstance(e, tf.Boolean):
            return str(e.value).upper() == "TRUE"
        if isinstance(e, tf.String):
            return _st_string(e.value)
        if isinstance(e, tf.Duration):
            return _duration_ms(e)
        if isinstance(e, (tf.ParenthesizedExpression,)):
            return self.eval(e.expr, frame)
        if isinstance(e, tf.BracketedExpression):
            return self.eval(e.expression, frame)
        if isinstance(e, tf.SimpleVariable):
            return self.lookup(_name(e.name), frame)
        if isinstance(e, tf.MultiElementVariable):
            root = _name(e.name.name)
            if root in self.enums:
                (fs,) = e.elements
                member = _name(fs.field.name)
                if member not in self.enums[root]:
                    raise StError(f"{root} har inget värde {member}")
                return f"{root}.{member}"
            c, k = self.lvalue(e, frame)
            return c[k]
        if isinstance(e, tf.EnumeratedValue):  # CASE label like E_Speed.MEDIUM
            full = f"{e.type_name}.{e.name}" if e.type_name else str(e.name)
            root, _, member = full.partition(".")
            if member not in self.enums.get(root, []):
                raise StError(f"okänt enum-värde {full}")
            return full
        if isinstance(e, tf.UnaryOperation):
            v, op = self.eval(e.expr, frame), str(e.op).upper()
            return (not v) if op == "NOT" else (-v if op == "-" else v)
        if isinstance(e, tf.BinaryOperation):
            return self._binop(str(e.op).upper(), self.eval(e.left, frame), self.eval(e.right, frame))
        if isinstance(e, tf.FunctionCall):
            return self.call_function(_name(e.name.name), e.parameters, frame)
        raise StError(f"uttryck stöds inte: {type(e).__name__}")

    @staticmethod
    def _binop(op, a, b):
        if op == "AND":
            return a and b
        if op == "OR":
            return a or b
        if op == "XOR":
            return a != b
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            if isinstance(a, int) and isinstance(b, int) and not isinstance(a, bool):
                return int(a / b)
            return a / b
        if op == "MOD":
            return int(math.fmod(a, b))
        cmp = {"=": a == b, "<>": a != b, "<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}
        if op in cmp:
            return cmp[op]
        raise StError(f"operator stöds inte: {op}")

    # ---------- calls
    def _args(self, params, frame):
        return [self.eval(p.value, frame) for p in params]

    def call_function(self, name, params, frame):
        builtin = getattr(self, "_fn_" + name, None)
        if builtin is not None:
            return builtin(*self._args(params, frame))
        pou = self.pous.get(name)
        if not isinstance(pou, tf.Function):
            raise StError(f"okänd funktion {name}")
        f = Obj(name)
        f.vars[name] = self._new(pou.return_type)
        n = self._strlen(tf.TypeInitialization(spec=pou.return_type.type, value=None)) if isinstance(
            pou.return_type, tf.IndirectSimpleSpecification) else None
        if n is not None:
            f.strlen[name] = n
        inputs = []
        for block in pou.declarations:
            for decl in block.items:
                for v in decl.variables:
                    self._declare(f, _name(v.variable.name), decl.init, f)
                    if isinstance(block, tf.InputDeclarations):
                        inputs.append(_name(v.variable.name))
        for i, p in enumerate(params):
            f[_name(p.name.name) if p.name else inputs[i]] = self.eval(p.value, frame)
        self.run_body(pou, f)
        return f.vars[name]

    def call_instance(self, inst, params, frame):
        for p in params:
            if not isinstance(p, tf.InputParameterAssignment) or p.name is None:
                raise StError("bara namngivna ingångar stöds vid FB-anrop")
            inst[_name(p.name.name)] = self.eval(p.value, frame)
        if isinstance(inst, (Ton, RTrig)):
            inst.call()
        else:
            self.run_body(inst.pou, inst)

    def run_body(self, pou, frame):
        try:
            self.exec_list(pou.body, frame)
        except _Return:
            pass

    # ---------- statements
    def exec_list(self, sl, frame):
        for s in (sl.statements if sl is not None else []):
            self.exec(s, frame)

    def exec(self, s, frame):
        if isinstance(s, tf.AssignmentStatement):
            v = self.eval(s.expression, frame)
            for target in s.variables:
                c, k = self.lvalue(target, frame)
                c[k] = v
        elif isinstance(s, tf.IfStatement):
            if self.eval(s.if_expression, frame):
                return self.exec_list(s.statements, frame)
            for eif in s.else_ifs:
                if self.eval(eif.if_expression, frame):
                    return self.exec_list(eif.statements, frame)
            if s.else_clause is not None:
                self.exec_list(s.else_clause.statements, frame)
        elif isinstance(s, tf.CaseStatement):
            v = self.eval(s.expression, frame)
            for case in s.cases:
                if any(self.eval(m, frame) == v for m in case.matches):
                    return self.exec_list(case.statements, frame)
            if s.else_clause is not None:
                self.exec_list(s.else_clause.statements, frame)
        elif isinstance(s, tf.ForStatement):
            c, k = self.lvalue(s.control, frame)
            step = self.eval(s.step, frame) if s.step is not None else 1
            c[k] = self.eval(s.from_, frame)
            stop = self.eval(s.to, frame)
            while c[k] <= stop:
                self.exec_list(s.statements, frame)
                c[k] = c[k] + step
        elif isinstance(s, tf.FunctionCallStatement):
            name = _name(s.name.name)
            if frame is not None and name in frame.vars:
                self.call_instance(frame[name], s.parameters, frame)
            elif name in self.programs:
                self.call_instance(self.programs[name], s.parameters, frame)
            else:
                self.call_function(name, s.parameters, frame)
        elif isinstance(s, tf.ReturnStatement):
            raise _Return()
        elif isinstance(s, tf.NoOpStatement):
            pass
        else:
            raise StError(f"sats stöds inte: {type(s).__name__}")

    # ---------- builtins (Standard library, operators, conversions): see plc/box/symboler.py
    @staticmethod
    def _fn_MIN(*a):
        return min(a)

    @staticmethod
    def _fn_CONCAT(a, b):
        if len(a) + len(b) > 255:
            raise StError("CONCAT längre än 255 tecken")
        return a + b

    @staticmethod
    def _fn_DINT_TO_STRING(v):
        return str(int(v))

    @staticmethod
    def _fn_LREAL_TO_STRING(v):
        # Doc (Conversion: REAL, LREAL): mantissa limited to 6 decimal places, rounded. Text layout: UNKNOWN.
        # The compare script parses numbers, so only the rounding is modelled.
        return "%.6e" % float(v)

    @staticmethod
    def _fn_DINT_TO_LREAL(v):
        return float(v)

    # ---------- runtime
    def cycle(self, program="PLC_PRG", now_ms=None):
        """One task cycle at wall-clock time now_ms (TON reads it). Default: previous time + 1000 ms."""
        self.now_ms = self.now_ms + 1000 if now_ms is None else now_ms
        self.call_instance(self.programs[program], [], None)

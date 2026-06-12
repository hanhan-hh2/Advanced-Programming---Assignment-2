from __future__ import annotations

from dataclasses import dataclass

from ifp_ast import CHARS, CHARS_DECODED, TBinOp, TBool, TIf, TInt, TLam, TString, TUnOp, TVar, Term
from printer import encode_string, to_base94


MAX_STEPS = 10_000_000

# Định nghĩa các lỗi
class InterpreterError(Exception):
    pass # cha của tất cả các lỗi


class BetaReductionLimit(InterpreterError):
    pass # chạy quá số lượng bước 10 triệu bước


class ScopeError(InterpreterError):
    pass # dùng biến chưa khai báo


class TypeError_(InterpreterError):
    pass # sai kiểu dữ liệu


class ArithmeticError_(InterpreterError):
    pass # lỗi tính toán (vd: chia cho 0)


class UnknownUnOp(InterpreterError):
    # phép toán 1 ngôi mà không biết (kiểu bình thường là  + - * / mà tự nhiên xuất hiện x cái nó sai)
    def __init__(self, op: str):
        super().__init__(f"Unknown unary operator: {op}")
        self.op = op


class UnknownBinOp(InterpreterError):
    # phép toán 2 ngôi không biết
    def __init__(self, op: str):
        super().__init__(f"Unknown binary operator: {op}")
        self.op = op

# Các loại kết quả trả về
@dataclass
class VInt:
    value: int


@dataclass
class VBool:
    value: bool


@dataclass
class VString:
    value: str

# Lưu hàm lambda
# dựa theo yêu cầu nào mà cần phải làm v, yêu cầu trả về hàm
@dataclass
class VClosure:
    var: int
    body: Term
    env: dict[int, "Thunk"]

Value = VInt | VBool | VString | VClosure

@dataclass
class Thunk:
    kind: str
    value: Value | None = None
    steps: int = 0
    term: Term | None = None
    env: dict[int, "Thunk"] | None = None


def _to_term(v: Value) -> Term:
    if isinstance(v, VInt):
        return TInt(v.value)
    if isinstance(v, VBool):
        return TBool(v.value)
    if isinstance(v, VString):
        return TString(v.value)
    if isinstance(v, VClosure):
        return TLam(v.var, v.body)
    raise TypeError(f"Unknown value type: {type(v).__name__}")


def interpret(check_max: bool, term: Term) -> tuple[Term, int]:
    steps = 0
    
    # giải thích hàm này
    def force(thunk: Thunk) -> Value:
        if thunk.kind == "value":
            return thunk.value
        return eval_term (thunk.term, thunk.env)
    
    def eval_term(t: Term, env: dict[int, Thunk]) -> Value:
        nonlocal steps

        # Thay đệ quy bằng loop
        current_term = t
        current_env = env

        while True:
            if isinstance (current_term, TInt): return VInt(current_term.value)
            if isinstance (current_term, TBool): return VBool(current_term.value)
            if isinstance (current_term, TString): return VString(current_term.value)

            if isinstance(current_term, TVar):
                if current_term.value not in current_env:
                    raise ScopeError(f"Variable {current_term.value} not in scope")
                thunk = current_env[current_term.value]
                if thunk.kind == "value":
                    return thunk.value
                else:
                    current_term = thunk.term
                    current_env = thunk.env
                    continue
            
            if isinstance(current_term, TLam):
                return VClosure(current_term.var, current_term.body, current_env)
            
            if isinstance(current_term, TUnOp):
                val = eval_term(current_term.term, current_env)   # tính toán hạng trước
                
                if current_term.op == "-":
                    if not isinstance(val, VInt):
                        raise TypeError_("U- expects int")
                    return VInt(-val.value)
                
                if current_term.op == "!":
                    if not isinstance(val, VBool):
                        raise TypeError_("U! expects bool")
                    return VBool(not val.value)
                
                if current_term.op == "#":   # string -> int
                    if not isinstance(val, VString):
                        raise TypeError_("U# expects string")
                    result = 0
                    for ch in val.value:
                        result = result * 94 + CHARS_DECODED.index(ch)
                    return VInt(result)
                
                if current_term.op == "$":   # int -> string
                    if not isinstance(val, VInt):
                        raise TypeError_("U$ expects int")
                    n = val.value
                    if n == 0:
                        return VString(CHARS_DECODED[0])
                    out = []
                    while n > 0:
                        n, m = divmod(n, 94)
                        out.append(CHARS_DECODED[m])
                    return VString("".join(reversed(out)))
                
                raise UnknownUnOp(current_term.op)
        
            if isinstance(current_term, TBinOp):
                # ⚠️ Trường hợp đặc biệt: B$ là function application
                # KHÔNG eval trước, vì call-by-name
                if current_term.op == "$":
                    steps += 1
                    if check_max and steps > MAX_STEPS:
                        raise BetaReductionLimit("Exceeded 10,000,000 beta reductions")

                    func = eval_term(current_term.left, current_env)
                    if not isinstance(func, VClosure):
                        raise TypeError_("B$ left side must be a lambda")
                    
                    # Tạo thunk cho argument (KHÔNG tính ngay - call-by-name)
                    arg_thunk = Thunk(kind="thunk", term=current_term.right, env=current_env)
                    # Tạo env mới với biến được bind vào thunk
                    new_env = {**func.env, func.var: arg_thunk}
                    
                    # Đếm bước beta reduction
                    current_term = func.body
                    current_env = new_env
                    continue

                # Các phép toán khác: eval cả 2 vế trước
                left = eval_term(current_term.left, current_env)
                right = eval_term(current_term.right, current_env)
                
                if current_term.op == "+":
                    if not isinstance(left, VInt) or not isinstance(right, VInt):
                        raise TypeError_("B+ expects two ints")
                    return VInt(left.value + right.value)
                
                if current_term.op == "-":
                    return VInt(left.value - right.value)
                
                if current_term.op == "*":
                    return VInt(left.value * right.value)
                
                if current_term.op == "/":
                    if right.value == 0:
                        raise ArithmeticError_("Division by zero")
                    # Truncate toward 0 (theo đề bài)
                    return VInt(int(left.value / right.value))
                
                if current_term.op == "%":
                    if right.value == 0:
                        raise ArithmeticError_("Modulo by zero")
                    return VInt(int(left.value % right.value) 
                            if left.value >= 0 
                            else -(-left.value % right.value))
                
                if current_term.op == "<":
                    return VBool(left.value < right.value)
                
                if current_term.op == ">":
                    return VBool(left.value > right.value)
                
                if current_term.op == "=":
                    return VBool(left.value == right.value)
                
                if current_term.op == "|":
                    return VBool(left.value or right.value)
                
                if current_term.op == "&":
                    return VBool(left.value and right.value)
                
                if current_term.op == ".":   # string concatenation
                    if not isinstance(left, VString) or not isinstance(right, VString):
                        raise TypeError_("B. expects two strings")
                    return VString(left.value + right.value)
                
                if current_term.op == "T":   # take first x chars
                    if not isinstance(left, VInt) or not isinstance(right, VString):
                        raise TypeError_("BT expects int and string")
                    return VString(right.value[:left.value])
                
                if current_term.op == "D":   # drop first x chars
                    if not isinstance(left, VInt) or not isinstance(right, VString):
                        raise TypeError_("BD expects int and string")
                    return VString(right.value[left.value:])
                
                raise UnknownBinOp(current_term.op)

            if isinstance(current_term, TIf):
                cond = eval_term(current_term.cond, current_env)
                if not isinstance(cond, VBool):
                    raise TypeError_("Condition must be boolean")
                
                current_term = current_term.true_branch if cond.value else current_term.false_branch
                continue

    result = eval_term(term, {})
    return _to_term(result), steps

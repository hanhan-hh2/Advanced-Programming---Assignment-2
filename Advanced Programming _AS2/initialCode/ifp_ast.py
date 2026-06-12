from __future__ import annotations
# Cho phép dùng tên class trước khi định nghĩa xong 

from dataclasses import dataclass
# Công cụ để tự động tạo các hàm như __init__, __repr__ mà không cần viết tay

@dataclass(frozen=True)
class Term:
    pass
    # class này là class gốc, các class khác đều thừa kế từ nó
    # pass có nghĩa là không có gì bên trong nó


@dataclass(frozen=True)
class TInt(Term):
    value: int      # lưu số nguyên


@dataclass(frozen=True)
class TString(Term):
    value: str      # lưu chuỗi


@dataclass(frozen=True)
class TBool(Term):
    value: bool     # lưu true/false


@dataclass(frozen=True)
class TVar(Term):
    value: int 
    # id của biến là số không phải tên, tức là từ số - chữ


@dataclass(frozen=True)
class TLam(Term):
    var: int # id của tham số đầu vào tức là dùng số để đặt tên cho x
    body: Term # thân hàm (là một Term khác)
    # trả về một biểu thức lambda, ví dụ: x : x+1


@dataclass(frozen=True)
class TUnOp(Term):
    op: str         # tên phép toán 1 toán hạng: -, !, #, $
    term: Term      # biểu thức áp dụng lên


@dataclass(frozen=True)
class TBinOp(Term): # phép toán 2 ngôi
    left: Term      # vế trái là một biểu thức
    op: str         # là phép tính 2 ngôi +, -, *, /
    right: Term     # vế phải là một biểu thức


@dataclass(frozen=True)
class TIf(Term):
    cond: Term              # Điều kiện
    true_branch: Term       # nếu đúng
    false_branch: Term      # nếu sai

# Đoạn này là sao
def _ordered_unique(chars: str) -> str:
    seen: set[str] = set()
    out: list[str] = []
    for ch in chars:
        if ch not in seen:
            seen.add(ch)
            out.append(ch)
    return "".join(out)
    # hàm này xóa kí tự bị trùng, giữ nguyênlần đầu xuất hiện
    # _ordered_unique("aabbc")   # → "abc"
    # _ordered_unique("abcabc")  # → "abc"
    # _ordered_unique("hello")   # → "helo"  (l xuất hiện 2 lần, giữ lần đầu)

# Đoạn này là sao
# Dùng để đọc số
# Tức là khi gặp một kí tự nào đó, tra bảng ra được số thứ tự của nó
CHARS = "".join(chr(i) for i in range(33, 127))

# Dùng để đọc chữ
# Khi gặp kí tự, lấy kí tự body, tra vị tri trong CHARS
# Từ thứ tự đó ra được các decoded của nó
CHARS_DECODED = _ordered_unique(
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789"
    + "".join(ch for ch in CHARS if ch not in "{}")
    + " \n"
)

# chuyển số thành kí tự ASCII 
# range đề cho là từ 33-127 (mà không lấy số 127 nên là 33-126)


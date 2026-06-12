from __future__ import annotations

from dataclasses import dataclass

from ifp_ast import (
    # 2 bảng mã vừa học + tất cả các class từ ifp_ast.py qua
    CHARS,
    CHARS_DECODED,
    TBinOp,
    TBool,
    TIf,
    TInt,
    TLam,
    TString,
    TUnOp,
    TVar,
    Term,
)


@dataclass(frozen=True)
class ParseError(Exception):        # báo lỗi khi đọc sai
    kind: str                       # loại lỗi
    index: int | None = None        # vị trí lỗi trong chuỗi
    ch: str | None = None           # ký tự gây lỗi

    def __str__(self) -> str:
        # Quyết định là khi print(error) thì nó hiện gì, hàm đặc biệt do Python tự gọi 
        # Khi mà viết: print(err) thì sẽ gọi err.__str__()
        # -> str gợi ý kiểu dữ liệu, hàm này sẽ trả về một string, không bắt buộc sẽ ra v

        if self.kind == "UnexpectedChar":
            # gặp kí tự không hợp lệ
            return f"UnexpectedChar({self.ch!r}, {self.index})" # nghĩa là truyền char và index vào chỗ này
            # Ví dụ in ra: UnexpectedChar('@', 5)

        if self.kind == "UnusedInput":
            # đọc xong còn thừa text, chỉ truyền index là dư từ vị trí đó
            return f"UnusedInput({self.index})"
        
        return "UnexpectedEOF"
            # text kết thúc quá sớm, đang đọc mà nó hết


def p_term(inp: str) -> Term:
    # TODO
    # Nhận vào chuôi IFP, trả về cây AST
    # 1. Tách chuỗi thành danh sách Token: "B+ I# I$"  →  ["B+", "I#", "I$"]
    # 2. Đọc kí tự đầu tiên để biết nó là loại gì 
    # 3. Từ các kí tự ánh xạ nó thành số (decode_int)

    def decode_int (body: str) -> int:
        # body chỗ này là sao (body là tên chuỗi mà hàm sẽ xử lí)
        # chuyển toàn bộ chuỗi đó thành 1 số
        result = 0;
        for ch in body:
            result = result * 94 + CHARS.index(ch)
        return result
    
    def decode_str (body: str) -> str:
        return "".join(CHARS_DECODED[CHARS.index(ch)] for ch in body)
        # for ch in body là do từng kí tựu trong body
        # lấy .index() lấy index của chữ đó trong bảng CHARS
        # dò index của chữ đó trong bảng CHARS_DECODED
        # rồi từ đó ra được chữ thật
        # join là để ghép các chữ đó lại

    tokens = inp.split() # tách token
    pos = [0] 
    # vị trí hiện tại trong token
    # dùng list để có thể thay đổi trong hàm con
    # vì hàm con trong python không thể thay đổi biến số của hàm cha 
    # chỉ có 1 phần tử duy nhất là vị trí tại 0

    def parse_one() -> Term:
        if pos[0] >= len(tokens):
            # hết token rồi mà vẫn còn đọc 
            raise ParseError ("UnexpectedEOF")
        
        token = tokens[pos[0]]
        pos[0] += 1 # tiếp tục token

        indicator = token[0]        # kí tự đầu
        body = token[1:]            # phần còn lại
        # vì cái format của nó là kí tự đầu là loại gì, phía sau là nội dung

        if indicator == "T":
            return TBool(True)
        
        elif indicator == "F":
            return TBool (False)
        
        elif indicator == "I":
            if not body: 
                raise ParseError("I token must have non-empty body")
            return TInt (decode_int(body))
            # decode_int là hàm để chuyển toàn bộ số đó thành int
        
        elif indicator == "S":
            return TString (decode_str(body))
            # vì sao hàm này lại gọi decode_str (biến nó thành string mà hiểu được)
            # sau đó bọc nó và TString để nó thành term vì AST chỉ tương tác vs cái này
        
        elif indicator == "v":
            return TVar(decode_int(body))
            # tức la biến thành số loại Var
        
        
        elif indicator == "L":
            var = decode_int(body)          # Để ra ID của biến
            body_term = parse_one()         # Chỗ này là gọi đệ quy sao
            return TLam (var, body_term)    # Truyền tham số và cách tính toán vào trong lambda 
        
        elif indicator == "U":
            op = body                       # chữ U + tên phép toán
            term = parse_one()              # phần áp dụng phép toán lên
            return TUnOp(op, term)
        
        elif indicator == "B":
            op = body                       # ngay phía sau là phép toán
            left = parse_one()              # toán hạng thứ 1
            right = parse_one()             # toán hạng thứ 2
            return TBinOp(left, op, right)
        
        elif indicator == "?":
            cond = parse_one()
            true_branch = parse_one()
            false_branch = parse_one()
            return TIf (cond, true_branch, false_branch)
        
        else:
            raise ParseError ("UnexpectedChar", pos[0]-1, indicator)
        
    result = parse_one()

    if pos[0] < len(tokens):
        raise ParseError("UnusedInput", pos[0])
    
    return result
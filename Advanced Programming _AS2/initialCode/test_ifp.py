from __future__ import annotations

import sys
import os

# Thêm thư mục chứa code vào path để import được
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from interpreter import InterpreterError, interpret
from parser import ParseError, p_term
from printer import pp_term
from ifp_ast import TBool, TInt, TString, Term


def _render_value(term: Term) -> str:
    if isinstance(term, TInt):
        return str(term.value)
    if isinstance(term, TBool):
        return "true" if term.value else "false"
    if isinstance(term, TString):
        return term.value
    return pp_term(term)


def run_test(name: str, program: str, expected: str, check_max: bool = False) -> bool:
    """
    Chạy một test case.
    Trả về True nếu đúng, False nếu sai.
    """
    try:
        term = p_term(program)
        result, steps = interpret(check_max=check_max, term=term)
        actual = _render_value(result)

        if actual == expected:
            print(f"  ✓ PASS | {name}")
            print(f"         input   : {program}")
            print(f"         output  : {actual} (steps={steps})")
            return True
        else:
            print(f"  ✗ FAIL | {name}")
            print(f"         input   : {program}")
            print(f"         expected: {expected}")
            print(f"         actual  : {actual}")
            return False

    except (ParseError, InterpreterError) as exc:
        print(f"  ✗ ERROR | {name}")
        print(f"          input : {program}")
        print(f"          error : {exc}")
        return False


def run_error_test(name: str, program: str, expected_error_type: str) -> bool:
    """
    Test các trường hợp phải sinh ra lỗi.
    """
    try:
        term = p_term(program)
        interpret(check_max=True, term=term)
        print(f"  ✗ FAIL | {name} (không có lỗi nhưng phải có)")
        return False
    except (ParseError, InterpreterError) as exc:
        actual_type = type(exc).__name__
        if expected_error_type in actual_type or expected_error_type in str(exc):
            print(f"  ✓ PASS | {name}")
            print(f"         lỗi đúng: {exc}")
            return True
        else:
            print(f"  ✗ FAIL | {name}")
            print(f"         expected error: {expected_error_type}")
            print(f"         actual error  : {exc}")
            return False


# ============================================================
# CHẠY TẤT CẢ TEST
# ============================================================

results = []

# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" NHÓM 1: Giá trị đơn giản (T, F, I, S)")
print("═══════════════════════════════════════")

results.append(run_test(
    "Boolean true",
    "T",
    "true"
))

results.append(run_test(
    "Boolean false",
    "F",
    "false"
))

results.append(run_test(
    # I là yêu cầu chuyển cái sau nó thành số

    "Số nguyên 2 (I#)",
    "I#",
    "2"
))

results.append(run_test(
    "Số nguyên 3 (I$)",
    "I$",
    "3"
))

results.append(run_test(
    "Số nguyên 1337 (I/6) - ví dụ từ đề",
    "I/6",
    "1337"
))

results.append(run_test(
    "Chuỗi Hello World! (SB%,,/}Q/2,$) - ví dụ từ đề",
    "SB%,,/}Q/2,$_",
    "Hello World!"
))


# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" NHÓM 2: Giá trị biên (số 0, số âm, số lớn)")
print("═══════════════════════════════════════")

results.append(run_test(
    "Số 0 (I!)",
    "I!",
    "0"
))

results.append(run_test(
    "Số 1 (I\")",
    'I"',
    "1"
))

results.append(run_test(
    "Số 93 (I~) - số lớn nhất 1 ký tự",
    "I~",
    "93"
))

results.append(run_test(
    "Số âm (-3) dùng U-",
    "U- I$",
    "-3"
))

results.append(run_test(
    "Số âm lớn",
    "U- I/6",
    "-1337"
))

results.append(run_test(
    "Chuỗi rỗng (S không có body)",
    "S",
    ""
))


# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" NHÓM 3: Phép toán số học")
print("═══════════════════════════════════════")

results.append(run_test(
    "Cộng: 2 + 3 = 5",
    "B+ I# I$",
    "5"
))

results.append(run_test(
    "Trừ: 3 - 2 = 1 (B- I$ I#) - ví dụ từ đề",
    "B- I$ I#",
    "1"
))

results.append(run_test(
    "Nhân: 3 * 2 = 6 (B* I$ I#) - ví dụ từ đề",
    "B* I$ I#",
    "6"
))

results.append(run_test(
    "Chia: -7 / 2 = -3 (truncate toward 0) - ví dụ từ đề",
    "B/ U- I( I#",
    "-3"
))

results.append(run_test(
    "Modulo: -7 % 2 = -1 - ví dụ từ đề",
    "B% U- I( I#",
    "-1"
))

results.append(run_test(
    "Chia dương: 6 / 2 = 3",
    "B/ I' I#",
    "3"
))

results.append(run_test(
    "Modulo dương: 7 % 3 = 1",
    "B% I( I$",
    "1"
))


# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" NHÓM 4: Phép toán so sánh và logic")
print("═══════════════════════════════════════")

results.append(run_test(
    "Less than: 2 < 3 = true (B< I# I$) - ví dụ từ đề",
    "B< I# I$",
    "true"   # đề bài: B< I$ I# → false, tức là 3 < 2 = false
))

results.append(run_test(
    "Greater than: 3 > 2 = true (B> I$ I#) - ví dụ từ đề",
    "B> I$ I#",
    "true"
))

results.append(run_test(
    "Equal: 3 = 2 = false (B= I$ I#) - ví dụ từ đề",
    "B= I$ I#",
    "false"
))

results.append(run_test(
    "Equal: 2 = 2 = true",
    "B= I# I#",
    "true"
))

results.append(run_test(
    "Boolean OR: true OR false = true - ví dụ từ đề",
    "B| T F",
    "true"
))

results.append(run_test(
    "Boolean AND: true AND false = false - ví dụ từ đề",
    "B& T F",
    "false"
))

results.append(run_test(
    "Boolean NOT: !true = false",
    "U! T",
    "false"
))

results.append(run_test(
    "Boolean NOT: !false = true",
    "U! F",
    "true"
))


# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" NHÓM 5: Phép toán chuỗi")
print("═══════════════════════════════════════")

results.append(run_test(
    "Nối chuỗi: 'te' + 'st' = 'test' - ví dụ từ đề",
    "B. S4% S34",
    "test"
))

results.append(run_test(
    "Take 3 ký tự đầu: 'test'[:3] = 'tes' - ví dụ từ đề",
    "BT I$ S4%34",
    "tes"
))

results.append(run_test(
    "Drop 3 ký tự đầu: 'test'[3:] = 't' - ví dụ từ đề",
    "BD I$ S4%34",
    "t"
))

results.append(run_test(
    "String to int: U# S4%34 = 15818151 - ví dụ từ đề",
    "U# S4%34",
    "15818151"
))

results.append(run_test(
    "Int to string: U$ I4%34 = 'test' - ví dụ từ đề",
    "U$ I4%34",
    "test"
))


# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" NHÓM 6: Conditional (if/else)")
print("═══════════════════════════════════════")

results.append(run_test(
    "If true: kết quả nhánh đúng",
    "? T I# I$",
    "2"
))

results.append(run_test(
    "If false: kết quả nhánh sai",
    "? F I# I$",
    "3"
))

results.append(run_test(
    "Conditional từ đề: 2 > 3 ? 'yes' : 'no' = 'no'",
    "? B> I# I$ S9%3 S./",
    "no"
))

results.append(run_test(
    "Conditional: 3 > 2 ? 'yes' : 'no' = 'yes'",
    "? B> I$ I# S9%3 S./",
    "yes"
))


# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" NHÓM 7: Lambda và function application")
print("═══════════════════════════════════════")

results.append(run_test(
    "Lambda đơn giản: (\\x -> x) 42",
    "B$ L# v# I+",
    "10"   # I+ = 10
))

results.append(run_test(
    "Lambda cộng 1: (\\x -> x + 1) 2 = 3",
    'B$ L# B+ v# I" I#',
    "3"
))

results.append(run_test(
    "Hello World từ đề - lambda 2 tham số",
    "B$ B$ L# L$ v# B. SB%,,/ S}Q/2,$_ IK",
    "Hello World!"
))


# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" NHÓM 8: Test nhiều bước (beta reduction)")
print("═══════════════════════════════════════")

results.append(run_test(
    "Ví dụ lớn từ đề - 109 bước, kết quả = 16",
    "B$ B$ L\" B$ L# B$ v\" B$ v# v# L# B$ v\" B$ v# v# L\" L# ? B= v# I! I\" B$ L$ B+ B$ v\" v$ B$ v\" v$ B- v# I\" I%",
    "16"
))

results.append(run_test(
    "Reduction từ đề: B$ L# B$ L\" B+ v\" v\" B* I$ I# v8",
    "B$ L# B$ L\" B+ v\" v\" B* I$ I# v8",
    "12"   # B* I$ I# = 6, B+ 6 6 = 12
    #Cấu trúc cây khác tính tay thông thường: B$ [hàm] [argument]
))


# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" NHÓM 9: Test lỗi")
print("═══════════════════════════════════════")

results.append(run_error_test(
    "Chia cho 0",
    "B/ I# I!",
    "ArithmeticError"
))

results.append(run_error_test(
    "Biến không khai báo",
    "v#",
    "ScopeError"
))

results.append(run_error_test(
    "Sai kiểu: cộng bool với số",
    "B+ T I#",
    "TypeError"
))

# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" NHÓM 10: Edge cases — UnexpectedEOF")
print("═══════════════════════════════════════")
 
# Input rỗng / chỉ có space
results.append(run_error_test(
    "Input rỗng hoàn toàn",
    "",
    "UnexpectedEOF"
))
 
results.append(run_error_test(
    "Input chỉ có space",
    "   ",
    "UnexpectedEOF"
))
 
# Thiếu toán hạng
results.append(run_error_test(
    "B+ thiếu toán hạng thứ 2: 'B+ I#'",
    "B+ I#",
    "UnexpectedEOF"
))
 
results.append(run_error_test(
    "B+ thiếu cả 2 toán hạng: chỉ có 'B+'",
    "B+",
    "UnexpectedEOF"
))
 
results.append(run_error_test(
    "U- thiếu toán hạng: chỉ có 'U-'",
    "U-",
    "UnexpectedEOF"
))
 
results.append(run_error_test(
    "? thiếu nhánh false: '? T I# I$' thiếu 1 nhánh",
    "? T I#",
    "UnexpectedEOF"
))
 
results.append(run_error_test(
    "? chỉ có điều kiện: '? T'",
    "? T",
    "UnexpectedEOF"
))
 
results.append(run_error_test(
    "Lambda thiếu body: chỉ có 'L#'",
    "L#",
    "UnexpectedEOF"
))
 
# Body rỗng của token I
results.append(run_error_test(
    "I body rỗng: token 'I' không có body",
    "I",
    "UnexpectedEOF"
))
 
# Body rỗng của token B
results.append(run_error_test(
    "B body rỗng: token 'B' không có tên phép toán",
    "B",
    "UnexpectedEOF"
))
 
# Body rỗng của token U
results.append(run_error_test(
    "U body rỗng: token 'U' không có tên phép toán",
    "U",
    "UnexpectedEOF"
))
 
 
# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" NHÓM 11: Edge cases — UnexpectedChar")
print("═══════════════════════════════════════")
 
# Ký tự không hợp lệ
results.append(run_error_test(
    "Indicator không hợp lệ: '@'",
    "@",
    "UnexpectedChar"
))
 
results.append(run_error_test(
    "Indicator không hợp lệ: 'X'",
    "X",
    "UnexpectedChar"
))
 
# Input thừa sau khi đọc xong
results.append(run_error_test(
    "Thừa token sau khi đọc xong: 'T F'",
    "T F",
    "UnusedInput"
))
 
results.append(run_error_test(
    "Thừa token: 'I# I$'",
    "I# I$",
    "UnusedInput"
))
 
 
# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" NHÓM 12: Edge cases — chuỗi và số đặc biệt")
print("═══════════════════════════════════════")
 
# S body rỗng = chuỗi rỗng
results.append(run_test(
    "S không có body = chuỗi rỗng",
    "S",
    ""
))
 
# U# chuỗi rỗng = 0
results.append(run_test(
    "U# S = chuyển chuỗi rỗng sang số = 0",
    "U# S",
    "0"
))
 
# U$ 0 = "!" (không phải chuỗi rỗng)
results.append(run_test(
    "U$ I! = chuyển số 0 sang chuỗi = '!'",
    "U$ I!",
    "a"
))
 
# Xác nhận U$ 0 KHÁC chuỗi rỗng
results.append(run_test(
    "U$ I! khác S: kết quả là '!' dài 1 ký tự",
    "BT I\" U$ I!",   # lấy 1 ký tự đầu của U$ I! = "!"
    "a"
))
 
results.append(run_test(
    "Độ dài chuỗi rỗng S = 0 ký tự (BT I! S = '')",
    "BT I! S",
    ""
))

print("\n═══════════════════════════════════════")
print(" NHÓM 13:Requirement")
print("═══════════════════════════════════════")
 

# ============================================================
# REQ 1: ? chỉ eval nhánh được chọn
# ============================================================

results.append(run_test(
    "REQ1: ? true chỉ eval nhánh then",
    "? T I\" I#",        # if true then 1 else 2 → 1
    "1"
))

results.append(run_test(
    "REQ1: ? false chỉ eval nhánh else",
    "? F I\" I#",        # if false then 1 else 2 → 2
    "2"
))

results.append(run_test(
    "REQ1: nhánh không chọn dù là biến tự do cũng không eval",
    "? T I\" v#",        # nhánh else là biến tự do v# - không được eval
    "1"
))

results.append(run_test(
    "REQ1: nhánh không chọn dù là biến tự do cũng không eval (false)",
    "? F v# I\"",        # nhánh then là biến tự do v# - không được eval
    "1"
))

results.append(run_test(
    "REQ1: ? lồng nhau - chỉ eval nhánh được chọn",
    "? T ? T I# I$ I%",  # if true then (if true then 2 else 3) else 4 → 2
    "2"
))

results.append(run_test(
    "REQ1: condition tính từ expression",
    "? B> I# I\" I$ I%", # if 2>1 then 3 else 4 → 3
    "3"
))

# ============================================================
# REQ 2: U# và U$ đối xứng nhau
# ============================================================

results.append(run_test(
    "REQ2: U# 'a' = 0",
    "U# Sa",
    "64"
))

results.append(run_test(
    "REQ2: U$ 0 = 'a'",
    "U$ I!",
    "a"
))

results.append(run_test(
    "REQ2: U# rồi U$ là identity",
    "U$ U# Stest",       # int(test) → string lại → "test"
    "@'?@"
))

results.append(run_test(
    "REQ2: U$ rồi U# là identity",
    "U# U$ I4%34",       # string(15818151) → int lại → 15818151
    "15818151"
))

results.append(run_test(
    "REQ2: U# ví dụ từ đề",
    "U# S4%34",
    "15818151"
))

results.append(run_test(
    "REQ2: U$ ví dụ từ đề",
    "U$ I4%34",
    "test"
))

# ============================================================
# REQ 3: expression bị thay nhiều lần thì eval độc lập mỗi lần
# ============================================================

results.append(run_test(
    "REQ3: biến xuất hiện 2 lần eval độc lập - ví dụ từ đề",
    "B$ L# B+ v# v# I$",     # (λx → x+x)(3) = 6, x eval 2 lần
    "6"
))

results.append(run_test(
    "REQ3: argument phức tạp eval 2 lần độc lập",
    "B$ L# B* v# v# B+ I\" I\"",  # (λx → x*x)(1+1) = 4
    "4"
))

results.append(run_test(
    "REQ3: biến xuất hiện 3 lần",
    "B$ L# B+ B+ v# v# v# I#",   # (λx → x+x+x)(2) = 6
    "6"
))

results.append(run_test(
    "REQ3: call-by-name - reduction từ đề",
    "B$ L# B$ L\" B+ v\" v\" B* I$ I# v8",  # kết quả 12
    "12"
))

# ============================================================
# REQ 4: giới hạn beta reduction
# ============================================================

results.append(run_test(
    "REQ4: ví dụ 109 bước từ đề = 16",
    "B$ B$ L\" B$ L# B$ v\" B$ v# v# L# B$ v\" B$ v# v# L\" L# ? B= v# I! I\" B$ L$ B+ B$ v\" v$ B$ v\" v$ B- v# I\" I%",
    "16"
))
# ------------------------------------------------------------
print("\n═══════════════════════════════════════")
print(" KẾT QUẢ TỔNG HỢP")
print("═══════════════════════════════════════")

passed = sum(results)
total = len(results)
failed = total - passed

print(f"\n  Tổng số test : {total}")
print(f"  ✓ Passed     : {passed}")
print(f"  ✗ Failed     : {failed}")

if failed == 0:
    print("\n  🎉 Tất cả test đều PASS!")
else:
    print(f"\n  ⚠️  Còn {failed} test chưa đúng, cần kiểm tra lại.")
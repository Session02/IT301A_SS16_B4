"""Kiểm tra bài Vietjet (tự viết). Chạy: python3 kiem_tra.py"""
import copy
import random
import subprocess
import sys

from len_may_bay import (boarding_key, boarding_order, check_in, format_order,
                         invite, make_passengers, parse_seat)

n_ok = 0


def check(name, cond):
    global n_ok
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        sys.exit(1)
    n_ok += 1


def err(func, *args):
    try:
        func(*args)
    except ValueError as e:
        return str(e)
    return None


# 1. ba khóa xếp, Insertion sort, không sửa danh sách
p = make_passengers()
before = copy.deepcopy(p)
want = ["1. VJ1004 | Hỗ trợ đặc biệt | ghế 18B", "2. VJ1002 | SkyBoss | ghế 2A", "3. VJ1006 | SkyBoss | ghế 1C",
        "4. VJ1005 | Thường | ghế 31A", "5. VJ1003 | Thường | ghế 31F", "6. VJ1001 | Thường | ghế 12C"]
check("1 thứ tự mẫu của đề", format_order(p) == want)
check("1 bẫy 5: xem không sửa danh sách check-in", p == before)
check("1 khóa: hàng lớn trước, cùng hàng A trước F", boarding_key(["x", "Thường", "31A"]) < boarding_key(["x", "Thường", "31F"])
      < boarding_key(["x", "Thường", "12C"]) and boarding_key(["x", "Hỗ trợ đặc biệt", "1A"]) < boarding_key(["x", "SkyBoss", "40F"]))
random.seed(3)
groups = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]
ok = True
for _ in range(300):
    seats = random.sample([f"{r}{c}" for r in range(1, 41) for c in "ABCDEF"], random.randint(0, 30))
    data = [[f"VJ{i:04d}", random.choice(groups), s] for i, s in enumerate(seats)]
    ok = ok and boarding_order(data) == sorted(data, key=boarding_key)   # sorted chỉ dùng trong test để đối chiếu
check("1 khớp sorted() trên 300 danh sách ngẫu nhiên", ok)
src = open("len_may_bay.py", encoding="utf-8").read()
check("1 mã nguồn không gọi sort()/sorted()", ".sort(" not in src and "sorted(" not in src)

# 2. check-in, bẫy 2-3
p = make_passengers()
check("2 bẫy 2: viết khác kiểu lưu dạng chuẩn", check_in(p, "vj1007", "thường", "25d") == "VJ1007" and p[-1] == ["VJ1007", "Thường", "25D"])
check("2 vào đúng chỗ trong thứ tự", format_order(p)[5] == "6. VJ1007 | Thường | ghế 25D" and format_order(p)[6].startswith("7. VJ1001"))
check("2 bẫy 3: ghế trùng (viết thường)", err(check_in, p, "VJ1008", "Thường", "31f") == "Ghế 31F đã có người")
check("2 bẫy 3: mã vé trùng", err(check_in, p, "vj1001", "Thường", "3A") == "Hành khách đã check-in: VJ1001")
check("2 nhóm sai", err(check_in, p, "VJ1009", "VIP", "3A") == "Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")
for bad in ["VJ123", "VJ12345", "AB1234", "VJ12A4", ""]:
    check(f"2 mã vé sai {bad!r}", err(check_in, p, bad, "Thường", "3A") == "Mã vé phải có dạng VJ và 4 chữ số")
for bad in ["0A", "41A", "12G", "A12", "12", "", "3AA", "1.5A"]:
    check(f"2 ghế sai {bad!r}", err(parse_seat, bad) == "Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
check("2 lỗi không làm đổi danh sách", len(p) == 7)
check("2 hàng 1 và 40 hợp lệ", parse_seat("1a")[0] == "1A" and parse_seat("40F")[0] == "40F")

# 3. mời khách, bẫy 4
p = make_passengers()
check("3 mời 2 khách", invite(p, "2") == ["VJ1004", "VJ1002"] and [x[0] for x in p] == ["VJ1001", "VJ1003", "VJ1005", "VJ1006"])
check("3 thứ tự còn lại đúng", [l.split(" | ")[0] for l in format_order(p)] == ["1. VJ1006", "2. VJ1005", "3. VJ1003", "4. VJ1001"])
for bad in ["0", "5", "-1", "abc", "", "1.5"]:
    check(f"3 bẫy 4: k sai {bad!r}", err(invite, p, bad) == "Số khách phải từ 1 đến 4" and len(p) == 4)
check("3 mời hết thì trống", invite(p, "4") == ["VJ1006", "VJ1005", "VJ1003", "VJ1001"] and p == [] and format_order(p) == ["Không còn khách chờ"])


# 4. main.py
def run(text):
    return subprocess.run([sys.executable, "main.py"], input=text, capture_output=True, text=True).stdout


out = run("1\n2\nvj1007\nthường\n25d\n2\nVJ1008\nThường\n31f\n2\nVJ1009\nVIP\n3A\n4\n")
check("4 màn hình mẫu", all(line in out for line in want) and "Đã check-in VJ1007" in out
      and "Lỗi: Ghế 31F đã có người" in out and "Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường" in out)
out = run("3\n0\n3\nx\n3\n9\n3\n2\n1\n9\n\n3\n6\n3\n4\n3\n4\n")
check("4 mời sai, mời đúng, mời hết, danh sách trống, menu sai", out.count("Lỗi: Số khách phải từ 1 đến 6") == 3
      and "Mời lên máy bay: VJ1004, VJ1002" in out and "Lỗi: Số khách phải từ 1 đến 4" in out
      and "Mời lên máy bay: VJ1006, VJ1005, VJ1003, VJ1001" in out and "Không còn khách chờ" in out
      and "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4." in out and out.rstrip().endswith("Tạm biệt!"))
check("4 hết input không lỗi", subprocess.run([sys.executable, "main.py"], input="", capture_output=True, text=True).returncode == 0)
print(f"\nTất cả {n_ok} mục đạt.")
